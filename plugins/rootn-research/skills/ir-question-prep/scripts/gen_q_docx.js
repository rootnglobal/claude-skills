// ir-question-prep 질문지 docx 생성 참고 구현 (docx-js). 회사 데이터 없음 — 모든 내용은 입력 JSON에서 받는다.
// 실행: node gen_q_docx.js <ja|en|ko> <out.docx> [full|q|cs]   (데이터: 환경변수 QDATA 경로, 없으면 같은 폴더의 q_data.json — callsheet.json도 그 데이터 파일과 같은 폴더에서 찾는다. full = 질문지 + (ko이고 callsheet.json이 있으면) 콜시트, q = 질문지만, cs = 콜시트만(ko 전용))
// q_data.json 스키마(요약):
//   meta: {date_ja, date_en, date_ko}(빈 문자열이면 그 줄 생략)  creator: 문서 작성자(선택)
//   hide_top: Top 박스 생략(기본: 신형 표지(focus_items)면 생략, 구형이면 표시)  cover_header: true면 신형 표지에도 일시·회사명 줄과 intro 문단을 넣음(기본 생략 — 발송본 표지 1쪽 확보)  read_numbers_ja: true면 국문본 번호 옆에 일본어 읽기(「5の2」고노 니) — 번호를 일본어로 부르는 미팅만
//   cover[lang]: {title, firm(빈 문자열이면 회사명 줄 생략, 제목 아래 구분선만), footer, top_title, model_note,
//     (신형 표지) intro(cover_header일 때만), about_h, about_items[], focus_h, focus_lead2, focus_items[[항목, 내용('／'로 줄 나눔), 관련 Q]], guide_h, guide_items[]
//     (구형 표지) greet, purpose, focus_lead, focus[], guide}
//   top: [{q:'Q1', ja, en, ko}] (선택)
//   cats: [{ja, en, ko, note?: true(=cover.model_note) | 문자열 | {ja,en,ko} | 줄 배열(언어별 값도 배열 가능 — 趣旨 줄 + 모델링 줄을 두 문단으로), qs: [{id:'Q1', star?, ja, en, ko, ref_ja?, ..., subs?: [{id:'Q1-1', star?, ..., subs?: [{id:'Q1-1-1', star?, ...}]}]}]}]
// callsheet.json(콜시트를 만들 때): {title, groups[[그룹명, rows[[뜻, 일본어, 한글 발음]]]]} — note·numbers[[번호, 발음]]·num_note·chat·words는 선택이며 기본으로 넣지 않는다(SKILL.md §6 파일 C). 어절 정렬 시작 문단은 이 구현에 없다(_meta/harness_lessons 2026-12-15 참고).
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  BorderStyle, AlignmentType, PageBreak, Footer, PageNumber, LevelFormat } = require('docx');

const lang = process.argv[2];           // ja | en | ko
const out = process.argv[3];
if (!['ja', 'en', 'ko'].includes(lang) || !out) throw new Error('usage: node gen_q_docx.js <ja|en|ko> <out.docx> [full|q|cs]');
const path = require('path');
const DATA = process.env.QDATA || (__dirname + '/q_data.json');   // 세션 데이터 파일을 스킬 폴더 밖에 둘 수 있게(2026-12-16)
const D = JSON.parse(fs.readFileSync(DATA, 'utf8'));
const C = D.cover[lang];
if (!C) throw new Error('q_data.json cover.' + lang + ' missing');
const FONT = lang === 'ja' ? 'Yu Gothic' : (lang === 'ko' ? 'Malgun Gothic' : 'Arial');
const MODE = process.argv[4] || 'full';  // ko: full | q (질문지만) | cs (콜시트만)
if (!['full', 'q', 'cs'].includes(MODE)) throw new Error('mode must be full | q | cs');
const CS_PATH = path.join(path.dirname(DATA), 'callsheet.json');
const CS = (lang === 'ko' && fs.existsSync(CS_PATH) && (MODE === 'cs' || MODE === 'full')) ?JSON.parse(fs.readFileSync(CS_PATH, 'utf8')) : null;
if (MODE === 'cs' && !CS) throw new Error('cs mode needs lang=ko and callsheet.json');
const READ = lang === 'ko' && D.read_numbers_ja === true;
// 국문본 번호 읽기(일본어 숫자의 한글 발음). 본문항 수와 무관하게 1~99 자동 생성.
const HD = ['', '이치', '니', '산', '욘', '고', '로쿠', '나나', '하치', '큐'];
function hn(n) { if (!(n >= 1 && n <= 99)) return String(n); if (n < 10) return HD[n]; const t = Math.floor(n / 10), o = n % 10; return (t > 1 ? HD[t] : '') + '쥬' + HD[o]; }
const HN = new Proxy({}, { get: (_, k) => hn(+k) });
function reading(id) { const m = String(id).match(/^Q(\d+)(?:-(\d+))?(?:-(\d+))?$/); if (!m) return ''; const a = +m[1]; if (!m[2]) return '「' + a + '番」' + HN[a] + '반'; const b = +m[2]; if (!m[3]) return '「' + a + 'の' + b + '」' + HN[a] + '노 ' + HN[b]; const c = +m[3]; return '「' + a + 'の' + b + 'の' + c + '」' + HN[a] + '노 ' + HN[b] + '노 ' + HN[c]; }
const BODY = 21;   // 10.5pt
const W = 9638;    // A4 content width (DXA) with 0.75in? A4 11906 - 2*1134
const STAR = '★';

