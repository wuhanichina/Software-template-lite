"""On-demand local peer discussion; no daemon, automatic retries or account setup."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

PEERS = ("codex", "claude", "antigravity")
DEFAULT = {"codex": "claude", "claude": "codex", "antigravity": "codex"}


def targets(sender, trigger):
    """Use only an invitation from this user turn. Never scan a transcript."""
    q = re.sub(r"[\s!！。，,?？、:：]+", "", trigger.casefold())
    q = re.sub(r"gemini(?:4)?|agy", "antigravity", q)
    if not q or len(q) > 80 or sender not in PEERS:
        return ()
    if re.search(r'不|别|勿|无需|取消|禁止|仅查看|查收|旧意见|如果|举例|引述|提到|用量|安装|登录|“|”|"', q):
        return ()
    head = r"(?:请|让|先|那就|现在|你|去|我想|我希望|帮我|麻烦|再|也)*"
    end = r"(?:一下|下|吧|好吗|可以吗|呢|这个方案|这个问题)?"
    if re.fullmatch(head + r"(?:你们)?三方(?:一起)?讨论(?:一下)?(?:吧)?", q):
        return tuple(x for x in PEERS if x != sender)
    if re.fullmatch(head + r"你们(?:俩)?(?:先|再|一起)?讨论一下(?:吧)?", q):
        return (DEFAULT[sender],)
    names = [x for x in PEERS if x in q]
    if len(names) != 1 or names[0] == sender:
        return ()
    other = names[0]
    ask = r"(?:问问|问下|问一下|咨询|请教|听听|听一下|找一下|邀请|征求|叫上|问)"
    if re.fullmatch(head + ask + other + r"(?:的意见|的看法)?" + end, q):
        return (other,)
    action = r"(?:看法|意见|观点|建议|参与|讨论|复核|评审|评议|评估|评价|判断|分析|看看|看|审阅|把关|怎么说|怎么看|提意见|给建议|谈谈|聊聊|回答|反馈)"
    prefix = r"(?:和|跟|与|找|看|看看|请|交给|听听|问问|邀请|让)?"
    if re.fullmatch(head + prefix + other + r"(?:来|也|先|再|一起|独立|帮忙|参与|的|给个|给出|做一次|提个|说说)*" + action + end, q):
        return (other,)
    return ()


def git(*argv):
    return subprocess.check_output(["git", *argv], encoding="utf-8", timeout=15).strip()


def location():
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    if common.name != ".git" or git("rev-parse", "--is-bare-repository") != "false":
        raise ValueError("A local working tree is required.")
    root = common.parent.resolve()
    box = root / ".local/peers"
    if box.resolve() != box or subprocess.run(
        ["git", "-C", str(root), "check-ignore", "-q", "--", ".local/peers/test.md"]
    ).returncode:
        raise ValueError("The local mailbox must be outside version control.")
    return box


def confirm(sender, trigger, question):
    peers = targets(sender, trigger)
    if not peers or os.getenv("STUDIO_DISCUSSION_ACTIVE"):
        raise ValueError("No explicit invitation or nested request. Nothing sent.")
    if not 1 <= len(question) <= 3200 or re.search(
        r"(?i)\x00|[a-z]:[\\/]|https?://|[\w.+-]+@[\w.-]+|-----BEGIN |sk-[\w-]{10,}|bearer\s|ghp_|github_pat_", question
    ):
        raise ValueError("Use a short, non-sensitive standalone question.")
    return peers


def call(client, peer, prompt):
    """Machine-specific transport. No executable or file name comes from a message."""
    env = dict(os.environ, STUDIO_DISCUSSION_ACTIVE="1", PYTHONUTF8="1")
    p = subprocess.run([sys.executable, "-I", "-B", str(client), peer],
                       input=prompt, encoding="utf8", env=env, cwd=client.parent,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       timeout=360, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if p.returncode:
        raise RuntimeError("provider unavailable")
    data = json.loads(p.stdout)
    if data.get("peer") != peer or not isinstance(data.get("answer"), str) or not 0 < len(data["answer"].strip()) <= 12000:
        raise ValueError("invalid response")
    return data


def publish(path, text):
    pending = path.with_suffix(".part")
    with pending.open("x", encoding="utf8") as f:
        f.write(text)
    os.replace(pending, path)


def exchange(box, sender, peers, question, baseline, prompt, run=call):
    # One ID per question; small group, one reply per invitee. Never forward a peer's reply.
    signature = json.dumps([baseline, sender, peers, prompt], ensure_ascii=False).encode()
    uid = hashlib.sha256(signature).hexdigest()[:24]
    thread = box / "rounds" / uid
    if not thread.resolve().is_relative_to(box.resolve()):
        raise ValueError("invalid local destination")
    try:
        thread.mkdir(parents=True)
    except FileExistsError:
        return read(box, uid)
    publish(thread / "question.md", f"{sender} → {', '.join(peers)}\n{baseline}\n\n{question}\n")
    for peer in peers:
        record = {"target": peer, "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        try:
            data = run(box / "provider.py", peer, prompt)
            body = data["answer"].strip()
            record.update(status="ok", model=data.get("model"), sha256=hashlib.sha256(body.encode()).hexdigest())
            publish(thread / (peer + ".md"), body)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError):
            record.update(status="unavailable")
        publish(thread / (peer + ".json"), json.dumps(record, ensure_ascii=False))
    publish(thread / "done", "complete")
    return read(box, uid)


def read(box, uid):
    if not re.fullmatch("[0-9a-f]{24}", uid):
        raise ValueError("invalid discussion id")
    path = box / "rounds" / uid
    if not path.resolve().is_relative_to(box.resolve()):
        raise ValueError("invalid local path")
    if not (path / "done").exists():
        return uid + " · 尚无完整回信，请查原记录，不重复发送。", False
    lines = [uid, (path / "question.md").read_text("utf8")]
    ok = True
    for peer in PEERS:
        stamp = path / (peer + ".json")
        if not stamp.exists():
            continue
        receipt = json.loads(stamp.read_text("utf8"))
        if receipt["status"] != "ok":
            lines.append(peer + " · 未取得有效回信，不自动重试。")
            ok = False
            continue
        body = (path / (peer + ".md")).read_text("utf8")
        if hashlib.sha256(body.encode()).hexdigest() != receipt["sha256"]:
            raise ValueError("stored response changed")
        lines.append(peer + "\n" + body)
    return "\n\n".join(lines), ok


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sender", choices=PEERS)
    p.add_argument("question", nargs="?")
    p.add_argument("--trigger", default="")
    action = p.add_mutually_exclusive_group()
    action.add_argument("--send", action="store_true")
    action.add_argument("--show")
    action.add_argument("--recent", action="store_true")
    args = p.parse_args()
    box = location()
    if args.show:
        result, ok = read(box, args.show)
    elif args.recent:
        for path in sorted((box / "rounds").glob("*/question.md"), key=lambda f: f.stat().st_mtime, reverse=True)[:10]:
            print(path.parent.name, path.read_text("utf8").splitlines()[0])
        return
    else:
        question = (args.question if args.question is not None else sys.stdin.read()).strip()
        peers = confirm(args.sender, args.trigger, question)
        baseline = git("rev-parse", "--verify", "refs/heads/main")
        prompt = ("请作为独立同行，仅就以下脱敏问题用中文简短回答。给出依据、必要条件与可能的反例。"
                  "不执行操作，不读取其他资料，不调用工具，不联系其他模型。若题目有回传标记，请原样保留。\n\n" + question)
        if not args.send:
            print(args.sender, "→", ", ".join(peers), baseline, "\n", prompt)
            return
        client = box / "provider.py"
        if not client.is_file() or client.resolve() != client:
            p.error("No local provider configured. Nothing sent.")
        result, ok = exchange(box, args.sender, peers, question, baseline, prompt)
    print(result)
    if not ok:
        raise SystemExit(2)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        sys.exit(str(e))
