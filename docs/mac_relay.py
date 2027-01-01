"""Generate reviewable Mac settings or exercise the local relay in isolation."""
import argparse
import json
import os
from pathlib import Path
import plistlib
import shlex
import subprocess
import sys
import tempfile
import time


def export(dest, python, script):
    if not python.is_absolute() or not script.is_absolute():
        raise ValueError("Use absolute paths")
    dest.mkdir(mode=0o700, exist_ok=False)
    cmd=[str(python),"-I","-B",str(script)]
    label="local.softwaretemplatelite.relay"
    config={"Label":label,"ProgramArguments":[*cmd,"serve"],"RunAtLoad":True,
            "KeepAlive":True,"ThrottleInterval":30,"ProcessType":"Background"}
    (dest/(label+".plist")).write_bytes(plistlib.dumps(config))
    for client,events in (("claude",["SessionStart","Stop"]),("codex",["Stop"])):
        hook={"type":"command","command":shlex.join(cmd+["hook" if client=="claude" else "codex-stop"])}
        if client=="claude":
            hook.update(asyncRewake=True,timeout=86400)
        else:
            hook.update(timeout=10)
        settings={"hooks":{event:[{"hooks":[hook]}] for event in events}}
        (dest/(client+".hooks.json")).write_text(json.dumps(settings,indent=2),"utf8")


def exercise(home,cmd,env):
    """Synthetic events only. No real user account or model."""
    import uuid
    root=home/"中文 验证"
    box=root/".local/peers"
    box.mkdir(parents=True)
    (root/"docs").mkdir()
    (root/"docs/discuss.py").touch()
    (box/"provider.py").touch()
    (box/"peer-settings.json").write_text('{"peers":["codex","claude"]}',"utf8")
    codex,claude=str(uuid.uuid4()),str(uuid.uuid4())
    sessions=home/".claude/sessions"
    sessions.mkdir(parents=True)
    (sessions/"test.json").write_text(json.dumps(dict(cwd=str(root),sessionId=claude,status="idle")),"utf8")
    def call(client,*args,data="",expected=0):
        child=env.copy()
        if client=="codex":
            child["CODEX_THREAD_ID"]=codex
        else:
            child["CLAUDE_CODE_SESSION_ID"]=claude
        result=subprocess.run(cmd+list(args),input=data.encode(),capture_output=True,
                              env=child,cwd=root,timeout=12)
        if result.returncode!=expected:
            raise RuntimeError((args,result.stderr.decode("utf8","replace")))
        return (result.stderr if expected else result.stdout).decode("utf8").strip()
    call("codex","register",str(root),str(box))
    for actor in ("codex","claude"):
        call(actor,"join",actor)
    for sender,target in (("claude","codex"),("codex","claude")):
        sid,action,code=(codex,"codex-stop",0) if target=="codex" else (claude,"hook",2)
        event=json.dumps(dict(cwd=str(root),session_id=sid,hook_event_name="Stop",
                              stop_hook_active=False),ensure_ascii=False)
        mid=str(uuid.uuid4())
        call(sender,"post",mid,data="验证")
        if mid not in call(target,action,data=event,expected=code):
            raise RuntimeError("Wrong notification")
        if call(target,"read",mid)!="验证":
            raise RuntimeError("Wrong body")
        call(target,"answer",mid,data="收到")
        stop=json.dumps(dict(cwd=str(root),session_id=codex,hook_event_name="Stop",stop_hook_active=False))
        if call("codex","codex-stop",data=stop):
            raise RuntimeError("Unexpected continuation")
        if call(sender,"read",mid)!="收到":
            raise RuntimeError("Wrong reply")
        call(sender,"ack",mid)
    if json.loads(call("codex","outstanding")):
        raise RuntimeError("Unfinished delivery")
    print("Synthetic CLI: two directions, UTF-8, acknowledgments and empty queue passed")



def probe():
    if sys.platform!="darwin":
        raise SystemExit("Run this native probe on macOS")
    script=Path(__file__).resolve().with_name("resident.py")
    with tempfile.TemporaryDirectory() as tmp:
        home=Path(tmp).resolve()
        env={"HOME":str(home),"PATH":"/usr/bin:/bin:/usr/sbin:/sbin"}
        python=Path(sys.executable)
        export(home/"config",python,script)
        subprocess.run(["/usr/bin/plutil","-lint",*map(str,(home/"config").glob("*.plist"))],check=True)
        state=home/"Library/Application Support/SoftwareTemplateLite/relay"
        cmd=[str(python),"-I","-B",str(script)]
        check=subprocess.check_output([str(python),"-I","-B","-c",
            "from pathlib import Path;print(Path.home().resolve())"],env=env,text=True)
        if Path(check.strip())!=home:
            raise RuntimeError("Isolated home required")
        worker=subprocess.Popen(cmd+["serve"],cwd=home,env=env)
        try:
            status=state/"status.json"
            end=time.monotonic()+10
            while not status.exists() and time.monotonic()<end:
                time.sleep(0.2)
            if json.loads(status.read_text("utf8"))["pid"]!=worker.pid:
                raise RuntimeError("Missing heartbeat")
            subprocess.run(cmd+["serve"],timeout=6,cwd=home,env=env,check=True)
            if worker.poll() is not None:
                raise RuntimeError("Original worker stopped")
            exercise(home,cmd,env)
            print("macOS: isolated startup, heartbeat and exclusive lock passed")
        finally:
            if worker.poll() is None:
                worker.terminate()
            worker.wait(timeout=8)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export",type=Path,help="New directory for settings only")
    opts=parser.parse_args()
    if opts.export:
        if sys.platform!="darwin":
            parser.error("Generate settings on the target Mac")
        export(opts.export,Path(sys.executable),Path.home()/".local/share/SoftwareTemplateLite/peers/v1/resident.py")
    else:
        probe()