function run(text, opt = {}) { return new TextRun({ text, font: FONT, size: opt.size || BODY, bold: !!opt.bold, italics: !!opt.italics, color: opt.color }); }
function para(children, opt = {}) {
  return new Paragraph({ children: Array.isArray(children) ? children : [children], alignment: opt.align,
    spacing: { before: opt.before ?? 0, after: opt.after ?? 120, line: opt.line ?? 300 },
    indent: opt.indent, keepNext: !!opt.keepNext, keepLines: true, border: opt.border, numbering: opt.numbering, pageBreakBefore: !!opt.pbb });
}

const children = [];
const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
function tbl(header, rows, widths, boldCols = [2]) {
  const mk = (cells, head) => new TableRow({ cantSplit: true, tableHeader: head, children: cells.map((c, i) => new TableCell({ width: { size: widths[i], type: WidthType.DXA },
    shading: head ? { fill: '1F3864', type: ShadingType.CLEAR, color: 'auto' } : undefined, borders: { top: border, bottom: border, left: border, right: border },
    margins: { top: 40, bottom: 40, left: 80, right: 80 }, children: [para(run(String(c), { bold: head || boldCols.includes(i), color: head ? 'FFFFFF' : undefined, size: 19 }), { after: 0, line: 260 })] })) });
  return new Table({ width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: widths, rows: [mk(header, true), ...rows.map(r => mk(r, false))] });
}
let CS_END = -1;
if (CS) {
  children.push(para(run(CS.title, { size: 28, bold: true }), { after: 100 }));
  // 2026-12-15 사용자 지시: 읽는 법(note)·번호 읽기표(numbers)·채팅 붙여넣기(chat)·단어 섹션(words)은 기본으로 넣지 않는다 — 입력에 명시했을 때만 그린다.
  if (CS.note) children.push(para(run(CS.note, { size: 19, color: '595959' }), { after: 160 }));
  if (Array.isArray(CS.numbers) && CS.numbers.length) {
    children.push(para(run('질문 번호 읽기', { bold: true, size: 22, color: '1F3864' }), { after: 60, keepNext: true }));
    const half = Math.ceil(CS.numbers.length / 2); const nr = []; for (let i = 0; i < half; i++) { const r = CS.numbers[i + half] || ['', '']; nr.push([CS.numbers[i][0], CS.numbers[i][1], r[0], r[1]]); }
    children.push(tbl(['번호', '발음', '번호', '발음'], nr, [1800, 3019, 1800, 3019], [1, 3]));
    if (CS.num_note) children.push(para(run(CS.num_note, { size: 19 }), { before: 60, after: 160 }));
  }
  (CS.groups || []).forEach(([g, rows]) => { children.push(para(run('말하기 — ' + g, { bold: true, size: 22, color: '1F3864' }), { before: 120, after: 60, keepNext: true }));
    children.push(tbl(['뜻', '일본어', '한글 발음(그대로 읽기)'], rows, [2900, 3338, 3400])); });
  if (Array.isArray(CS.chat) && CS.chat.length) {
    children.push(para(run('채팅 붙여넣기 (복사해서 Zoom 채팅에)', { bold: true, size: 22, color: '1F3864' }), { before: 200, after: 60, keepNext: true }));
    children.push(tbl(['일본어(복사용)', '뜻'], CS.chat, [5638, 4000], []));
  }
  if (Array.isArray(CS.words) && CS.words.length) {
    children.push(para(run('답변에 자주 나올 단어', { bold: true, size: 22, color: '1F3864' }), { before: 200, after: 60, keepNext: true }));
    children.push(tbl(['발음', '일본어', '뜻'], CS.words, [3600, 2800, 3238], [0]));
  }
  CS_END = children.length;
  children.push(new Paragraph({ children: [new PageBreak()] }));
}
// ---- cover ----
const NEWCOVER = !!(C.intro || C.focus_items);
const HEADER = !NEWCOVER || D.cover_header === true;   // 신형 표지는 일시·회사명·인사 문단 없이 제목 → 본문(발송본 표지 1쪽)
const rule = { bottom: { style: BorderStyle.SINGLE, size: 6, color: '1F3864', space: 8 } };
children.push(para(run(C.title, { size: 32, bold: true }), HEADER ? { after: 160, line: 360 } : { after: 200, line: 360, border: rule }));
if (HEADER) {
const DT = (D.meta || {})['date_' + lang];
if (DT) children.push(para(run(DT, { size: 22 }), { after: 60 }));
if (C.firm) children.push(para(run(C.firm, { size: 22 }), { after: 360, border: rule }));
else children.push(para(run('', { size: 4 }), { after: 240, border: rule }));   // 회사명 줄 생략 시 제목 아래 선만 유지
}
const secHead = t => para(run(t, { bold: true, size: 23, color: '1F3864' }), { before: 220, after: 80, keepNext: true,
  border: { left: { style: BorderStyle.SINGLE, size: 24, color: '1F3864', space: 6 } } });
