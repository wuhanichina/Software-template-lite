// Node adapter for peer_wait.py records. Transport is supplied by the active,
// authorized desktop host. Only explicitly approved message IDs are eligible.
const fs = require("node:fs")
const path = require("node:path")
const {randomUUID,createHash} = require("node:crypto")
const drain = require("./peer_queue.js")

function mailbox({box, target, binding, ids, transport, delay=2000}) {
  if (!target || !binding || !ids.length || ids.some(id=>!/^[a-zA-Z0-9_-]{1,80}$/.test(id)))
    throw Error("invalid route")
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
      const s=await host.inspect(t,j)
      if(!s.idle||s.received||s.reply||s.target!==t||s.paused)throw Error("reconcile reservation")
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
  return async budget=>{
    const lock=path.join(root,"dispatch-"+createHash("sha256").update(target).digest("hex"))
    fs.mkdirSync(lock)
    try{return await drain(host,target,budget)}
    finally{fs.rmdirSync(lock)}
  }
}
module.exports=mailbox
