import json
from pathlib import Path
import plistlib
import shlex
import tempfile
import unittest
import uuid
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
import mac_relay
from peer_link import Endpoint,Mailbox,Letter
import resident as r


class Link(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        self.win=Endpoint("pc","codex","w1")
        self.mac=Endpoint("mac","claude","m1")
        self.now=100
        self.a=self.node("a",self.win,self.mac)
        self.b=self.node("b",self.mac,self.win)
        self.q=Letter("proj",str(uuid.uuid4()),"question",self.win,self.mac,"question",120,"a"*40,False)

    def node(self,name,local,remote):
        n=Mailbox(self.root/name,"proj",local,remote,clock=lambda:self.now)
        self.addCleanup(n.db.close)
        return n

    def emit(self,q):
        self.a.post(q)
        return self.a.transfer(q.mid,q.kind,self.b)

    def test_sleep_and_replay(self):
        q=self.q
        self.a.post(q)
        self.assertEqual(self.a.transfer(q.mid,q.kind,None),"queued")
        self.assertEqual(self.a.transfer(q.mid,q.kind,self.b,lose_receipt=True),"unknown")
        self.assertEqual(self.a.transfer(q.mid,q.kind,self.b),"accepted")
        self.assertEqual(self.b.accept("pc",q.encode()),"stored")
        with self.assertRaises(ValueError):
            self.b.accept("pc",replace(q,body="different").encode())
        self.assertEqual(self.b.db.execute("select count(*) from ledger").fetchone()[0],1)

    def test_single_claim_after_restart(self):
        q=self.q
        self.emit(q)
        def race(_):
            n=Mailbox(self.root/"b","proj",self.mac,self.win,clock=lambda:100)
            try:
                return n.claim(q.mid,q.kind,idle=True,readonly=True)
            finally:
                n.db.close()
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(race,range(2))),1)
        self.assertFalse(race(3))
        self.assertEqual(self.b.query("pc",q),"dispatching")

    def test_stale_revoked_expired(self):
        q=self.q
        self.emit(q)
        for m in (replace(q,project="other"),replace(q,target=replace(q.target,generation="m2")),
                  replace(q,sender=replace(q.sender,device="other"))):
            with self.assertRaises(ValueError):
                self.b.accept("pc",m.encode())
        with self.assertRaises(ValueError):
            self.b.accept("spoof",q.encode())
        for flag in ("paused","revoked"):
            setattr(self.b,flag,True)
            with self.assertRaises(ValueError):
                self.b.claim(q.mid,q.kind,idle=True,readonly=True)
            setattr(self.b,flag,False)
        self.now=q.expires
        with self.assertRaises(ValueError):
            self.b.claim(q.mid,q.kind,idle=True,readonly=True)

    def test_one_at_a_time_and_no_recursive_wake(self):
        q=self.q
        self.emit(q)
        other=replace(q,mid=str(uuid.uuid4()))
        self.emit(other)
        for idle,ro in ((False,True),(True,False)):
            self.assertFalse(self.b.claim(q.mid,q.kind,idle=idle,readonly=ro))
        self.assertTrue(self.b.claim(q.mid,q.kind,idle=True,readonly=True))
        self.b.read(q.mid,q.kind)
        self.assertFalse(self.b.claim(other.mid,q.kind,idle=True,readonly=True))
        answer=replace(q,kind="reply",sender=q.target,target=q.sender,body="result",revision="b"*40,dirty=True)
        self.b.post(answer)
        self.assertTrue(self.b.claim(other.mid,q.kind,idle=True,readonly=True))
        self.b.transfer(q.mid,"reply",self.a)
        self.assertFalse(self.a.claim(q.mid,"reply",idle=True,readonly=True))
        self.assertTrue(self.a.read(q.mid,"reply").dirty)
        self.emit(replace(q,kind="ack",body=""))
        self.assertFalse(self.b.claim(q.mid,"ack",idle=True,readonly=True))

    def test_explicit_continuation_and_stale_reply(self):
        q=replace(self.q,resume=True)
        self.emit(q)
        self.b.read(q.mid,q.kind)
        ans=replace(q,kind="reply",sender=q.target,target=q.sender,body="reply")
        self.b.post(ans)
        self.a.local=replace(q.sender,generation="w2")
        with self.assertRaises(ValueError):
            self.b.transfer(q.mid,"reply",self.a)
        self.a.local=q.sender
        self.b.transfer(q.mid,"reply",self.a)
        self.assertTrue(self.a.claim(q.mid,"reply",idle=True,readonly=True))
        self.assertFalse(self.a.claim(q.mid,"reply",idle=True,readonly=True))

    def test_stale_claim_does_not_block_other_ids(self):
        for changed in (False,True):
            for read in (False,True):
                q=replace(self.q,mid=str(uuid.uuid4()),target=self.b.local,expires=self.now+10)
                self.emit(q)
                self.assertTrue(self.b.claim(q.mid,q.kind,idle=True,readonly=True))
                if read:
                    self.b.read(q.mid,q.kind)
                if changed:
                    self.a.remote=replace(self.b.local,generation=uuid.uuid4().hex)
                else:
                    self.now+=11
                self.b=self.node("b",self.a.remote,self.win)
        q=replace(self.q,mid=str(uuid.uuid4()),target=self.b.local,expires=self.now+10)
        self.emit(q)
        self.assertTrue(self.b.claim(q.mid,q.kind,idle=True,readonly=True))
        self.assertEqual(self.b.db.execute("select count(*) from ledger where state='held'").fetchone()[0],4)

    def test_mac_settings(self):
        folder=self.root/"preview"
        script=self.root/"原会话 space"/"resident.py"
        mac_relay.export(folder,self.root/"python3",script)
        spec=plistlib.loads(next(folder.glob("*.plist")).read_bytes())
        self.assertEqual(spec["ProgramArguments"][-2:],[str(script),"serve"])
        for client in ("codex","claude"):
            settings=json.loads((folder/(client+".hooks.json")).read_text())
            hook=settings["hooks"]["Stop"][0]["hooks"][0]
            self.assertEqual(shlex.split(hook["command"])[-2],str(script))
            self.assertEqual(bool(hook.get("asyncRewake")),client=="claude")

    def test_ordinary_reply_keeps_stop_silent(self):
        root=self.root/"work"
        box=root/".local/peers"
        box.mkdir(parents=True)
        (root/"docs").mkdir()
        (root/"docs/discuss.py").touch()
        (box/"peer-settings.json").write_text('{"peers":["codex","claude"]}')
        (box/"provider.py").touch()
        db=r.db_open(self.root/"local")
        self.addCleanup(db.close)
        r.register(db,root,box)
        for client in r.CLIENTS:
            r.bind(db,str(box),client,str(uuid.uuid4()))
        p=r.project(db,root)
        r.post(db,p,"codex","one","question")
        r.reserve(db,"claude","one",p["claude"])
        r.interact(db,p,"claude","one","read")
        r.interact(db,p,"claude","one","answer","answer")
        event=dict(cwd=str(root),hook_event_name="Stop",stop_hook_active=False,session_id=p["codex"])
        self.assertIsNone(r.codex_stop(db,event))
        self.assertEqual(r.interact(db,p,"codex","one","read"),"answer")

    def test_codex_boundary(self):
        root=self.root/"项目"
        (root/"docs").mkdir(parents=True)
        (root/"docs/discuss.py").touch()
        box=root/".local/peers"
        box.mkdir(parents=True)
        (box/"peer-settings.json").write_text('{"peers":["codex","claude"]}')
        (box/"provider.py").touch()
        db=r.db_open(self.root/"state")
        self.addCleanup(db.close)
        r.register(db,root,box)
        sid=str(uuid.uuid4())
        r.bind(db,str(box),"codex",sid)
        r.bind(db,str(box),"claude",str(uuid.uuid4()))
        event=dict(cwd=str(root),session_id=sid,hook_event_name="Stop",stop_hook_active=False)
        self.assertIsNone(r.codex_stop(db,event))
        r.post(db,r.project(db,root),"claude","MID","never forward this")
        for change in (dict(stop_hook_active=True),dict(session_id="other"),dict(agent_id="sub")):
            self.assertIsNone(r.codex_stop(db,dict(event,**change)))
        result=r.codex_stop(db,event)
        self.assertEqual(result["decision"],"block")
        self.assertIn("MID",result["reason"])
        self.assertNotIn("never forward",result["reason"])
        self.assertIsNone(r.codex_stop(db,event))


if __name__=="__main__":
    unittest.main()
