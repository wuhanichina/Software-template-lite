// Node adapter for peer_wait.py records. Transport is supplied by the active,
// authorized desktop host. Only explicitly approved message IDs are eligible.
const fs = require("node:fs")
const path = require("node:path")
const {randomUUID,createHash} = require("node:crypto")
const drain = require("./peer_queue.js")

function mailbox({box, target, binding, ids, transport, delay=250, wakeAfter=5000}) {
  if (!target || !binding || !ids.length || ids.some(id=>!/^[a-zA-Z0-9_-]{1,80}$/.test(id)))
    throw Error("invalid route")
  if (!!transport.wake !== !!transport.receiver) throw Error("incomplete wake transport")
  const root=fs.realpathSync(box)
  const checked = p => {
    if(fs.realpathSync(p)!==p) throw Error("redirected record")
    return p
  }
  const dir=mid=>checked(path.join(root,"live",mid))
  function read(mid,key) {
    const p=path.join(dir(mid),key)
    if(!fs.existsSync(p))return null
    const r=JSON.parse(fs.readFileSync(checked(p),"utf8"))
    if(r.binding!==binding) throw Error("binding changed")
    return r.value
  }
  function create(mid,key,value) {
    const p=path.join(dir(mid),key), tmp=p+"."+randomUUID()
    fs.writeFileSync(tmp,JSON.stringify({binding,value}),{flag:"wx",mode:0o600})
    try {fs.linkSync(tmp,p);return true}
    catch(e){if(e.code==="EEXIST") return false;throw e}
    finally{fs.unlinkSync(tmp)}
  }
  function verify(t,j) {
    if(target!==t || transport.binding()!==binding || fs.existsSync(path.join(root,"paused")) ||
       read(j.mid,"request")!==j.input) throw Error("changed route, input or pause")
  }
  const timedOut = e => e?.name==="TimeoutError" || e?.code==="ETIMEDOUT"
  const host={
    async pending(t) {
      const result=[]
      for(const mid of new Set(ids)) {
        if(read(mid,"reply")!==null)continue
        const j={mid,binding,input:read(mid,"request"),reserved:read(mid,"claim")!==null,turnId:read(mid,"turn")}
        if(!j.input)throw Error("missing request")
        verify(t,j)
        result.push(j)
      }
      return result
    },
    async inspect(t,j) {
      verify(t,j)
      const s=await transport.inspect(t,j.mid,read(j.mid,"turn"))
      verify(t,j)
      return {...s,binding,received:s.received||!!read(j.mid,"turn")}
    },
    async reserve(t,j) {verify(t,j);return create(j.mid,"claim",true)},
    async send(t,j) {
      let s
      try {s=await host.inspect(t,j)}
      catch(e) {
        if(timedOut(e)) fs.unlinkSync(checked(path.join(dir(j.mid),"claim")))
        throw e
      }
      if(!s.idle||s.received||s.reply||s.target!==t||s.paused) {
        // This worker just acquired the claim and has not called send.
        if(!s.received && !s.reply) fs.unlinkSync(checked(path.join(dir(j.mid),"claim")))
        return {deferred:true}
      }
      return transport.send(t,j.mid,j.input)
    },
    async record(t,j,id) {
      if(!create(j.mid,"turn",id)&&read(j.mid,"turn")!==id)throw Error("turn mismatch")
      j.turnId=id
      verify(t,j)
    },
    async deliver(t,j,r) {
      verify(t,j)
      if(!read(j.mid,"claim"))create(j.mid,"claim",true)
      await host.record(t,j,r.turnId)
      if(!create(j.mid,"reply",r.value)&&read(j.mid,"reply")!==r.value)throw Error("reply mismatch")
    },
    wait:()=>new Promise(resolve=>setTimeout(resolve,delay))
  }
  // Never send question text again. Wake only the bound sender, with IDs only.
  async function notify() {
    if (!transport.wake || !transport.receiver) return
    const due = () => ids.filter(mid => {
      if (!read(mid,"reply") || read(mid,"ack") || read(mid,"wake")) return false
      const age = Date.now() - fs.statSync(checked(path.join(dir(mid),"reply"))).mtimeMs
      return age >= wakeAfter
    })
    const pending = [...new Set(due())]
    if (!pending.length) return
    const receiver = await transport.receiver()
    if (!receiver.idle || receiver.paused || receiver.binding !== binding) return
    const batch = []
    for (const mid of pending) {
      verify(target,{mid,input:read(mid,"request")})
      if (!read(mid,"ack") && create(mid,"wake",true)) batch.push(mid)
    }
    if (!batch.length) return
    const valid = () => batch.every(mid=>{
      verify(target,{mid,input:read(mid,"request")})
      return !read(mid,"ack")
    })
    const receipt = valid() ? await transport.wake(binding,batch,valid) : {deferred:true}
    if (receipt?.deferred===true) {
      for (const mid of batch) fs.unlinkSync(checked(path.join(dir(mid),"wake")))
      return
    }
    if (!receipt || receipt.binding !== binding || !receipt.id) throw Error("unknown wake receipt")
    for (const mid of batch) create(mid,"notification",receipt.id)
  }
  return async (budget=Infinity)=>{
    if (!(delay>0) || !(budget>0)) throw Error("invalid delay or budget")
    const lock=path.join(root,"dispatch-"+createHash("sha256").update(target).digest("hex"))
    const position = {cursor:0}
    for (let tick=0;tick<budget;tick++) {
      try {fs.mkdirSync(lock)}
      catch(e) {
        if(e.code!=="EEXIST") throw e
        await host.wait()
        continue
      }
      let waiting=false
      try {
        if (fs.existsSync(path.join(root,"paused")) || transport.binding()!==binding)
          throw Error("binding changed or paused")
        await notify()
        if (!(await host.pending(target)).length) {
          if (!transport.wake) return "drained"
          if (ids.every(mid=>read(mid,"ack"))) return "acknowledged"
          waiting=true
        } else {
          // Sleep outside the lock so other approved batches can progress.
          await drain({...host,wait:async()=>{waiting=true}},target,1,position)
        }
      } catch(e) {
        // Reconcile the same IDs after an RPC timeout, preserving external send reservations.
        if(!timedOut(e)) throw e
        waiting=true
      } finally {fs.rmdirSync(lock)}
      if(waiting) await host.wait()
    }
    if ((await host.pending(target)).length) return "pending"
    if (!transport.wake) return "drained"
    return ids.every(mid=>read(mid,"ack")) ? "acknowledged" : "awaiting-ack"
  }
}
module.exports=mailbox
