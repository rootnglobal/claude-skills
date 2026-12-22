#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""종목 폴더 자료 색인(source_index) 만들기·대조. LLM·네트워크 없음. 규칙은 _shared/source-index.md.

입력 목록(둘 중 하나)
  --dir DIR     로컬(동기화) 종목 폴더를 재귀로 훑는다
  --list TSV    Drive 재귀 조회 결과를 적은 탭 구분 파일: 폴더경로<TAB>파일명<TAB>링크<TAB>수정일(YYYY-MM-DD)
명령
  build --name ExampleCo --code 0000 --out OUTDIR [--evidence evidence_summary.md] [--date YYYYMMDD]
        → OUTDIR/source_index_<name>_<code>_<date>.md (유형·우선순위는 파일명 기준 초안, '미정'은 세션이 채운다)
  check --index source_index.md [--evidence evidence_summary.md]
        → 표에 없는 신규 파일, 폴더에서 사라진 파일, 카드 없는 최상·높음 자료
  --selftest    가상 폴더(ExampleCo 0000, 파일 10개)로 build·check 확인
출력: stdout 요약 JSON 1줄.
"""
import argparse
import datetime as dt
import json
import re
import sys
import tempfile
from pathlib import Path

HEAD = "| 경로 | 자료 기간 | 유형 | 우선순위 | 파일명(원문 링크) | 버전·중복 관계 | 파일명에 종목 포함 | 근거 카드 | 수정일 |"
OWN = re.compile(r"^(source_index|evidence_summary)_", re.I)
TYPES = [   # (유형, 패턴) — 위에서부터 첫 매치
    ("직접 IR 콜", r"ir_?call|irコール|미팅노트|meeting_(note|transcript)|콜_?전사|콜_?녹취"),
    ("질문지", r"ir_questions|질문지|사전리서치|callsheet|콜시트|resolvedqa"),
    ("번역본", r"번역|_translated|_kr_trans"),
    ("지배구조", r"governance|ガバナンス|지배구조"),
    ("수집 요약", r"collection_summary|수집_?요약|수집불가|ir_index|ir_links"),
    ("정형 데이터", r"consensus|컨센|kabutan|shikiho|四季報|financial_?data|데이터북|databook|_bbg_|model.*\.xls|\.xlsx?$|\.csv$|\.zip$"),
    ("실적 Q&A·전사", r"_qa[_.]|_qa$|質疑応答|q&a|script|transcript|書き起こし|스크립트"),
    ("중기계획", r"midterm|mid_term|chukei|中期経営|중기계획"),
    ("설명자료", r"presentation|supplement|briefing|説明会|説明資料|補足|설명자료"),
    ("결산단신", r"tanshin|決算短信|earnings_release"),
    ("유보·통합보고서", r"yuho|有価証券報告書|hanki|半期|integrated|annual_report|統合報告|10-?[kq]|사업보고서"),
    ("월차", r"monthly|月次|월차"),
    ("셀사이드", r"ubs|jefferies|goldman|morgan|nomura|daiwa|mizuho|smbc|citi|macquarie|bernstein|clsa|リポート|리포트|shared_?research|fisco|sellside"),
    ("내부 분석물", r"investment_note|primer|memo|analysis|분석|노트|redteam|red_team|digest"),
    ("경쟁사·고객 자료", r"peer|competitor|customer|경쟁사|고객사|피어"),
    ("적시공시", r"disclosure|공시|revision|buyback|dividend|large_holding|tdnet|edinet"),
]
FIXED = {"직접 IR 콜": "최상", "질문지": "낮음", "번역본": "낮음", "지배구조": "낮음", "수집 요약": "낮음", "정형 데이터": "요약 생략",
         "유보·통합보고서": "높음", "월차": "높음", "내부 분석물": "높음", "경쟁사·고객 자료": "높음", "셀사이드": "중간", "적시공시": "중간"}
RECENT = {"실적 Q&A·전사": (3, "최상"), "설명자료": (1, "최상"), "중기계획": (1, "최상"), "결산단신": (1, "높음")}   # 최신 n개 기간만, 나머지는 중간


def period_of(name):
    m = re.search(r"(20\d\d)[-_.]?(0[1-9]|1[0-2])(?!\d{3,})", name)
    ym = "%s-%s" % m.groups() if m else ""
    f = re.search(r"FY ?(?:20)?\d\d(?:[_ -]?(?:[1-4]Q|Q[1-4]|[12]H))?", name, re.I)
    return " ".join(x for x in (ym, f.group(0) if f else "") if x), ym


def type_of(path, name):
    for t, pat in TYPES:
        if re.search(pat, name, re.I):
            return t
    return "적시공시" if "공시" in path else "미정"


def stem_of(name):
    """버전 표시를 뗀 이름과 버전 순위."""
    s = re.sub(r"\.[A-Za-z0-9]{2,5}$", "", name)
    dup = bool(re.search(r"( ?\(\d+\)| ?사본| - copy)$", s, re.I))
    s = re.sub(r"( ?\(\d+\)| ?사본| - copy)$", "", s, flags=re.I)
    v = re.search(r"_v(\d+)$", s, re.I)
    return re.sub(r"_v\d+$", "", s, flags=re.I).lower(), (int(v.group(1)) if v else 1), dup


def load(a):
    rows = []
    if a.dir:
        root = Path(a.dir)
        for p in sorted(root.rglob("*")):
            if p.is_file() and not p.name.startswith((".", "~$")) and p.name.lower() != "desktop.ini":
                rel = p.parent.relative_to(root).as_posix()
                rows.append({"path": "(루트)" if rel == "." else rel, "name": p.name, "link": "",
                             "mod": dt.date.fromtimestamp(p.stat().st_mtime).isoformat()})
    else:
        for ln in Path(a.list).read_text(encoding="utf-8-sig").splitlines():
            c = [x.strip() for x in ln.split("\t")]
            if len(c) >= 2 and c[1]:
                c += [""] * (4 - len(c))
                rows.append({"path": c[0] or "(루트)", "name": c[1], "link": c[2], "mod": c[3][:10]})
    return [r for r in rows if not OWN.match(r["name"])]


def cards(evidence):
    """evidence_summary 의 '### E1. …' 카드 → [(E1, 카드 본문)]"""
    if not evidence:
        return []
    t = Path(evidence).read_text(encoding="utf-8-sig").replace("\\_", "_")
    return [(m.group(1), m.group(0)) for m in re.finditer(r"^### (E\d+)\b.*?(?=^### E\d+\b|^## |\Z)", t, re.S | re.M)]


def card_ids(cs, r):
    return ", ".join(i for i, body in cs if r["name"] in body or (r["link"] and r["link"] in body))


def enrich(rows, name, code, cs):
    for r in rows:
        r["type"], (r["period"], r["ym"]) = type_of(r["path"], r["name"]), period_of(r["name"])
        r["stem"], r["ver"], r["dup"] = stem_of(r["name"])
        r["card"] = card_ids(cs, r)
        r["has"] = "예" if (code.lower() in r["name"].lower() or name.lower() in r["name"].lower()) else "아니오"
    latest = {t: sorted({r["ym"] for r in rows if r["type"] == t and r["ym"]}, reverse=True)[:n] for t, (n, _) in RECENT.items()}
    for r in rows:
        same = [x for x in rows if x is not r and x["stem"] == r["stem"] and Path(x["name"]).suffix == Path(r["name"]).suffix]
        newer = max((x for x in same if (x["ver"], not x["dup"]) > (r["ver"], not r["dup"])), key=lambda x: (x["ver"], not x["dup"]), default=None)
        r["rel"] = ("중복" if newer and newer["ver"] == r["ver"] else "구버전") + " → " + newer["name"] if newer else ""
        if newer:
            r["prio"] = "낮음"
        elif r["type"] in RECENT:
            r["prio"] = RECENT[r["type"]][1] if r["ym"] in latest[r["type"]] else ("중간" if r["ym"] else "미정")
        else:
            r["prio"] = FIXED.get(r["type"], "미정")
    return rows


def cell(x):
    return str(x).replace("|", "\\|")


def build(a):
    date = a.date or dt.date.today().strftime("%Y%m%d")
    rows = enrich(load(a), a.name, a.code, cards(a.evidence))
    L = ["# source_index — %s (%s) — %s" % (a.name, a.code, date), "",
         "- 대상: 종목 폴더 하위 전체 %d건. 우선순위 규칙·갱신 방법은 _shared/source-index.md." % len(rows),
         "- 근거 카드: evidence_summary_%s_%s_<YYYYMMDD>.md. 유형·우선순위는 파일명 기준 초안이며 '미정'은 세션이 정한다." % (a.name, a.code), "",
         HEAD, "|" + "---|" * 9]
    for r in rows:
        L.append("| " + " | ".join([cell(r["path"]), r["period"], r["type"], r["prio"], ("[%s](%s)" % (cell(r["name"]), r["link"])) if r["link"] else cell(r["name"]),
                                    cell(r["rel"]), r["has"], r["card"], r["mod"]]) + " |")
    L += ["", "## 폴더 밖 자료", "| 자료 | 위치 | 인용한 내부 문서 | 근거 카드 |", "|---|---|---|---|", "", "## 미확인 자료", "| 자료 | 사유 |", "|---|---|"]
    out = Path(a.out) / ("source_index_%s_%s_%s.md" % (a.name, a.code, date))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    n = {}
    for r in rows:
        n[r["prio"]] = n.get(r["prio"], 0) + 1
    return {"ok": True, "out": str(out), "files": len(rows), "by_priority": n, "undecided": [r["name"] for r in rows if "미정" in (r["prio"], r["type"])],
            "no_card": [r["name"] for r in rows if r["prio"] in ("최상", "높음") and not r["card"]], "old_or_dup": sum(bool(r["rel"]) for r in rows)}


COLS = {"path": ("경로", "폴더"), "name": ("파일명", "파일"), "prio": ("우선순위", "우선도"), "card": ("근거 카드", "카드"), "mod": ("수정일",)}


def read_index(path):
    """첫 표만 읽는다. 열 순서가 다른 기존 색인도 머리글 이름으로 찾는다."""
    rows, pos = [], None
    for ln in Path(path).read_text(encoding="utf-8-sig").replace("\\_", "_").splitlines():
        if ln.startswith("## ") and rows:
            break
        c = [x.strip() for x in re.split(r"(?<!\\)\|", ln)[1:-1]]
        if pos is None:
            hit = {k: next((i for i, h in enumerate(c) for al in als if h.startswith(al) and "포함" not in h), None) for k, als in COLS.items()}
            pos = hit if c and None not in (hit["path"], hit["name"], hit["prio"]) else None
            continue
        if len(c) <= max(i for i in pos.values() if i is not None) or set(c[0]) <= set("-:"):
            continue
        v = {k: (c[i] if i is not None else "") for k, i in pos.items()}
        m = re.match(r"\[(.*)\]\((.*)\)$", v["name"])
        v["link"] = m.group(2) if m else ""
        v["name"] = (m.group(1) if m else v["name"]).replace("\\|", "|")
        rows.append(v)
    return rows


def check(a):
    idx, now, cs = read_index(a.index), load(a), cards(a.evidence)
    if not idx:
        return {"ok": False, "why": "색인 표(경로·파일명·우선순위 열)를 읽지 못함 — build 로 새로 만든다", "files": len(now)}
    key = lambda r: (r["path"], r["name"])
    old = {key(r): r for r in idx}
    cur = {key(r) for r in now}
    return {"ok": True, "files": len(now), "indexed": len(idx), "new": ["%s/%s" % key(r) for r in now if key(r) not in old],
            "changed": [r["name"] for r in now if key(r) in old and r["mod"] and old[key(r)]["mod"] and r["mod"] > old[key(r)]["mod"]],
            "gone": ["%s/%s" % k for k in old if k not in cur],
            "no_card": [r["name"] for r in idx if r["prio"] in ("최상", "높음") and key(r) in cur and not (r["card"] or card_ids(cs, r))]}


def selftest():
    with tempfile.TemporaryDirectory() as d:
        root, out = Path(d) / "ExampleCo (0000)", Path(d) / "out"
        for f in ["IR/ir_qa_2026-11_FY2026_2Q.pdf", "IR/ir_qa_2025-05_FY2024.pdf", "IR/ir_qa_2025-11_FY2025_2Q.pdf", "IR/ir_qa_2026-05_FY2025.pdf",
                  "IR/ExampleCo_0000_tanshin_2026-11_FY2026_2Q.pdf", "IR/ir_yuho_2026-06_FY2025.pdf", "IR/공시/2026-11-11_buyback_decision.pdf",
                  "리서치/ExampleCo_memo.docx", "리서치/ExampleCo_memo_v2.docx", "리서치/consensus_minkabu.txt"]:
            p = root / f
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("x", encoding="utf-8")
        ev = Path(d) / "evidence_summary_ExampleCo_0000_20270101.md"
        ev.write_text("## 열린 쟁점\n1. x\n\n### E1. 2Q Q&A\n- 링크: ir_qa_2026-11_FY2026_2Q.pdf\n\n## 미확인 자료\n- ir_yuho_2026-06_FY2025.pdf\n", encoding="utf-8")
        ns = argparse.Namespace(dir=str(root), list=None, name="ExampleCo", code="0000", out=str(out), evidence=str(ev), date="20270101", index=None)
        b = build(ns)
        rows = {r["name"]: r for r in read_index(b["out"])}
        assert b["files"] == len(rows) == 10, b
        assert rows["ir_qa_2026-11_FY2026_2Q.pdf"]["prio"] == "최상" and rows["ir_qa_2026-11_FY2026_2Q.pdf"]["card"] == "E1"
        assert rows["ir_qa_2025-05_FY2024.pdf"]["prio"] == "중간"          # 최신 3개 기간 밖
        assert rows["ExampleCo_memo.docx"]["prio"] == "낮음" and rows["ExampleCo_memo_v2.docx"]["prio"] == "높음"
        assert rows["consensus_minkabu.txt"]["prio"] == "요약 생략"
        assert "ir_yuho_2026-06_FY2025.pdf" in b["no_card"], b            # '미확인 자료' 절은 카드가 아니다
        ns.index = b["out"]
        c = check(ns)
        assert not c["new"] and not c["gone"], c
        (root / "IR" / "ExampleCo_0000_qa_2027-02_FY2026_3Q.pdf").write_text("x", encoding="utf-8")
        (root / "리서치" / "consensus_minkabu.txt").unlink()
        c = check(ns)
        assert c["new"] == ["IR/ExampleCo_0000_qa_2027-02_FY2026_3Q.pdf"] and c["gone"] == ["리서치/consensus_minkabu.txt"], c
        alt = Path(d) / "source_index_old.md"                               # 열 순서가 다른 기존 색인
        alt.write_text("| 폴더 | 파일 | 종류 | 신뢰도 | 우선도 | 검토 | 카드 | 수정일 | 크기(KB) |\n|---|---|---|---|---|---|---|---|---|\n"
                       "| IR | [ir_yuho_2026-06_FY2025.pdf](https://example.com/y) | 有報 | 별 | 높음 | 미확인 | | 2026-12-14 | 1 |\n", encoding="utf-8")
        ns.index = str(alt)
        c = check(ns)
        assert c["indexed"] == 1 and c["no_card"] == ["ir_yuho_2026-06_FY2025.pdf"] and len(c["new"]) == 9, c
        tsv = Path(d) / "list.tsv"
        tsv.write_text("IR\tir_qa_2026-11_FY2026_2Q.pdf\thttps://example.com/a\t2026-11-20\n", encoding="utf-8")
        ns.dir, ns.list = None, str(tsv)
        assert build(ns)["files"] == 1
    return {"ok": True, "selftest": "pass"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["build", "check"])
    ap.add_argument("--dir")
    ap.add_argument("--list")
    ap.add_argument("--name", default="")
    ap.add_argument("--code", default="")
    ap.add_argument("--out", default=".")
    ap.add_argument("--evidence")
    ap.add_argument("--index")
    ap.add_argument("--date")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        r = selftest()
    elif not a.cmd or not (a.dir or a.list) or (a.cmd == "build" and not (a.name and a.code)) or (a.cmd == "check" and not a.index):
        ap.error("build: --name·--code, check: --index, 공통: --dir 또는 --list 가 필요하다")
    else:
        r = build(a) if a.cmd == "build" else check(a)
    print(json.dumps(r, ensure_ascii=False))
    return 0 if r.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
