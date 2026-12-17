#!/usr/bin/env python3
"""gemini_delegate.py - run one headless Gemini sub-task and collect the answer as md (agent-delegate).

Status: draft. Not verified against a logged-in CLI yet - agent-delegate SKILL.md keeps Gemini on hold
until the desktop precheck (install, interactive login, non-TTY output, read-only flags) passes.

CLI paths (2026-12-15 check): since 2026-06-18 personal and Google AI Pro/Ultra use moved from Gemini CLI
to Antigravity CLI (agy); Gemini CLI keeps Code Assist Standard/Enterprise, API key and Vertex paths.
- --cli agy (default): agy -p <prompt> --output-format json [--model M] + --cli-args (default "--mode plan").
  Needs one interactive 'agy' login first; unauthenticated non-TTY runs end with 'authentication required'.
  Known issue (antigravity-cli #76): stdout may be empty under non-TTY -> status empty_stdout here.
- --cli gemini: gemini -p <prompt> --output-format json [--model M] + --cli-args.
Design follows codex_delegate.py:
- empty temp work dir (no repo, AGENTS.md or GEMINI.md loading); attachments inlined into the prompt
- guard rule prepended (no web, no files, material only; --no-guard to drop it)
- secret check before sending (delegate_common.py) -> exit 6
stdout: one-line JSON summary. exit 0 ok / 1 error / 2 timeout / 3 usage limit / 6 secret detected
Python 3.10, stdlib only.
"""
import argparse
import datetime
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

from delegate_common import find_secrets, inline_attachments, read_attachments, secret_summary

GUARD = (
    "[delegate rules] Do not browse or search the web, do not read or write files and do not run commands. "
    "Use only the material in this prompt (attached files are inlined below). "
    "If something cannot be verified from that material, write 'not in material'.\n\n"
)
LIMIT_RE = re.compile(r"usage limit|rate limit|quota|resource.?exhausted|too many requests|\b429\b", re.I)
AUTH_RE = re.compile(r"authentication required|not authenticated|please (?:log ?in|sign in)", re.I)
# Windows CreateProcess command line limit is 32,767 chars; leave room for the other args.
MAX_ARG_PROMPT = 30000


def summary(**kw):
    print(json.dumps(kw, ensure_ascii=False))


def pick_text(obj):
    """Answer text from a JSON result; key names differ by CLI and version."""
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        for k in ("response", "result", "text", "output", "content", "message"):
            v = obj.get(k)
            t = pick_text(v) if v is not None else ""
            if t:
                return t
    if isinstance(obj, list):
        return "\n".join(t for t in (pick_text(x) for x in obj) if t)
    return ""


def pick_tokens(obj):
    """(input, output) token totals from any 'usage'/'stats'-like dict; 0 when absent."""
    tin = tout = 0
    stack = [obj]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            for k, v in cur.items():
                lk = k.lower()
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    if lk in ("input_tokens", "prompt_tokens", "prompttokencount", "prompt"):
                        tin += int(v)
                    elif lk in ("output_tokens", "candidates_tokens", "candidatestokencount", "candidates"):
                        tout += int(v)
                elif isinstance(v, (dict, list)):
                    stack.append(v)
        elif isinstance(cur, list):
            stack.extend(cur)
    return tin, tout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt-file", help="prompt file (default: stdin)")
    ap.add_argument("--attach", nargs="*", default=[], help="text files inlined into the prompt")
    ap.add_argument("--out", required=True, help="output md path")
    ap.add_argument("--task", default="", help="task label for the md header")
    ap.add_argument("--cli", choices=["agy", "gemini"], default="agy")
    ap.add_argument("--model", default="")
    ap.add_argument("--cli-args", default=None,
                    help='extra CLI args (read-only mode etc.); default "--mode plan" for agy, none for gemini')
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--no-guard", action="store_true", help="do not prepend the no-web/no-files rule")
    a = ap.parse_args()

    if a.prompt_file:
        with open(a.prompt_file, encoding="utf-8") as f:
            prompt = f.read()
    else:
        prompt = sys.stdin.read()
    if not prompt.strip():
        summary(agent="gemini", status="error", reason="empty prompt")
        return 1
    files = read_attachments(a.attach)
    hits = find_secrets([("prompt", prompt)] + files)
    if hits:
        summary(agent="gemini", **secret_summary(hits))
        return 6
    prompt += inline_attachments(files)
    if not a.no_guard:
        prompt = GUARD + prompt
    if len(prompt) > MAX_ARG_PROMPT:
        summary(agent="gemini", status="error", reason="prompt too long for one command-line argument (%d chars); "
                "split the task or shorten attachments" % len(prompt))
        return 1
    exe = shutil.which(a.cli)
    if not exe:
        summary(agent="gemini", status="error", reason="%s not on PATH" % a.cli)
        return 1

    extra = a.cli_args if a.cli_args is not None else ("--mode plan" if a.cli == "agy" else "")
    cmd = [exe, "-p", prompt, "--output-format", "json"]
    if a.model:
        cmd += ["--model", a.model]
    cmd += shlex.split(extra)
    work = tempfile.mkdtemp(prefix="gemini_delegate_")
    try:
        t0 = time.time()
        try:
            r = subprocess.run(cmd, cwd=work, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=a.timeout)
        except subprocess.TimeoutExpired:
            summary(agent="gemini", cli=a.cli, status="timeout", seconds=a.timeout)
            return 2
        sec = round(time.time() - t0, 1)
        out = (r.stdout or "").strip()
        if r.returncode != 0 or not out:
            tail = ((r.stderr or "") + "\n" + (r.stdout or ""))[-2000:]
            if LIMIT_RE.search(tail):
                status = "limit"
            elif AUTH_RE.search(tail):
                status = "auth_required"
            elif r.returncode == 0:
                status = "empty_stdout"  # non-TTY empty output issue; see docstring
            else:
                status = "error"
            summary(agent="gemini", cli=a.cli, status=status, exit=r.returncode, seconds=sec,
                    reason=tail.strip().splitlines()[-1][:300] if tail.strip() else "")
            return 3 if status == "limit" else 1
        try:
            obj = json.loads(out)
        except ValueError:
            obj = None
        text = (pick_text(obj) if obj is not None else out).strip()
        tin, tout = pick_tokens(obj) if obj is not None else (0, 0)
        if not text:
            summary(agent="gemini", cli=a.cli, status="error", seconds=sec, reason="no answer text in output")
            return 1
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        head = "<!-- agent: gemini (%s%s) | task: %s | %s | %ss | tokens in %d / out %d -->\n\n" % (
            a.cli, ", " + a.model if a.model else "", a.task,
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), sec, tin, tout)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(head + text + "\n")
        summary(agent="gemini", cli=a.cli, status="ok", out=a.out, model=a.model, seconds=sec,
                input_tokens=tin, output_tokens=tout)
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
