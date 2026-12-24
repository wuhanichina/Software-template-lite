"""Local routing and failure checks. Never starts any model."""
import os
from pathlib import Path
import tempfile
import subprocess
import unittest
from unittest.mock import patch
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import discuss as d


class Discussion(unittest.TestCase):
    def test_senders_and_invitations(self):
        for role, default in (("codex","claude"), ("claude","codex"), ("antigravity","codex")):
            self.assertEqual(d.targets(role,"你们讨论一下"), (default,))
            others = set(d.PEERS) - {role}
            self.assertEqual(set(d.targets(role,"三方讨论")),others)
            for peer in others:
                self.assertEqual(d.targets(role, "请 " + peer + " 复核"), (peer,))
            for msg in ("你们讨论一下是什么意思","请不要三方讨论","如果问问 Claude","Codex 的用量",
                        "Gemini 4","查看旧意见","普通问题","不必找 Antigravity","“你们讨论一下”"):
                self.assertEqual(d.targets(role,msg), ())
        self.assertEqual(d.targets("codex", "找claude审查一下"), ("claude",))
        self.assertEqual(d.targets("codex", "让 Gemini 4 也来看看"), ("antigravity",))
        self.assertEqual(d.targets("claude", "请 Antigravity 参与讨论"), ("antigravity",))
        with patch.dict(os.environ, STUDIO_DISCUSSION_ACTIVE="1"):
            with self.assertRaises(ValueError):
                d.confirm("codex","三方讨论","loop")
        with self.assertRaises(ValueError):
            d.confirm("claude","三方讨论", "api_key=example")

    def test_role_and_selection(self):
        for sender in d.PEERS:
            choices = [peer for peer in d.PEERS if peer != sender]
            for invite in (choices[0], ",".join(choices)):
                self.assertEqual(d.confirm(sender, "", "C:/project https://example.org",
                                           role="00", invite=invite), tuple(invite.split(",")))
                for role in (None, "01", "02", "experience"):
                    with self.assertRaises(ValueError):
                        d.confirm(sender, "", "design", role=role, invite=invite)
        for invite in ("codex", "claude,claude", "unknown", ""):
            with self.assertRaises(ValueError):
                d.confirm("codex", "", "x", role="00", invite=invite)
        with self.assertRaises(ValueError):
            d.confirm("codex", "三方讨论", "x", role="02")
        with patch.dict(os.environ, STUDIO_DISCUSSION_ACTIVE="1"):
            with self.assertRaises(ValueError):
                d.confirm("codex", "", "x", role="00", invite="claude")

    def test_empty_content(self):
        with self.assertRaises(ValueError):
            d.confirm("codex", "问问Claude", "  ")
        with patch.object(d.subprocess, "run", return_value=subprocess.CompletedProcess(
                [], 0, stdout='{"peer":"claude","answer":"  "}')):
            with self.assertRaises(ValueError):
                d.call(Path("provider.py"), "claude", "test")

    def test_round_and_peer_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                d.reserve(Path(tmp), "design", 3, "a"*24)
        with patch.object(d, "PEERS", (*d.PEERS, "other")):
            with self.assertRaises(ValueError):
                d.confirm("codex", "", "design", role="00", invite="claude,antigravity,other")

    def test_two_worktrees_and_mock_provider(self):
        with tempfile.TemporaryDirectory() as tmp:
            main, other = Path(tmp)/'工作区', Path(tmp)/'second'
            def git(*args):
                return sp(['git','-c','user.name=Example','-c','user.email=example@example.invalid',
                           '-c','commit.gpgsign=false',*args], cwd=main)
            def sp(argv, cwd, data=None):
                return subprocess.run(argv, cwd=cwd, input=data, encoding='utf8', capture_output=True, check=True,
                                      env={k:v for k,v in os.environ.items() if k!='STUDIO_DISCUSSION_ACTIVE'}).stdout
            main.mkdir()
            git('init','-q','-b','main')
            (main/'.gitignore').write_text('/.local/peers/\n',encoding='utf8')
            git('add','.gitignore')
            git('commit','-qm','sample')
            git('worktree','add','-q','-b','review',str(other))
            box=main/'.local/peers'
            box.mkdir(parents=True)
            (box/'provider.py').write_text(
                "import json,sys,os\n"
                "assert os.environ['STUDIO_DISCUSSION_ACTIVE']=='1'\n"
                "prompt=sys.stdin.buffer.read().decode('utf8').replace('\\r\\n','\\n')\n"
                "assert prompt\n"
                "if prompt.endswith('END'):\n"
                "    print(json.dumps(dict(peer=sys.argv[1], answer='回复:'+prompt.split('BEGIN',1)[1])))\n"
                "    sys.exit()\n"
                "print(json.dumps(dict(peer=sys.argv[1], answer='offline-'+sys.argv[1])))\n",encoding='utf8')
            cmd=[sys.executable,'-B',str(Path(d.__file__).resolve())]
            for sender in d.PEERS:
                for receiver in d.PEERS:
                    if sender==receiver:
                        continue
                    argv=[*cmd,sender,'--trigger','请'+receiver+'复核','用例']
                    self.assertNotIn('offline-',sp(argv,other))
                    out=sp([*argv,'--send'],other)
                    self.assertIn('offline-'+receiver,out)
                    self.assertEqual(out,sp([*cmd,sender,'--show',out.splitlines()[0]],main))
            host = [*cmd, "codex", "--role", "00"]
            text = "中文代码 print(42) 🧪\n"*5000 + "END"
            long_cmd = [*host, "--invite", "claude", "--topic", "长文", "--send"]
            result = sp(long_cmd, other, "BEGIN"+text)
            self.assertTrue(result.rstrip().endswith("回复:"+text))
            self.assertEqual(result, sp([*host,"--show",result.splitlines()[0]],main))
            auto = [*host, "--invite", "claude,antigravity", "--topic", "暂停恢复", "--send"]
            def rejected(*args):
                with self.assertRaises(subprocess.CalledProcessError):
                    sp([*auto,*args],other)
            rejected("--follow-up","提前追问")
            sp([*host,"--pause"],main)
            self.assertEqual(sp([*host,"--status"],other).strip(),"paused")
            rejected("首问")
            self.assertIn("offline-claude",sp([*host,"--trigger","问问Claude","手动","--send"],other))
            sp([*host,"--resume"],other)
            self.assertEqual(sp([*host,"--status"],main).strip(),"configured")
            first=sp([*auto,"首问"],main)
            self.assertIn("offline-antigravity",first)
            self.assertEqual(first,sp([*auto,"首问"],other))
            rejected("替换首问")
            rejected("--follow-up","首问")
            takeover=[*cmd,"claude","--role","00","--invite","codex","--topic","暂停恢复","--send"]
            with self.assertRaises(subprocess.CalledProcessError) as duplicate:
                sp([*takeover,"首问"],other)
            self.assertIn("Round already used",duplicate.exception.stderr)
            self.assertIn("offline-codex",sp([*takeover,"--follow-up","反例"],other))
            rejected("--follow-up","第三轮")
            (box/"provider.py").unlink()
            self.assertEqual(sp([*host,"--status"],main).strip(),"unconfigured")
            with self.assertRaises(subprocess.CalledProcessError):
                sp([*host,"--invite","claude","--topic","新议题","--send","问题"],main)
            self.assertEqual(git('status','--porcelain'),'')

    def test_two_independent_answers_and_no_replay(self):
        calls=[]
        def model(path, name, prompt):
            calls.append((name,prompt))
            return {"answer":"test " + name + "\r\nnext", "model":"offline"}
        with tempfile.TemporaryDirectory() as wd:
            box=Path(wd).resolve()
            args=(box,"claude",d.targets("claude","三方讨论"),"问题","abc","identical input")
            body,ok=d.exchange(*args,run=model)
            self.assertTrue(ok)
            self.assertEqual(calls,[('codex','identical input'),('antigravity','identical input')])
            self.assertIn('test codex',body)
            self.assertIn('test antigravity',body)
            self.assertEqual((body,ok),d.exchange(*args,run=model))
            self.assertEqual(2,len(calls))
            with self.assertRaises(ValueError):
                d.read(box,"../other")

    def test_partial_reply(self):
        called=[]
        def model(path,name,prompt):
            called.append(name)
            if name=="claude":
                raise RuntimeError("simulate unavailable")
            return {"answer":"ok"}
        with tempfile.TemporaryDirectory() as wd:
            args=(Path(wd).resolve(),"codex",d.targets("codex","三方讨论"),"题目","s","p")
            r=d.exchange(*args,run=model)
            self.assertFalse(r[1])
            self.assertIn('antigravity\nok',r[0])
            self.assertEqual(r,d.exchange(*args,run=model))
            self.assertEqual(called,["claude","antigravity"])


if __name__ == "__main__":
    unittest.main()
