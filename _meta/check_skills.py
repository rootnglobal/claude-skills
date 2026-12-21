#!/usr/bin/env python3
"""
RootN 스킬 SSOT 검증기.
사용법:
  python3 check_skills.py --root <SSOT repo의 skills/ 경로>          # 정합성 검사
  python3 check_skills.py --root <경로> --manifest uploaded_manifest_260710.json  # 배포 diff
검사 항목:
  1) frontmatter version: YYMMDD 존재
  2) 깨진 상대 참조 (references/, scripts/, assets/ 파일 존재 여부)
  3) 알려진 drift 마커 (구버전 문구)
  4) 스킬 간 파라미터 일치 (CC 주소, 핵심질문 개수, 수집 기간)
  4-1) 강조어 과다 경고(△, 실패 아님)
  4-2) SKILL.md 크기 경고(△, 실패 아님)
  4-3) _shared/*.md 참조 파일 존재 여부
  4-4) 직전 릴리스 baseline(_meta/skill_sizes.json) 대비 SKILL.md 10% 이상 증가 경고(△) + 스킬별 크기 증감 출력
       릴리스(push) 후 `--write-baseline`으로 현재 크기를 baseline에 기록한다.
  5) manifest 비교 → 재업로드 필요한 스킬 목록
종료코드: 문제 있으면 1.
"""
import argparse, hashlib, json, os, re, sys

DRIFT_MARKERS = {
    # 구버전임을 뜻하는 문구: (스킬, 패턴, 설명)
    ("ir-collertor", r"최근 1년", "수집 기간은 2년으로 통일됨 (26-07-08 결정)"),
    ("ir-collertor", r"명시적 허가 필요", "다운로드는 기본 자동 진행으로 변경됨"),
    ("fnguide-report-downloader", r"최근 1년", "수집 기간은 2년으로 통일됨"),
    ("ir-research-pipeline", r"핵심질문 10개", "ir-question-prep 기준(Top 4~5)으로 통일"),
    ("ir-research-pipeline", r"최근 1년", "수집 기간은 2년으로 통일됨"),
}
# 스킬 문서에 이 문구가 '있어야' 최신 (없으면 경고)
REQUIRED_MARKERS = {
    ("*", r"common-rules\.md", "공통 규칙 참조가 없음 — SSOT 전환 후 각 스킬은 _shared/common-rules.md를 참조해야 함"),
}
CC_ALLOWED = set()  # 자사 개인주소 하드코딩 금지 → _config/sender.txt 참조
SELF_DOMAINS = ("rootnwm.com", "rootnglobal.com")
# 강조어 과다(경고만): 신모델은 강압 문구에 과잉 반응. 기준 8회 = 2026-12-04 분포(28개 중앙값 2, 상위 5개 8~14)
EMPHASIS_RE = re.compile(r"CRITICAL|MUST|ALWAYS|반드시|절대")
EMPHASIS_WARN_AT = 8
# SKILL.md 크기(경고만): 규칙은 추가보다 삭제가 드물어 계속 커진다(Anthropic 2026-12-09). 기준 = 2026-12-15 29개 중 상위 7개가 넘는 선
SIZE_WARN_LINES, SIZE_WARN_BYTES = 300, 30_000
# 릴리스 대비 증가(경고만): 규칙이 추가만 되고 줄지 않는 흐름 감지(skillfix 2026-12-18 [6])
BASELINE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skill_sizes.json")
GROWTH_WARN_RATIO = 1.10
SHARED_REF_RE = re.compile(r"_shared/([\w\-]+\.md)")

def frontmatter(txt):
    m = re.match(r"^---\n(.*?)\n---", txt, re.S)
    return m.group(1) if m else ""

def skill_sizes(root, skills):
    return {s: os.path.getsize(os.path.join(root, s, "SKILL.md")) for s in skills
            if os.path.exists(os.path.join(root, s, "SKILL.md"))}