if (NEWCOVER) {
  if (HEADER && C.intro) children.push(para(run(C.intro), { after: 120 }));
  if (C.about_items) {
    children.push(secHead(C.about_h));
    C.about_items.forEach(g => children.push(para(run(g, { size: 20 }), { after: 60, line: 290, numbering: { reference: 'bul', level: 0 } })));
  }
  children.push(secHead(C.focus_h));
  children.push(para(run(C.focus_lead2, { size: 20, color: '404040' }), { after: 120, keepNext: true }));
  const nb = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' }, ln = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
  const FW = [2850, 4988, 1800];
  children.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: FW,
    rows: C.focus_items.map(([h, dt, refs], i) => new TableRow({ cantSplit: true, children: [
      new TableCell({ width: { size: FW[0], type: WidthType.DXA }, shading: { fill: 'E8EEF7', type: ShadingType.CLEAR, color: 'auto' },
        borders: { top: ln, bottom: ln, left: nb, right: nb }, margins: { top: 60, bottom: 60, left: 120, right: 100 },
        children: [para(run((i + 1) + '. ' + h, { bold: true, color: '1F3864' }), { after: 0, line: 280 })] }),
      new TableCell({ width: { size: FW[1], type: WidthType.DXA }, borders: { top: ln, bottom: ln, left: nb, right: nb },
        margins: { top: 60, bottom: 60, left: 140, right: 100 },
        children: dt.split('／').map(s => para(run(s, { size: 20 }), { after: 0, line: 280 })) }),
      new TableCell({ width: { size: FW[2], type: WidthType.DXA }, borders: { top: ln, bottom: ln, left: nb, right: nb },
        margins: { top: 60, bottom: 60, left: 100, right: 80 },
        children: [para(run(refs, { size: 18, color: '7F7F7F' }), { after: 0, line: 280 })] })] })) }));
  children.push(secHead(C.guide_h));
  C.guide_items.forEach(g => children.push(para(run(g, { size: 20 }), { after: 60, line: 290, numbering: { reference: 'bul', level: 0 } })));
} else {
children.push(para(run(C.greet), { after: 160 }));
children.push(para(run(C.purpose), { after: 200 }));
children.push(para(run(C.focus_lead, { bold: true }), { after: 80, keepNext: true }));
C.focus.forEach(f => children.push(para(run(f), { after: 60, numbering: { reference: 'focus', level: 0 } })));
children.push(para(run(C.guide), { before: 200, after: 120 }));
}
const COVER_BREAK_AFTER_TOP = NEWCOVER;
if (!COVER_BREAK_AFTER_TOP) children.push(new Paragraph({ children: [new PageBreak()] }));
else children.push(para(run(''), { after: 120 }));

