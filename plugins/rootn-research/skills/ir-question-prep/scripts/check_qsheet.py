#!/usr/bin/env python3
"""IR 질문지(.docx) 기계 점검 — ir-question-prep SKILL.md §7.

사용:
  python check_qsheet.py A1.docx A2.docx [--en A2-EN.docx] [--b B.docx] [--lang ja|zh|en]
  python check_qsheet.py --selftest

점검 항목 (gen_q_docx.js 출력 형식 기준: 문단 머리 '★?Q1  ', 하위 'Q1-2', 'Q1-2-3', Top 박스 '★ … (Q1)'):
  numbers      A1/A2(/A2-EN) 문항 번호 목록 1:1 (3단계 하위 Qn-m-k 포함)
  stars        ★ 문항 목록 1:1
  top_bold     Top 박스 항목 수 = 본문 bold 문항 수 (best effort, Top 박스가 없으면 skip)
  vague_period 뭉뚱그린 기간 표현('2~3년','中長期的','중장기적' 등)
  subs_over5   한 본문항 아래 하위 질문 5개 초과
  options      본문 문항 텍스트에 옵션 나열(①②③④) 잔존
  ko_foreign   KO 파일 본문에 대상국 문자(가나·한자) — 번호 읽기(「2の2」 등)는 제외
  integrity    docx zip 무결성 + 문단 수 > 0
stdout 마지막 줄 = 요약 JSON 1줄 (공통 규칙 §14). 종료 코드: 문제 없으면 0, 있으면 1.
표준 라이브러리 + python-docx(설치돼 있으면). 없으면 document.xml을 직접 읽는다.
"""
import json
import os
import re
import sys
import tempfile
import zipfile
from xml.etree import ElementTree as ET

try:
    import docx  # python-docx
except Exception:  # pragma: no cover
    docx = None

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
QID = re.compile(r'^\s*(★)?\s*(Q\d+(?:-\d+){0,2})(?![\d-])')
TOP = re.compile(r'^\s*★\s+.*[（(]\s*(Q\d+(?:-\d+){0,2})\s*[）)]\s*$')
VAGUE = re.compile(r'2\s*[~〜～\-]\s*3\s*년|2\s*[~〜～\-]\s*3\s*年|中長期的|중장기적|2-3 years|two to three years', re.I)
OPTIONS = re.compile(r'[①②③④]')
READING = re.compile(r'「[0-9０-９のー\-]+」\s*[가-힣 ]*')
FOREIGN = {'ja': re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]'), 'zh': re.compile(r'[\u4e00-\u9fff]'), 'en': None}
SKIP_COLORS = {'7F7F7F'}  # gen_q_docx.js 번호 읽기 run 색


# ---------- 읽기 ----------
def read_paragraphs(path):
    """[(text, bold_body, text_without_reading_runs)] 목록."""
    out = []
    if docx is not None:
        d = docx.Document(path)
        for p in d.paragraphs:
            runs = p.runs
            text = ''.join(r.text for r in runs)
            keep = ''.join(r.text for r in runs
                           if not (r.font.color is not None and r.font.color.rgb is not None
                                   and str(r.font.color.rgb).upper() in SKIP_COLORS))
            body_bold = bool(runs) and bool(runs[-1].bold) and bool(runs[-1].text.strip())
            out.append((text, body_bold, keep))
        return out
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    for p in root.iter(W + 'p'):
        parts, keep, last_bold = [], [], False
        for r in p.iter(W + 'r'):
            t = ''.join(x.text or '' for x in r.iter(W + 't'))
            rpr = r.find(W + 'rPr')
            bold = rpr is not None and rpr.find(W + 'b') is not None
            col = rpr.find(W + 'color') if rpr is not None else None
            grey = col is not None and (col.get(W + 'val') or '').upper() in SKIP_COLORS
            parts.append(t)
            if not grey:
                keep.append(t)
            if t.strip():
                last_bold = bold
        out.append((''.join(parts), last_bold, ''.join(keep)))
    return out


