#!/usr/bin/env python3
"""delegate_common.py - helpers shared by codex_delegate.py, grok_delegate.py and gemini_delegate.py.

- secret check (user decision 2026-11-25: credentials and customer personal data are never sent):
  find_secrets() reports source label, line number and pattern name only, never the matched value.
  Callers exit 6 (status secret_detected) when it returns hits.
- read_attachments()/inline_attachments(): attached text files are inlined into the prompt body.
Python 3.10, stdlib only.
"""
import os
import re

# Some literals are split so this file itself does not trip repo secret scanners.
SECRET_PATTERNS = [
    ("openai_or_anthropic_key", r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}"),
    ("xai_key", r"\bxai-[A-Za-z0-9]{20,}"),
    ("github_token", r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_" + r"pat_[A-Za-z0-9_]{30,}"),
    ("aws_access_key", r"\bAKIA[0-9A-Z]{16}\b"),
    ("google_api_key", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("slack_token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("telegram_bot_token", r"\b\d{8,10}:A" + r"A[A-Za-z0-9_-]{33}\b"),
    ("private_key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("jwt", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ("bearer_header", r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{20,}"),
    ("credential_assignment",
     r"(?i)\b(?:password|passwd|pwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret)\b"
     r"\s*[:=]\s*['\"]?[^\s'\",;]{6,}"),
    ("credential_assignment_ko", r"(?:비밀번호|패스워드|암호)\s*[:=：]\s*\S{4,}"),
]
_SECRET_RE = [(n, re.compile(p)) for n, p in SECRET_PATTERNS]


def find_secrets(parts):
    """parts: [(label, text)] -> [(label, line_no, pattern_name)]; never returns the matched value."""
    hits = []
    for label, text in parts:
        for i, line in enumerate(text.splitlines(), 1):
            for name, rx in _SECRET_RE:
                if rx.search(line):
                    hits.append((label, i, name))
    return hits


def secret_summary(hits):
    """Fields for the one-line JSON summary when find_secrets() found something."""
    return {"status": "secret_detected", "reason": "credential-like text found; remove or mask it",
            "hits": [{"source": s, "line": n, "pattern": k} for s, n, k in hits[:20]], "total": len(hits)}


def read_attachments(paths):
    """-> [(basename, text)]"""
    out = []
    for p in paths:
        with open(p, encoding="utf-8", errors="replace") as f:
            out.append((os.path.basename(p), f.read()))
    return out


def inline_attachments(files):
    """files: [(basename, text)] -> prompt suffix"""
    return "".join("\n\n===== BEGIN FILE %s =====\n%s\n===== END FILE %s =====" % (n, t, n) for n, t in files)