// ---- top box ----
const HIDE_TOP = D.hide_top ?? NEWCOVER;
if (!HIDE_TOP && (D.top || []).length) {
const topLines = [para(run(C.top_title, { bold: true, size: 24 }), { after: 100 })];
D.top.forEach(t => topLines.push(para([run(STAR + ' ', { bold: true, color: 'C00000' }), run(t[lang], { bold: true }), run(lang === 'ja' ? '（' + t.q + '）' : ' (' + t.q + ')', { bold: true }), ...(READ ? [run('  ' + reading(t.q), { color: '7F7F7F' })] : [])], { after: 60 })));
children.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W],
  rows: [new TableRow({ children: [new TableCell({ width: { size: W, type: WidthType.DXA },
    shading: { fill: 'E8EEF7', type: ShadingType.CLEAR, color: 'auto' },
    margins: { top: 160, bottom: 120, left: 200, right: 200 },
    borders: { top: { style: BorderStyle.SINGLE, size: 8, color: '1F3864' }, bottom: { style: BorderStyle.SINGLE, size: 8, color: '1F3864' },
      left: { style: BorderStyle.SINGLE, size: 8, color: '1F3864' }, right: { style: BorderStyle.SINGLE, size: 8, color: '1F3864' } },
    children: topLines })] })] }));
if (!COVER_BREAK_AFTER_TOP) children.push(para(run(''), { after: 120 }));

}
// ---- body ----
D.cats.forEach((cat, ci) => {
  children.push(para(run(cat[lang], { bold: true, size: 24, color: '1F3864' }), { before: 280, after: 80, keepNext: true, pbb: COVER_BREAK_AFTER_TOP && ci === 0,
    border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: '8EA9DB', space: 4 } } }));
  if (cat.note) {
    const nv = cat.note === true ? C.model_note : (typeof cat.note === 'string' || Array.isArray(cat.note)) ? cat.note : cat.note[lang];
    (Array.isArray(nv) ? nv : [nv]).filter(Boolean).forEach((t, ni, arr) => children.push(para(run(t, { size: 18, italics: true, color: '595959' }), { after: ni === arr.length - 1 ? 120 : 40, keepNext: true })));
  }
  cat.qs.forEach(q => {
    const label = (q.star ? STAR : '') + q.id;
    children.push(para([run(label + '  ', { bold: true, color: q.star ? 'C00000' : '1F3864' }), ...(READ ? [run(reading(q.id) + '  ', { bold: true, color: '7F7F7F' })] : []), run(q[lang], { bold: q.star })],
      { before: 140, after: 80, indent: { left: 700, hanging: 700 } }));
    const ref = q['ref_' + lang];
    if (ref) children.push(para(run(ref, { size: 19, color: '595959' }), { after: 80, indent: { left: 700 } }));
    (q.subs || []).forEach(s => { children.push(para([run((s.star ? STAR : '') + s.id + '  ', { bold: true, color: s.star ? 'C00000' : '404040' }), ...(READ ? [run(reading(s.id) + '  ', { color: '7F7F7F' })] : []), run(s[lang], { bold: !!s.star })],
      { before: 40, after: 70, indent: { left: 1480, hanging: 780 } }));
      (s.subs || []).forEach(t => children.push(para([run((t.star ? STAR : '') + t.id + '  ', { bold: true, color: t.star ? 'C00000' : '7F7F7F', size: 19 }), ...(READ ? [run(reading(t.id) + '  ', { color: '7F7F7F', size: 19 })] : []), run(t[lang], { size: 19, color: '404040', bold: !!t.star })],
        { before: 20, after: 60, indent: { left: 2440, hanging: 960 } }))); });
  });
});
children.push(para(run(lang === 'ja' ? '当日はどうぞよろしくお願いいたします。' : (lang === 'ko' ? '당일 잘 부탁드립니다.' : 'We look forward to speaking with you.')), { before: 160, after: 0 }));

if (MODE === 'cs') children.splice(CS_END);
const doc = new Document({
  creator: (D.creator || ''), title: MODE === 'cs' ? CS.title : C.title,
  styles: { default: { document: { run: { font: FONT, size: BODY } } } },
  numbering: { config: [{ reference: 'focus', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 600, hanging: 360 } } } }] },
    { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 440, hanging: 280 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [run(C.footer + '  -  ', { size: 16, color: '808080' }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: '808080' })] })] }) },
    children }]
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(out, b); console.log('wrote', out, b.length); });