# ---------- 텍스트 수준 점검 (selftest 대상) ----------
def parse(paras):
    """paras: [(text, bold_body, keep_text)] → dict(ids, stars, bold_ids, top, texts)."""
    ids, stars, bold_ids, top, texts = [], [], [], [], {}
    for text, bold, keep in paras:
        m = TOP.match(text)
        if m and not QID.match(text):
            top.append(m.group(1))
            continue
        m = QID.match(text)
        if m:
            qid = m.group(2)
            ids.append(qid)
            if m.group(1):
                stars.append(qid)
            if bold:
                bold_ids.append(qid)
            texts[qid] = keep[m.end():] if keep.startswith(text[:m.end()]) else keep
    return {'ids': ids, 'stars': stars, 'bold_ids': bold_ids, 'top': top, 'texts': texts}


def subs_over(ids, limit=5):
    cnt = {}
    for q in ids:
        parts = q.split('-')
        if len(parts) == 2:
            cnt[parts[0]] = cnt.get(parts[0], 0) + 1
    return sorted(k for k, v in cnt.items() if v > limit)


def vague_hits(texts):
    return sorted(q for q, t in texts.items() if VAGUE.search(t))


def option_hits(texts):
    return sorted(q for q, t in texts.items() if '-' not in q and OPTIONS.search(t))


def foreign_hits(texts, lang):
    rx = FOREIGN.get(lang)
    if rx is None:
        return []
    return sorted(q for q, t in texts.items() if rx.search(READING.sub('', t)))


def integrity(path):
    try:
        with zipfile.ZipFile(path) as z:
            bad = z.testzip()
            if bad:
                return False, 'zip_bad:' + bad
            z.read('word/document.xml')
        n = sum(1 for p in read_paragraphs(path) if p[0].strip())
        return n > 0, 'paragraphs=%d' % n
    except Exception as e:
        return False, type(e).__name__ + ':' + str(e)[:80]


def check(files, lang='ja'):
    """files: {'A1': path, 'A2': path, 'A2-EN': path?, 'B': path?}"""
    issues, detail = [], {}
    parsed = {}
    for k, p in files.items():
        ok, msg = integrity(p)
        detail['integrity_' + k] = msg
        if not ok:
            issues.append('integrity:' + k)
            continue
        if k != 'B':
            parsed[k] = parse(read_paragraphs(p))
    base = parsed.get('A1')
    if base:
        for k, v in parsed.items():
            if k == 'A1':
                continue
            if v['ids'] != base['ids']:
                issues.append('numbers:A1!=' + k)
                detail['numbers_diff_' + k] = sorted(set(v['ids']) ^ set(base['ids']))[:20]
            if v['stars'] != base['stars']:
                issues.append('stars:A1!=' + k)
        for k, v in parsed.items():
            if v['top']:
                tb = [q for q in v['ids'] if q in v['bold_ids'] and '-' not in q]
                if len(v['top']) != len(tb):
                    issues.append('top_bold:%s(%d!=%d)' % (k, len(v['top']), len(tb)))
            for name, hits in (('vague_period', vague_hits(v['texts'])), ('options', option_hits(v['texts']))):
                if hits:
                    issues.append('%s:%s:%s' % (name, k, ','.join(hits[:10])))
        over = subs_over(base['ids'])
        if over:
            issues.append('subs_over5:' + ','.join(over))
        if 'A2' in parsed and lang != 'en':
            fh = foreign_hits(parsed['A2']['texts'], lang)
            if fh:
                issues.append('ko_foreign:' + ','.join(fh[:10]))
        detail['questions'] = len(base['ids'])
        detail['main'] = sum(1 for q in base['ids'] if '-' not in q)
        detail['stars'] = base['stars']
    return issues, detail


