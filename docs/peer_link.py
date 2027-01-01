"""Offline v2 transport boundary. No shell, network, client invocation or v1 writes."""
import hashlib
import json
import re
import sqlite3
import time
import uuid
from dataclasses import dataclass, asdict, replace
from pathlib import Path


@dataclass(frozen=True)
class Endpoint:
    device: str
    client: str
    generation: str

    def __post_init__(self):
        if self.client not in ("codex","claude") or not all(
                re.fullmatch(r"[A-Za-z0-9_-]{1,80}", s) for s in (self.device,self.generation)):
            raise ValueError("Invalid endpoint")


@dataclass(frozen=True)
class Letter:
    project: str
    mid: str
    kind: str
    sender: Endpoint
    target: Endpoint
    body: str
    expires: int
    revision: str
    dirty: bool
    resume: bool = False
    version: int = 2

    def encode(self):
        if (self.version != 2 or self.kind not in ("question","reply","ack")
                or str(uuid.UUID(self.mid)) != self.mid or not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}",self.project)
                or type(self.expires) is not int or type(self.dirty) is not bool or type(self.resume) is not bool
                or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}",self.revision)
                or not isinstance(self.body,str) or (self.kind=="ack") != (not self.body.strip())):
            raise ValueError("Invalid envelope")
        return json.dumps(asdict(self),sort_keys=True,ensure_ascii=False,separators=(",",":"))

    @classmethod
    def decode(cls,raw):
        fields=json.loads(raw)
        for key in ("sender","target"):
            fields[key]=Endpoint(**fields[key])
        obj=cls(**fields)
        if obj.encode()!=raw:
            raise ValueError("Noncanonical envelope")
        return obj


