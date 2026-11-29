#!/usr/bin/env python3
"""session_digest.py: 把一个项目的 Claude Code 会话记录压缩成 recap 用的摘要。

读取 ~/.claude/projects/<编码后的项目路径>/*.jsonl（Claude Code 的会话记录），输出一份 markdown：
  1. 离开检测：用户上次离开了多久、AI 在用户离开期间工作到什么时候
  2. 最近一次上下文压缩摘要的节选（用户意图 / 待办 / 当前工作 / 下一步）
  3. 决策台账（全程）：把"按推荐实施""先快进"这类短回复，和 AI 当时提出的问题拼在一起
  4. 时间线（时间窗内）：用户说了什么 → AI 本轮结论 → AI 留给用户的问题

只用 Python 标准库。默认把结果写进系统临时目录，只在屏幕上打印路径，
这样在 Windows 控制台（GBK 编码）下也不会乱码。用 Read 工具读那个文件即可。

用法：
  python session_digest.py --project "C:/path/to/project"            # 时间窗 = 自用户上次离开
  python session_digest.py --project . --since 3d                   # 最近 3 天
  python session_digest.py --project . --since all --out digest.md  # 全部历史
  python session_digest.py --project . --until 2026-11-25T12:54:00Z # 回放：只看这个时间之前
"""
import argparse
import json
import os
import re
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

PROJECTS_ROOT = Path.home() / ".claude" / "projects"

SYS_RE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
PASTE_TAG_RE = re.compile(r"</?pasted_content[^>]*>")
CMD_NAME_RE = re.compile(r"<command-name>(.*?)</command-name>", re.S)
CMD_ARGS_RE = re.compile(r"<command-args>(.*?)</command-args>", re.S)
TASK_STATUS_RE = re.compile(r"<status>(.*?)</status>", re.S)
TASK_SUMMARY_RE = re.compile(r"<summary>(.*?)</summary>", re.S)
# 压缩摘要末尾给 AI 的固定提示语，对 recap 没用
COMPACT_BOILERPLATE = "If you need specific details from before compaction"
# 纯粹的"继续"类回复：不携带决策信息，不进台账
CONTINUE_RE = re.compile(r"^(继续|继续任务|接着做|接着|好，?接着\S{0,2}|go on|continue|try again)[。.!！]?$", re.I)
# 像是在表达方向或纠偏的用词，用来给台账里的长消息打 ⭐
DIRECTION_RE = re.compile(r"不合理|不对|不太一样|应该|不要|别再|改成|改为|我觉得|我想|目标|主线|方向|重点|必须|优先|先别|不需要")
# 压缩摘要里值得保留的小节（Claude Code 的压缩摘要用英文小标题）
SECTION_KEYS = ("primary request", "pending", "current work", "next step")


@dataclass
class Turn:
    """一"轮"= 一条用户（或其他会话、后台通知）消息，加上 AI 随后的全部动作。"""
    ts: datetime
    session: str
    kind: str                 # human / peer（其他会话转达）/ command / event（后台通知）
    text: str
    last_ts: datetime = None  # AI 在这一轮里最后一次活动的时间
    final: str = ""           # AI 这一轮最后一段文字
    recap: str = ""           # AI 这一轮 wrap_up 里的 recap（最精炼的结论）
    ask: str = ""             # AI 这一轮结束时留给用户的问题
    options: list = field(default_factory=list)  # 那个问题的按钮选项
    choices: list = field(default_factory=list)  # AskUserQuestion 选择题：(问题, 用户的回答, 回答时间)
    notes: list = field(default_factory=list)    # AI 这一轮最近几段文字：(时间, 文字)，看进行中那一轮的最新进展
    tools: int = 0


def parse_time(ts):
    """ISO 时间字符串 → 本地时区的 datetime。没写时区的输入按本地时间理解。"""
    dt = datetime.fromisoformat(ts.strip().replace("Z", "+00:00"))
    return dt.astimezone()


def fmt(dt):
    return dt.strftime("%m-%d %H:%M")


def hours(delta):
    return max(delta.total_seconds() / 3600, 0)


def cut(text, n):
    return text if len(text) <= n else text[: n - 1] + "…"


def clean(text):
    text = SYS_RE.sub("", text)
    text = PASTE_TAG_RE.sub("", text)
    return re.sub(r"\s+", " ", text).strip()


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(
        b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text"
    )