def check(root, manifest_path=None, write_baseline=False):
    problems, warnings = [], []
    skills = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and not d.startswith("_"))
    shared_dir = os.path.join(root, os.pardir, "_shared")
    for s in skills:
        sk = os.path.join(root, s, "SKILL.md")
        if not os.path.exists(sk):
            problems.append(f"[{s}] SKILL.md 없음"); continue
        txt = open(sk, encoding="utf-8", errors="replace").read()
        fm = frontmatter(txt)
        # 1) version
        if not re.search(r"^version:\s*\d{6}", fm, re.M):
            problems.append(f"[{s}] frontmatter에 version: YYMMDD 없음")
        # 2) 상대 참조
        for ref in re.findall(r"(?:references|scripts|assets)/[\w\-.가-힣]+\.\w+", txt):
            if not os.path.exists(os.path.join(root, s, ref)):
                # 다른 스킬/퍼블릭 스킬 경로 언급일 수 있음 → 절대경로 힌트 없으면 문제로
                if "/mnt/skills" not in txt[max(0, txt.find(ref)-80):txt.find(ref)]:
                    problems.append(f"[{s}] 깨진 참조: {ref} (폴더에 파일 없음, 외부 경로면 절대경로로 명시할 것)")
        # 3) drift 마커
        for skill, pat, why in DRIFT_MARKERS:
            if skill == s and re.search(pat, txt):
                problems.append(f"[{s}] 구버전 문구 '{pat}' — {why}")
        for skill, pat, why in REQUIRED_MARKERS:
            if (skill == "*" or skill == s) and not re.search(pat, txt):
                warnings.append(f"[{s}] {why}")
        # 4) 자사 개인주소 하드코딩 금지 (→ _config/sender.txt 참조)
        for cc in re.findall(r"[\w.\-]+@[\w.\-]+", txt):
            dom = cc.split("@")[1] if "@" in cc else ""
            if any(d in dom for d in SELF_DOMAINS):
                warnings.append(f"[{s}] 자사 개인주소 하드코딩: {cc} — _config/sender.txt 참조로 이동")
        # 4-1) 강조어 과다 — 안전·승인 규칙 문맥은 사람이 판단, 자동 수정 안 함
        n_emph = len(EMPHASIS_RE.findall(txt))
        if n_emph >= EMPHASIS_WARN_AT:
            warnings.append(f"[{s}] 강조어(CRITICAL·MUST·ALWAYS·반드시·절대) {n_emph}회 — 안전·승인 규칙 외에는 조건·이유를 평이하게(CLAUDE.md 문구 변경 원칙)")
        # 4-2) 크기 — 줄이거나 조건부 블록을 references/로 옮길 후보
        n_lines, n_bytes = txt.count("\n") + 1, len(txt.encode("utf-8"))
        if n_lines > SIZE_WARN_LINES or n_bytes > SIZE_WARN_BYTES:
            warnings.append(f"[{s}] SKILL.md {n_lines}줄·{n_bytes // 1000}KB — 기준({SIZE_WARN_LINES}줄·{SIZE_WARN_BYTES // 1000}KB) 초과: 수정할 때 지울 규칙·중복부터 검토(common-rules §12)")
        # 4-3) _shared 참조 파일 존재
        for name in sorted(set(SHARED_REF_RE.findall(txt))):
            if not any(os.path.exists(os.path.join(d, name)) for d in (shared_dir, os.path.join(root, "_shared"))):
                problems.append(f"[{s}] 깨진 공통 파일 참조: _shared/{name}")
    # 4-4) 직전 릴리스 baseline 대비 크기 증감
    sizes = skill_sizes(root, skills)
    if os.path.exists(BASELINE_PATH):
        base = json.load(open(BASELINE_PATH, encoding="utf-8")).get("skills", {})
        changes = []
        for s, cur in sizes.items():
            b = base.get(s)
            if b is None:
                changes.append(f"  {s}: NEW {cur:,}B"); continue
            if cur != b:
                changes.append(f"  {s}: {b:,}B → {cur:,}B ({(cur - b) / b:+.1%})")
            if b and cur >= b * GROWTH_WARN_RATIO:
                warnings.append(f"[{s}] SKILL.md 직전 릴리스 대비 {(cur - b) / b:+.0%} ({b:,}B → {cur:,}B) — 추가한 만큼 삭제·통합 후보 검토(common-rules §12)")
        print("\n== SKILL.md 크기 증감 (baseline 대비) ==")
        for c in changes: print(c)
        if not changes: print("  (변화 없음)")
    if write_baseline:
        import datetime
        json.dump({"written": datetime.date.today().isoformat(), "skills": sizes},
                  open(BASELINE_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"baseline 기록: {BASELINE_PATH} ({len(sizes)}개)")
    # 5) manifest 비교
    if manifest_path:
        man = json.load(open(manifest_path))
        redeploy = []
        for s in skills:
            if s not in man["skills"]:
                continue  # NEW로만 표기
            cur = {}
            sdir = os.path.join(root, s)
            for dp, _, fs in os.walk(sdir):
                for f in sorted(fs):
                    rel = os.path.relpath(os.path.join(dp, f), sdir)
                    cur[rel] = hashlib.sha256(open(os.path.join(dp, f), "rb").read()).hexdigest()[:16]
            up = {k: v["sha256_16"] for k, v in man["skills"].get(s, {}).get("files", {}).items()}
            if cur != up:
                redeploy.append(s)
        new = [s for s in skills if s not in man["skills"]]
        removed = [s for s in man["skills"] if s not in skills]
        print("\n== 배포 diff (claude.ai 재업로드 필요) ==")
        for s in redeploy: print(f"  UPDATE : {s}")
        for s in new:      print(f"  NEW    : {s}")
        for s in removed:  print(f"  REMOVED(업로드본에만 존재): {s}")
        if not (redeploy or new or removed): print("  (동기화 상태)")
    print("\n== 문제 ==" if problems else "\n== 문제 없음 ==")
    for p in problems: print("  ✗", p)
    if warnings:
        print("== 경고 ==")
        for w in warnings: print("  △", w)
    return 1 if problems else 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--manifest")
    ap.add_argument("--write-baseline", action="store_true", help="현재 SKILL.md 크기를 _meta/skill_sizes.json에 기록(릴리스 직후)")
    a = ap.parse_args()
    sys.exit(check(a.root, a.manifest, a.write_baseline))