class Mailbox:
    """One local project endpoint. Only a trusted adapter supplies the authenticated peer."""
    def __init__(self,path,project,local,remote,clock=time.time):
        self.local,self.remote,self.project,self.clock=local,remote,project,clock
        self.revoked=False
        self.paused=False
        self.db=sqlite3.connect(path,timeout=5)
        self.db.execute("""CREATE TABLE IF NOT EXISTS ledger(
          project TEXT, device TEXT, client TEXT, mid TEXT, kind TEXT,
          side TEXT, envelope TEXT, digest TEXT, state TEXT,
          PRIMARY KEY(project,device,client,mid,kind))""")

    def key(self,mid,kind):
        return (self.project,self.local.device,self.local.client,mid,kind)

    def row(self,mid,kind):
        return self.db.execute("""SELECT side,envelope,digest,state FROM ledger WHERE
          project=? AND device=? AND client=? AND mid=? AND kind=?""",self.key(mid,kind)).fetchone()

    def validate(self,m,side):
        pair=(self.local,self.remote) if side=="out" else (self.remote,self.local)
        if self.paused or self.revoked or m.project!=self.project or (m.sender,m.target)!=pair:
            raise ValueError("Route not authorized or stale")
        if self.clock()>=m.expires:
            raise ValueError("Expired")

    def record(self,m,side):
        self.validate(m,side)
        raw=m.encode()
        digest=hashlib.sha256(raw.encode()).hexdigest()
        existing=self.row(m.mid,m.kind)
        if existing:
            if existing[0]!=side or existing[2]!=digest:
                raise ValueError("Conflicting replay")
            return existing[3]
        if m.kind!="question":
            prior=self.row(m.mid,"question" if m.kind=="reply" else "reply")
            if not prior or prior[0]==side:
                raise ValueError("Missing predecessor")
            old=Letter.decode(prior[1])
            if (old.target,old.sender,old.expires,old.resume)!=(m.sender,m.target,m.expires,m.resume):
                raise ValueError("Stale conversation")
            if side=="out" and prior[3]!="read":
                raise ValueError("Read before answering")
            if side=="out":
                self.set_state(old,"finished")
        state="queued" if side=="out" else "stored"
        self.db.execute("insert into ledger values(?,?,?,?,?,?,?,?,?)",
                        (*self.key(m.mid,m.kind),side,raw,digest,state))
        return state

    def post(self,m):
        with self.db:
            self.db.execute("begin immediate")
            return self.record(m,"out")

    def accept(self,peer,raw):
        if peer!=self.remote.device:
            raise ValueError("Wrong peer")
        m=Letter.decode(raw)
        with self.db:
            self.db.execute("begin immediate")
            return self.record(m,"in")

    def query(self,peer,m):
        if peer!=self.remote.device:
            raise ValueError("Wrong peer")
        self.validate(m,"in")
        row=self.row(m.mid,m.kind)
        if not row:
            return None
        if row[:2]!=("in",m.encode()):
            raise ValueError("Conflicting replay")
        return row[3]

    def transfer(self,mid,kind,dest,*,lose_receipt=False):
        row=self.row(mid,kind)
        if not row or row[0]!="out":
            raise ValueError("No outgoing message")
        m=Letter.decode(row[1])
        self.validate(m,"out")
        if row[3]=="accepted":
            return "accepted"
        if dest is None:
            return "queued"
        # Read before replay. Only a confirmed absence permits retransmission.
        if dest.query(self.local.device,m) is None:
            dest.accept(self.local.device,row[1])
        if lose_receipt:
            return "unknown"
        with self.db:
            self.set_state(m,"accepted")
        return "accepted"

    def set_state(self,m,state):
        self.db.execute("""UPDATE ledger SET state=? WHERE project=? AND device=?
          AND client=? AND mid=? AND kind=?""",(state,*self.key(m.mid,m.kind)))

    def claim(self,mid,kind,*,idle,readonly):
        # Only the owning process can request a wake. No automatic follow-up.
        with self.db:
            self.db.execute("begin immediate")
            row=self.row(mid,kind)
            if not row or row[0]!="in" or row[3]!="stored" or not idle or not readonly:
                return False
            m=Letter.decode(row[1])
            self.validate(m,"in")
            if kind=="ack" or (kind=="reply" and not m.resume):
                return False
            active=self.db.execute("""SELECT envelope FROM ledger WHERE project=? AND device=?
                    AND client=? AND side='in' AND (state='dispatching' OR (state='read' AND kind!='ack'))""",
                    self.key(mid,kind)[:3]).fetchall()
            for (raw,) in active:
                prior=Letter.decode(raw)
                if (prior.sender,prior.target)!=(self.remote,self.local) or self.clock()>=prior.expires:
                    self.set_state(prior,"held")
                else:
                    return False
            self.set_state(m,"dispatching")
            return True

    def read(self,mid,kind):
        with self.db:
            self.db.execute("begin immediate")
            row=self.row(mid,kind)
            if not row or row[0]!="in":
                raise ValueError("No incoming message")
            m=Letter.decode(row[1])
            self.validate(m,"in")
            if row[3]!="finished":
                self.set_state(m,"read")
            return m


def demo():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temp:
        win=Endpoint("asynchronous-pc","codex","one")
        mac=Endpoint("laptop","claude","two")
        a=Mailbox(Path(temp)/"a.sqlite","demo",win,mac)
        b=Mailbox(Path(temp)/"b.sqlite","demo",mac,win)
        try:
            for source,dest in ((a,b),(b,a)):
                q=Letter("demo",str(uuid.uuid4()),"question",source.local,dest.local,
                         "31+12",int(time.time())+300,"a"*40,False)
                source.post(q)
                steps=[source.transfer(q.mid,q.kind,None),
                       source.transfer(q.mid,q.kind,dest,lose_receipt=True),
                       source.transfer(q.mid,q.kind,dest)]
                if not dest.claim(q.mid,q.kind,idle=True,readonly=True):
                    raise RuntimeError("delivery failed")
                dest.read(q.mid,q.kind)
                dest.post(replace(q,kind="reply",sender=q.target,target=q.sender,body="43"))
                dest.transfer(q.mid,"reply",source)
                answer=source.read(q.mid,"reply")
                if answer.body!="43":
                    raise RuntimeError("wrong answer")
                source.post(replace(q,kind="ack",body=""))
                source.transfer(q.mid,"ack",dest)
                print(source.local.client,"->",dest.local.client,*steps,dest.read(q.mid,"ack").kind)
        finally:
            a.db.close()
            b.db.close()


if __name__=="__main__":
    demo()