def has_tool_result(content):
    return isinstance(content, list) and any(
        isinstance(b, dict) and b.get("type") == "tool_result" for b in content
    )


def encode_project(path):
    """Claude Code 的目录命名规则：路径里每个非字母数字字符都换成 '-'。"""
    return re.sub(r"[^A-Za-z0-9]", "-", str(path))


def find_transcript_dir(project):
    direct = PROJECTS_ROOT / encode_project(project)
    if direct.is_dir():
        return direct
    # 兜底：在每个目录的前几个记录里找 "cwd" 等于该项目路径的
    target = os.path.normcase(os.path.abspath(project))
    for cand in PROJECTS_ROOT.iterdir() if PROJECTS_ROOT.is_dir() else []:
        for f in list(cand.glob("*.jsonl"))[:3]:
            with f.open(encoding="utf-8", errors="replace") as fh:
                for _, line in zip(range(40), fh):
                    m = re.search(r'"cwd":"((?:[^"\\]|\\.)*)"', line)
                    if m and os.path.normcase(json.loads('"%s"' % m.group(1))) == target:
                        return cand
    return None


def wanted(line):
    """便宜的预筛：只解析可能有用的行，跳过体积最大的工具结果行。"""
    if '"type":"assistant"' in line:
        return True
    if '"type":"user"' in line:
        # 工具结果里只有 AskUserQuestion 的答案（带 "answers"）有用
        return '"tool_use_id"' not in line or '"answers":' in line
    return False


def classify_prompt(text, kind):
    """把用户消息归类，并把斜杠命令整理成可读的形式。返回 (kind, text)，跳过时返回 None。"""
    if kind == "peer":
        return "peer", text
    if kind != "human":
        # 后台任务通知：只留状态和一句话摘要
        status, summary = TASK_STATUS_RE.search(text), TASK_SUMMARY_RE.search(text)
        if status or summary:
            text = "后台任务" + (f"（{status.group(1).strip()}）" if status else "")
            text += "：" + (summary.group(1).strip() if summary else "")
        return "event", text
    if text.startswith("[Request interrupted"):
        return "command", "（打断了 AI）"
    if text.startswith("<local-command"):
        return None
    name = CMD_NAME_RE.search(text)
    if name:
        args = CMD_ARGS_RE.search(text)
        args = clean(args.group(1)) if args else ""
        shown = f"{name.group(1).strip()} {args}".strip()
        # 带长参数的斜杠命令（比如 /impeccable <一大段需求>）其实是一条真正的需求
        return ("human" if len(args) > 20 else "command"), shown
    return "human", text


def read_transcript(path, until):
    turns, compacts = [], []
    cur = None
    has_origin = False  # 新版记录的用户消息带 origin 字段；旧版没有
    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not wanted(line):
                continue
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if o.get("isSidechain") or not o.get("timestamp"):
                continue  # 子代理的内部对话不算
            ts = parse_time(o["timestamp"])
            if until and ts > until:
                continue
            content = (o.get("message") or {}).get("content")

            if o.get("type") == "assistant":
                # 应用自己插入的占位消息（API 报错、"No response requested."）不是 AI 的工作
                synthetic = (o.get("message") or {}).get("model") == "<synthetic>"
                if cur is None or synthetic or o.get("isApiErrorMessage"):
                    continue
                cur.last_ts = ts
                for b in content if isinstance(content, list) else []:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "text" and b.get("text", "").strip():
                        cur.final = b["text"]
                        cur.notes = (cur.notes + [(ts, b["text"])])[-3:]
                    elif b.get("type") == "tool_use":
                        cur.tools += 1
                        inp = b.get("input") or {}
                        # 桌面版每轮结尾的 wrap_up：recap 是结论，ask/actions 是留给用户的问题和按钮
                        if b.get("name") == "mcp__ccd_turn__wrap_up":
                            cur.recap = inp.get("recap") or cur.recap
                            cur.ask = inp.get("ask") or ""
                            cur.options = [
                                a.get("label") or a.get("action") or ""
                                for a in inp.get("actions") or []
                                if isinstance(a, dict)
                            ]
                continue

            # 以下都是 type == "user" 的行
            if o.get("isCompactSummary"):
                compacts.append((ts, SYS_RE.sub("", text_of(content))))
                continue
            if o.get("isMeta"):
                continue
            result = o.get("toolUseResult")
            if isinstance(result, dict) and isinstance(result.get("answers"), dict):
                if cur is not None:
                    for q, a in result["answers"].items():
                        a = clean(str(a))
                        if a.startswith("[User did not answer"):
                            a = "（没选，直接回了一条消息，见下一条）"
                        cur.choices.append((clean(q), a, ts))
                continue
            if has_tool_result(content):
                continue
            origin = o.get("origin")
            if isinstance(origin, dict):
                has_origin = True
                kind = origin.get("kind") or "event"
            elif has_origin:
                continue  # 新版记录里没有 origin 的用户行不是人发的
            else:
                kind = "human"
            text = clean(text_of(content))
            if not text:
                continue
            got = classify_prompt(text, kind)
            if got is None:
                continue
            cur = Turn(ts=ts, session=path.stem[:8], kind=got[0], text=got[1], last_ts=ts)
            turns.append(cur)
    return turns, compacts