# ---------- selftest ----------
def _text_tests():
    A1 = [('核心質問', True, ''), ('★ 価格戦略について（Q1）', True, ''),
          ('★Q1  来期の価格改定の規模は？', True, '★Q1  来期の価格改定の規模は？'),
          ('Q1-1  中長期的な方向は？', False, 'Q1-1  中長期的な方向は？'),
          ('Q2  ①A ②B ③C のどれですか', False, 'Q2  ①A ②B ③C のどれですか'),
          ('Q2-1-1  詳細', False, 'Q2-1-1  詳細')]
    A2 = [('★Q1  「1」이치  내년 가격 인상 규모는?', True, '★Q1    내년 가격 인상 규모는?'),
          ('Q1-1  「1の1」이치노이치 방향은? 価格', False, 'Q1-1  「1の1」이치노이치 방향은? 価格'),
          ('Q2  선택', False, 'Q2  선택'), ('Q2-1-1  세부', False, 'Q2-1-1  세부')]
    a, b = parse(A1), parse(A2)
    assert a['ids'] == ['Q1', 'Q1-1', 'Q2', 'Q2-1-1'], a['ids']
    assert a['top'] == ['Q1'] and a['stars'] == ['Q1'] and a['bold_ids'] == ['Q1']
    assert b['ids'] == a['ids']
    assert vague_hits(a['texts']) == ['Q1-1']
    assert option_hits(a['texts']) == ['Q2']
    assert foreign_hits(b['texts'], 'ja') == ['Q1-1'], foreign_hits(b['texts'], 'ja')
    assert foreign_hits({'Q3': '「2の2」니노니 질문'}, 'ja') == []
    assert subs_over(['Q1'] + ['Q1-%d' % i for i in range(1, 7)] + ['Q2', 'Q2-1']) == ['Q1']
    assert vague_hits({'Q9': '향후 2~3년'}) == ['Q9']
    return 'text'


def _docx_tests(tmp):
    from docx.shared import RGBColor

    def make(path, rows):
        d = docx.Document()
        for row in rows:
            p = d.add_paragraph()
            for t, bold, grey in row:
                r = p.add_run(t)
                r.bold = bold
                if grey:
                    r.font.color.rgb = RGBColor(0x7F, 0x7F, 0x7F)
        d.save(path)
    a1, a2, bad = (os.path.join(tmp, n) for n in ('a1.docx', 'a2.docx', 'bad.docx'))
    make(a1, [[('★ 価格について', True, False), ('（Q1）', True, False)],
              [('★Q1  ', True, False), ('価格改定の規模は？', True, False)],
              [('Q1-1  ', True, False), ('時期は？', False, False)],
              [('Q1-1-1  ', True, False), ('地域別は？', False, False)]])
    make(a2, [[('★Q1  ', True, False), ('「1」いち  ', True, True), ('가격 인상 규모는?', True, False)],
              [('Q1-1  ', True, False), ('「1の1」  ', False, True), ('시기는?', False, False)],
              [('Q1-1-1  ', True, False), ('지역별은? 地域', False, False)]])
    issues, detail = check({'A1': a1, 'A2': a2}, 'ja')
    assert detail['questions'] == 3, detail
    assert issues == ['ko_foreign:Q1-1-1'], issues
    with open(bad, 'wb') as f:
        f.write(b'not a zip')
    assert not integrity(bad)[0]
    return 'docx'


def selftest():
    done = [_text_tests()]
    if docx is not None:
        with tempfile.TemporaryDirectory() as tmp:
            done.append(_docx_tests(tmp))
    print(json.dumps({'selftest': 'pass', 'levels': done}, ensure_ascii=False))
    return 0


def main(argv):
    if '--selftest' in argv:
        return selftest()
    args, opts, i = [], {}, 0
    while i < len(argv):
        if argv[i] in ('--en', '--b', '--lang'):
            opts[argv[i]] = argv[i + 1]
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) < 2:
        print(__doc__)
        print(json.dumps({'ok': False, 'error': 'need A1 and A2'}))
        return 2
    files = {'A1': args[0], 'A2': args[1]}
    if '--en' in opts:
        files['A2-EN'] = opts['--en']
    if '--b' in opts:
        files['B'] = opts['--b']
    issues, detail = check(files, opts.get('--lang', 'ja'))
    for x in issues:
        print('✗', x)
    print(json.dumps({'ok': not issues, 'issues': issues, **detail}, ensure_ascii=False))
    return 0 if not issues else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
