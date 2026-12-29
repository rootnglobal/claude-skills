# 일본 위젯형 IR 라이브러리 절차 (§3-1c~3-1f)

> jp-research-collector SKILL.md에서 옮긴 내용(내용 변경 없음). SKILL.md §3-1c~3-1f 판별 순서에서 해당 위젯일 때 읽는다.

### 3-1c. xj-storage / Wizlabo IR 라이브러리 (일본 중소형 다수)

- **증상**: `/ir/library/{statement,report,securities,integrated_report}/` 의 정적 HTML(~8KB)엔 PDF 링크가 없고, `WllIrLibrary.js`(Wizlabo) 위젯이 문서 리스트를 JS로 렌더한다. 회사별 xj-storage 코드는 `WllBase.js` 안의 `AS#####`.
- **처리**: 브라우저(Claude in Chrome 또는 built-in 브라우저)로 페이지를 열고 `read_page(filter=links)`로 렌더된 href를 추출한다. PDF 실호스트는 `contents.xj-storage.jp/xcontents/{ASxxxxx}/{hash}/{docid}.pdf` — curl 허용 환경이면 헤더 없이 curl 200(egress 제한 환경이면 §5 Chrome 경로). docid는 TDnet식 `140120YYMMDD...` 또는 script판 `YYYYMMDDhhmmss…s.pdf`.
- **연도 전환**: 기본 노출은 최근 2개 회계연도(`max_years:2`). 그 이전은 연도 `<select>`(ref)를 `form_input(ref, value="YYYY")`로 전환 후 재-read. `read_page`가 ~28항목에서 truncate되므로 연도별 단독 조회로 회피한다.
- 판별: IR 라이브러리 페이지 소스에 `WllIrLibrary`·`xj-storage` 문자열이 있으면 이 절차로 바로 간다(앵커 스캔으로 0건 나와도 "자료 없음" 아님).
- 소스에 `XjStorageLoaderLibrary0N(_EN).js` 로더가 있으면 브라우저보다 먼저 `GetList2.aspx` JSON 전체 목록을 curl로 받는다(URL 패턴·doctype 읽는 법·PDF-SUMMARY 스킵: ir-collertor §2-3).
- 위젯 JS의 doctype 합집합 대신 doctype 파라미터를 빼고 `GetList2`를 호출하면 PR情報·その他 적시공시까지 포함한 전체 목록이 온다(436A 실측 2026-12: doctype 지정 13건 vs 미지정 47건). 전체 목록을 먼저 받고 PDF-SUMMARY·XBRL만 거른다.

### 3-1d. irpocket 위젯 IR 라이브러리

- **증상**: IR 라이브러리 정적 HTML에 PDF 링크 0건, 소스에 `//irpocket.com/{code}/irpocket/loader_*.js`가 있다.
- **처리**: 브라우저 불필요. 데이터 피드(JSONP, `window.ir20handler({...})`)를 curl로 받아 괄호 안을 `json.loads`한다.
  - IR 라이브러리 전체: `https://xml.irpocket.com/{code}/JS/ir-all-all.js` (category_name·published·title·link)
  - 적시공시(補足説明資料·業績修正·中計 등): `https://xml.irpocket.com/{code}/JS/release-all-latest-12m.js`, 과거연도 `release-all-12m-{YYYY}01.js`
  - 영문: `ir-entan-all.js`, `ir-enmeet-all.js`
  - 피드 이름은 `config_r*.js`의 `rule:` 블록에서 확인. link는 `//pdf.irpocket.com/C{code}/...` → `https:`를 붙여 curl 200.
  - link는 전체를 그대로 쓴다. 경로 조각만 잘라 재조립하면 `xoA3/`처럼 `x`로 시작하는 세그먼트의 접두가 빠져 196B HTML이 온다(9147 실측) — PDF가 수백 바이트면 URL 재조립을 의심한다.
- 決算補足説明資料·月次売上高는 ir-all-all이 아니라 release 피드에만 있는 경우가 있다(3040·9147 실측) → 두 피드를 모두 확인한다.
- 같은 문서가 피드에 URL 2개로 중복 게재될 수 있다(5805 2Q 단신·보충자료, md5 동일) → 업로드 전 md5로 중복 제거.
- 決算説明会·テーマ別説明会 자료·Q&A는 피드가 아니라 회사 HTML 페이지에만 걸리기도 한다(5805: 아래 검증 표) → 피드만 보고 "없음"으로 단정하지 않는다.

### 3-1e. eir-parts 위젯 IR 라이브러리

- **증상**: WordPress 등 IR 라이브러리 정적 HTML에 PDF 링크 0건, eir-parts JS 위젯이 목록을 렌더한다.
- **처리**: 전체 목록 JSON(JSONP `eolparts_announcement_N(...)`)을 curl로 받는다: `https://ssl4.eir-parts.net/V4Public/EIR/{code}/ja/announcement/announcement_{parts_id}.js` — `item[]`: format_date·title·link·news_type·doc_cat·file_size.
- `parts_id`는 회사별로 다르다(2395는 2, 1은 404) → 1~10을 순서대로 시도하고, 200이 여러 개면 건수가 가장 많은 것을 쓴다(2183은 1·7·8이 200, 8이 전체 목록). 응답 끝의 여분 콤마로 `json.loads`가 실패하면 `(` 다음부터 `JSONDecoder().raw_decode`로 읽는다. 클라우드 egress가 허용된 환경에서 curl 200.

### 3-1f. azcms(ir-service.net) 적시공시 위젯

- **증상**: 적시공시·IR 뉴스 목록을 `azcms.ir-service.net` JSONP가 그린다(정적 HTML엔 링크 없음).
- **처리**: 페이지 소스의 JSONP 요청 URL을 curl로 받는다. `private` 파라미터 = 카테고리 코드 콤마연결 + `company_id`를 **구분자 없이** 붙인 값(예: `0,5,6,...,60` + `{company_id}` → `...,60{company_id}`). 콤마를 하나 더 넣으면 302 → `error.aspx`.
- 응답은 키가 따옴표 없는 JS 객체 → `re.sub(r'([{,])\s*([a-zA-Z_]+)\s*:', r'\1"\2":', s)` 후 `json.loads`. 실측: Yamaichi Electronics(6941), 2026-11.