def load(tdir, until):
    turns, compacts, sessions, seen = [], [], [], set()
    for f in sorted(tdir.glob("*.jsonl")):
        t, c = read_transcript(f, until)
        humans = [x for x in t if x.kind == "human"]
        if humans:
            sessions.append((f.stem[:8], len(humans), humans[0].ts, humans[-1].ts))
        compacts.extend(c)
        for x in t:
            # 分叉出来的会话会复制前半段历史，按"时间 + 文本"去重
            key = (x.ts.isoformat(timespec="seconds"), x.text[:80])
            if key not in seen:
                seen.add(key)
                turns.append(x)
    turns.sort(key=lambda x: x.ts)
    compacts.sort(key=lambda x: x[0])
    return turns, compacts, sessions


def find_absence(turns, gap):
    """找最近一次"用户离开 ≥ gap"。返回 (离开前最后一条, 回来后第一条, AI 最后活动时间)。"""
    idx = [i for i, t in enumerate(turns) if t.kind in ("human", "peer", "command")]
    for a, b in zip(reversed(idx[:-1]), reversed(idx[1:])):
        if turns[b].ts - turns[a].ts >= gap:
            # 只算 AI 真正干了活的轮次；没有输出的后台通知不算"工作"
            worked = [t.last_ts for t in turns[a:b] if t.last_ts and (t.final or t.tools)]
            return turns[a], turns[b], max(worked) if worked else turns[a].ts
    return None


def resolve_since(spec, turns, absence, now):
    if spec == "all":
        return None
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([hd])", spec)
    if m:
        n = float(m.group(1))
        return now - (timedelta(hours=n) if m.group(2) == "h" else timedelta(days=n))
    if spec == "auto":
        if absence:
            return absence[0].ts
        present = [t for t in turns if t.kind in ("human", "peer", "command")]
        return present[0].ts if present else None
    return parse_time(spec)


def ask_of(turn):
    """AI 在这一轮结尾问了用户什么。没有 wrap_up 的旧记录，退而取以问号结尾的最后一句话。"""
    if turn.ask:
        opts = [o for o in turn.options if o]
        return turn.ask + (f"［{' / '.join(opts)}］" if opts else "")
    text = turn.final.strip()
    if not clean(text).endswith(("？", "?")):
        return ""
    # 没有 wrap_up 时，AI 常在结尾列出好几个问题；按行取带问号的句子，保住每个问题的开头
    lines = [clean(line) for line in text.splitlines() if line.strip()]
    asked = [line for line in lines[-6:] if "？" in line or "?" in line]
    return cut(" ".join(asked[-4:]), 300)


def compact_excerpt(text, per_section=1500):
    text = text.split(COMPACT_BOILERPLATE)[0]
    parts = re.split(r"\n(?=#{1,3}\s)", text)
    keep = [
        cut(p.strip(), per_section)
        for p in parts
        if any(k in p.strip().split("\n", 1)[0].lower() for k in SECTION_KEYS)
    ]
    return "\n\n".join(keep) if keep else cut(text.strip(), per_section * 2)


