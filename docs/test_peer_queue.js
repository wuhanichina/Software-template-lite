const test = require("node:test")
const assert = require("node:assert/strict")
const drain = require("./peer_queue.js")

function fixture() {
  const jobs = ["a", "b"].map(mid => ({mid, binding:"generation1"}))
  const host = {
    jobs, sent:[], busy:true,
    async pending() { return jobs.filter(j => !j.reply) },
    async inspect(target,j) {
      return {target,binding:j.binding,idle:!host.busy,received:!!j.turnId,reply:j.observed}
    },
    async reserve(t,j) {
      if (j.reserved) return false
      j.reserved=true
      return true
    },
    async send(threadId,j) {
      host.sent.push(j.mid)
      host.busy=true
      return {threadId,turnId:"turn-"+j.mid}
    },
    async record(t,j,id) {j.turnId=id},
    async deliver(t,j,r) {j.reply=r.value},
    async wait() {
      host.busy=false
      for(const j of jobs) if(j.turnId)
        j.observed={turnId:j.turnId,mid:j.mid,value:"answer-"+j.mid}
    }
  }
  return host
}

test("unrelated turn finishes, two workers drain once", async()=>{
 const h=fixture()
 await Promise.all([drain(h,"target"),drain(h,"target")])
 assert.deepEqual(h.sent,["a","b"])
 assert.deepEqual(h.jobs.map(j=>j.reply),["answer-a","answer-b"])
 assert.equal(await drain(h,"target"),"drained")
})

test("uncertain send is reconciled, never replayed",async()=>{
 const h=fixture(), send=h.send
 h.send=async(t,j)=>{await send(t,j);throw Error("lost receipt")}
 await assert.rejects(drain(h,"target"),/lost receipt/)
 h.send=send
 assert.equal(await drain(h,"target",3),"pending")
 h.jobs[0].observed={mid:"a",turnId:"late",value:"answer-a"}
 assert.equal(await drain(h,"target"),"drained")
 assert.deepEqual(h.sent,["a","b"])
})

test("mismatched turn and binding cannot complete a request",async()=>{
 const h=fixture()
 h.jobs.pop()
 h.jobs[0].turnId="t"
 h.jobs[0].reserved=true
 h.jobs[0].observed={mid:"a",turnId:"wrong",value:"incorrect"}
 h.wait=async()=>{}
 assert.equal(await drain(h,"target",3),"pending")
 h.inspect=async()=>({binding:"replaced",target:"target"})
 await assert.rejects(drain(h,"target"),/binding/)
 assert.deepEqual(h.sent,[])
})

test("restart: pending B survives A, late ack and repeated scans", async()=>{
 const fs=require("node:fs"), path=require("node:path")
 const box=fs.mkdtempSync(path.join(require("node:os").tmpdir(),"relay-"))
 const transport={binding:()=>"project:1", sent:[], async inspect(target,mid,turnId){
   return {target,idle:!this.sent.length||!!this.ready,received:!!turnId,reply:turnId&&this.ready?{mid,turnId,value:mid+"-answer"}:null}
 },async send(threadId,mid){this.sent.push(mid);return {threadId,turnId:"id-"+mid}}}
 const start=()=>require("./peer_host.js")({box,target:"original",ids:["A","B","A"],binding:"project:1",transport,delay:1})
 try{
  for(const mid of ["A","B"]){
   const dir=path.join(box,"live",mid)
   fs.mkdirSync(dir,{recursive:true})
   fs.writeFileSync(path.join(dir,"request"),JSON.stringify({binding:"project:1",value:mid}))
  }
  assert.equal(await start()(2),"pending")
  assert.deepEqual(transport.sent,["A"])
  transport.ready=true
  assert.equal(await start()(6),"drained")
  assert.equal(await start()(1),"drained")
  assert.deepEqual(transport.sent,["A","B"])
 }finally{fs.rmSync(box,{recursive:true,force:true})}
})