def ledger_lines(turns, limit):
    lines, prev = [], None
    for t in turns:
        if t.kind in ("human", "peer") and not CONTINUE_RE.match(t.text):
            who = "你" if t.kind == "human" else "其他会话转达"
            asked = ask_of(prev) if prev else ""
            # 长回复里的方向和纠偏最容易在 recap 里丢，打星并多留一些字
            star = "⭐方向 " if len(t.text) >= 30 and DIRECTION_RE.search(t.text) else ""
            n = 240 if star else 130
            if asked:
                lines.append(f"- {fmt(t.ts)} · AI 问：{cut(asked, 260)} → {star}{who}：{cut(t.text, n)}")
            else:
                lines.append(f"- {fmt(t.ts)} · {star}{who}：{cut(t.text, n)}")
        for q, a, answered in t.choices:
            lines.append(f"- {fmt(answered)} · 选择题：{cut(q, 110)} → 你：{cut(a, 100)}")
        prev = t
    return lines[-limit:]


def timeline_lines(turns, since, max_ai):
    out, prev = [], None
    for t in turns:
        if since and t.ts < since:
            prev = t
            continue
        if t.kind == "command":
            out.append(f"- {fmt(t.ts)} · {t.text}")
        else:
            label = {"human": "你", "peer": "其他会话", "event": "后台通知"}.get(t.kind, t.kind)
            out.append(f"\n### {fmt(t.ts)} · {label}：{cut(t.text, 300)}")
            asked = ask_of(prev) if prev else ""
            if t.kind != "event" and asked and len(t.text) <= 30:
                out.append(f"- 回应的是：{cut(asked, 260)}")
            for q, a, answered in t.choices:
                out.append(f"- 选择题（{fmt(answered)} 回答）：{cut(q, 150)} → 你选：{cut(a, 120)}")
        if t.kind != "command":
            conclusion = t.recap or clean(t.final)
            if conclusion:
                end = fmt(t.last_ts) if t.last_ts else fmt(t.ts)
                out.append(f"- AI 本轮（工具 {t.tools} 次，到 {end}）：{cut(conclusion, max_ai)}")
            # 用户问了实质性问题时，AI 回答的开头通常就是结论，值得多留一点
            if t.recap and t.final and len(t.text) >= 30:
                out.append(f"- AI 回答开头：{cut(clean(t.final), 300)}")
        if t.ask:
            out.append(f"- AI 留给你的问题：{cut(ask_of(t), 160)}")
        # 最后一轮可能还在进行：只看结论会落后，补上最近几段进展
        if t is turns[-1] and t.notes:
            out.append("- 最新进展（这一轮可能还没结束）：")
            for when, note in t.notes:
                out.append(f"  - {fmt(when)} {cut(clean(note), 240)}")
        prev = t
    return out


def list_projects(limit=10):
    """列出最近活跃的项目（按会话记录的修改时间），从记录里读出项目路径。"""
    skip = ("scratch-workspaces", "\\AppData\\Local\\Temp", "\\.claude\\")  # 临时文件夹和定时任务不算项目
    rows = []
    for d in PROJECTS_ROOT.iterdir() if PROJECTS_ROOT.is_dir() else []:
        files = list(d.glob("*.jsonl"))
        if not files:
            continue
        latest = max(files, key=lambda f: f.stat().st_mtime)
        cwd = None
        with latest.open(encoding="utf-8", errors="replace") as fh:
            for _, line in zip(range(40), fh):
                m = re.search(r'"cwd":"((?:[^"\\]|\\.)*)"', line)
                if m:
                    cwd = json.loads('"%s"' % m.group(1))
                    break
        if cwd and not any(s in cwd for s in skip):
            rows.append((latest.stat().st_mtime, cwd))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # 中文路径按 UTF-8 输出，避免终端乱码
    for mtime, cwd in sorted(rows, reverse=True)[:limit]:
        print(f"{datetime.fromtimestamp(mtime).strftime('%m-%d %H:%M')}  {cwd}")


def build(args):
    project = os.path.abspath(args.project)
    tdir = Path(args.transcripts_dir) if args.transcripts_dir else find_transcript_dir(project)
    if not tdir or not tdir.is_dir():
        sys.exit(f"没找到这个项目的会话记录：{project}（查找位置：{PROJECTS_ROOT}）")
    until = parse_time(args.until) if args.until else None
    now = until or datetime.now().astimezone()
    turns, compacts, sessions = load(tdir, until)
    if not turns:
        sys.exit(f"会话记录里没有可用的消息：{tdir}")

    absence = find_absence(turns, timedelta(hours=args.gap_hours))
    since = resolve_since(args.since, turns, absence, now)

    head = [f"# 会话摘要：{Path(project).name}", "", f"- 项目路径：{project}"]
    head.append(
        "- 会话记录："
        + "；".join(f"{s}（你的消息 {n} 条，{fmt(a)} → {fmt(b)}）" for s, n, a, b in sessions)
    )
    head.append(f"- 截至：{fmt(now)}（本地时间）" + ("，回放模式" if until else ""))
    if absence:
        left, back, last = absence
        head.append(
            f"- 离开检测：你上次发言 {fmt(left.ts)}，{fmt(back.ts)} 回来，离开约 {hours(back.ts - left.ts):.0f} 小时；"
            f"这期间 AI 自己工作到 {fmt(last)}"
        )
    else:
        head.append(f"- 离开检测：没有发现 ≥{args.gap_hours:g} 小时的空档")
    # 用户最后一次在这个项目里：发消息、斜杠命令、回答选择题都算
    seen = [t.ts for t in turns if t.kind in ("human", "command")]
    seen += [answered for t in turns for _, _, answered in t.choices]
    worked = [t.last_ts for t in turns if t.last_ts and (t.final or t.tools)]
    if seen:
        head.append(
            f"- 你最后一次在这个项目里：{fmt(max(seen))}；"
            f"AI 最后一次活动：{fmt(max(worked)) if worked else '无'}"
        )
    head.append(f"- 时间线覆盖：{fmt(since) if since else '全部历史'} → {fmt(now)}")
    if compacts:
        head.append(f"- 上下文压缩：共 {len(compacts)} 次，最近一次 {fmt(compacts[-1][0])}")

    body = []
    if compacts:
        body += [
            "",
            f"## 最近一次上下文压缩摘要（{fmt(compacts[-1][0])}，节选）",
            "这是压缩那一刻 AI 对整个会话的总结，可当作背景；之后发生的事看下面的时间线。",
            "",
            compact_excerpt(compacts[-1][1]),
        ]
    body += [
        "",
        "## 决策台账（全程，按时间）",
        "短回复已和 AI 当时的问题拼在一起；⭐方向 = 用户在表达方向或纠偏。",
        "",
    ]
    body += ledger_lines(turns, args.ledger_max)
    body += ["", f"## 时间线（{fmt(since) if since else '全部'} → {fmt(now)}）"]
    body += timeline_lines(turns, since, args.max_ai)
    return "\n".join(head + body) + "\n", tdir


def main():
    ap = argparse.ArgumentParser(description="把项目的 Claude Code 会话记录压缩成 recap 摘要")
    ap.add_argument("--project", default=os.getcwd(), help="项目目录（默认当前目录）")
    ap.add_argument("--since", default="auto", help="auto（默认：自用户上次离开）| all | 36h | 3d | ISO 时间")
    ap.add_argument("--until", help="ISO 时间；只看这之前的记录（回放测试用）")
    ap.add_argument("--gap-hours", type=float, default=4.0, help="多长的空档算离开（默认 4 小时）")
    ap.add_argument("--max-ai", type=int, default=500, help="每轮 AI 结论最多保留多少字")
    ap.add_argument("--ledger-max", type=int, default=80, help="决策台账最多保留多少条（保留最近的）")
    ap.add_argument("--transcripts-dir", help="直接指定会话记录目录（自动查找失败时用）")
    ap.add_argument("--out", help="输出文件；'-' 表示打印到屏幕；默认写进系统临时目录")
    ap.add_argument("--list-projects", action="store_true", help="列出最近活跃的项目（不知道要回顾哪个项目时用）")
    args = ap.parse_args()

    if args.list_projects:
        list_projects()
        return
    text, tdir = build(args)
    if args.out == "-":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        print(text)
        return
    out = Path(args.out) if args.out else Path(tempfile.gettempdir()) / f"recap_digest_{tdir.name[-40:]}.md"
    out.write_text(text, encoding="utf-8")
    print(f"digest written: {out} ({len(text)} chars)")


if __name__ == "__main__":
    main()
