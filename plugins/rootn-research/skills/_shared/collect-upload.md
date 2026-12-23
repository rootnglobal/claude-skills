# 수집·다운로드·Drive 업로드 규칙 (common-rules 분리본)

> `_shared/common-rules.md`에서 원문 그대로 옮긴 절이다. 수집·다운로드·Drive 업로드 단계에서만 읽는다. 절 번호는 common-rules 번호를 유지한다.

## 1. 수집 경로 우선순위와 화면 조작 폴백
- **수집 경로 우선순위와 화면 조작 폴백 (수집 계열 공통, 2026-12-17)**: 자동 수집이 어려운 자료는 아래 순서를 검토한 뒤에 '수집 불가'로 판단한다. 3)은 필수 단계가 아니라 필요할 때만 쓴다.
  1) API·커넥터·공시(DART·EDGAR·EDINET·TDnet 등)·blpapi → 2) Claude in Chrome — 웹 서비스 전부(CapIQ 웹·FnGuide 웹·스크리너·구독 사이트, 로그인된 세션) → 3) 화면 조작(컴퓨터 사용) — 데스크톱 앱만(단말 프로그램, 엑셀 애드인, 원격 접속 프로그램으로 들어가는 회사 전용 시스템) → 4) 사용자에게 요청(파일 첨부 등). 화면 조작은 브라우저 안을 클릭·입력하지 못하므로(보기 전용) 웹 서비스는 2)로만 한다.
  - 3)은 2)까지 실패했거나 데스크톱 앱에만 있는 데이터일 때, 조건을 넣어 결과를 받는 검색·스크리닝·조회·허용 범위 export 단건에만 쓴다. 대량 수집, 인증 우회, 추가 과금, 주문 화면, 비밀번호 입력(로그인은 사용자가 직접)은 하지 않는다. 본인 유료 계정(ChatGPT·Grok·회사 Google 계정 등) 화면을 자동 조작하지 않는다는 기존 예외는 그대로다.
  - 대상 PC가 Claude 데스크톱 앱으로 연결돼 있고 화면이 깨어 있을 때만 한다. 연결이 없으면 4)로 바로 가지 않고 실패 보고에 '화면 조작 가능'을 표시한 뒤 넘어간다. 스크린샷 기반이라 느리고 토큰이 많이 들므로 마지막 수단으로 몰아서 처리한다. 같은 방식으로 반복 실패하는 수집 항목은 재시도 대신 3) 전환 가능 여부를 검토한다.
  - 수집 계열 실패 보고에는 '화면 조작 가능 여부(가능-앱명 / 불가 / 미테스트)'를 더하고, 다음 PC 연결 때 몰아 처리할 '화면 조작 대기' 목록을 남긴다. 서비스별 가능 여부는 아직 미테스트다 — 첫 실사용 결과는 `_config/tool_decisions.md`에 기록한다.
- **적재분 먼저(수집 스킬 공통, 2026-12-21)**: 뉴스·커뮤니티·리뷰·랭킹을 모으기 전에 Drive `_config/`의 시트 `feed_store`에서 해당 종목코드 탭을 읽고, 적재된 기간은 다시 수집하지 않는다. 시트나 탭이 없으면 평소대로 수집한다. 수집 결과 보고에는 '레지스트리 승격 후보(소스·URL·이유)'를 적는다 — 이번에 쓸모 있었는데 시트 `source_registry`에 없는 소스다.
- **파일명·저장 위치(수집 스킬 공통, 2026-12-23)**: 저장 파일명은 `<영문사명>_<코드>_<내용>_<YYMMDD>`로 시작하고(요약·csv 같은 부산물도 같다. 공시처럼 자료 기준월이 이름에 들어가면 그것으로 날짜를 갈음한다), 종목 폴더 바로 아래가 아니라 `IR/` 또는 `리서치/`에 저장한다. source_index·evidence_summary·research_memory만 종목 폴더 최상위에 둔다.

## 4. 드라이브 업로드 — 세부 예외 (원칙 1~3은 common-rules §4)
   - 예외 — 제자리 수정 파일(프로젝트 지침이 정한 ID 유지 파일): Drive 커넥터는 기존 텍스트 파일의 내용을 바꾸지 못한다(메타데이터만). '새 파일 생성 + 옛 파일 삭제'는 파일 ID를 바꿔 참조를 깨뜨리므로 사용자 승인 없이는 하지 않는다. 폴백 순서: ① 동기화 폴더(Drive for desktop) 경로에 쓸 수 있으면 거기서 직접 고친다 → ② 안 되면 승인된 내용 교체 경로(Claude Code 데스크톱의 교체 클라이언트 — 허용 목록 파일만, ID 유지, 교체 전 로컬 백업)를 쓴다 → ③ 둘 다 없으면(claude.ai·Cowork 등) 수정본을 로컬에 남겨 사용자에게 Drive 웹 '버전 관리 → 새 버전 업로드'(ID 유지)를 요청한다.
     - 종목별 research_memory(Google Doc)는 예외 — 모든 세션에서 Google Docs 커넥터로 제자리 수정한다(파일 ID 유지, 버전 기록). `_INBOX.md`·`tool_decisions.md` 같은 md 파일은 아래 폴백 순서 그대로다(2026-12-15).
     - ①의 범위(2026-11-27 확인): 업무 데스크톱의 G:(Drive 스트리밍)는 접근 거부된다(회사 보안 추정). ①은 `Desktop\Drive` 미러에 있는 파일만 해당하고, `_config` 파일은 ②의 허용 목록 파일이 아니면 바로 ③으로 간다.
     - ②의 허용 목록(2026-12-21): `tool_decisions`(_config/tool_decisions.md)·`inbox`(Skill/_INBOX.md). 업무 데스크톱 Claude Code에서 `python -X utf8 _ops/drive_replace.py --label <label>` + `--get OUT`(읽기) / `--edits-file`(old→new, 각 1회 일치) / `--append-file` / `--local`(전체 교체), 먼저 `--dry-run`. 교체는 받은 시점 내용의 sha가 같을 때만 되고(다르면 exit 3 — 다시 받아 재실행) 출력 `checks`가 전부 true여야 완료다. `Desktop\Drive` 동기화가 멈추면(로컬과 Drive 수정시각·크기 불일치) ① 대신 ②를 쓴다 — 동기화가 충돌을 '같은 이름의 새 파일'로 올려 ID가 갈라질 수 있다(2026-12-21 _INBOX.md 실측). 이때 로컬에서 사본을 지우고 이름을 바꿔 정리하면 동기화가 경로 기준으로 짝지어 원래 ID 쪽이 휴지통으로 간다 — 정리는 로컬 파일 조작이 아니라 Drive 쪽에서 하거나, 남은 파일을 정본으로 둔다.
   - **직전 버전 정리(사용자 지시 2026-11-27)**: 새 버전(_v2, _v3 …)을 올리고 3점 검증(id·수정시각·용량, 내용·언어)을 마친 직후, 같은 산출물의 직전 버전은 휴지통으로 옮긴다(`trash_file`, 영구 삭제 아님). 미리 승인된 기본 동작이므로 따로 묻지 않는다. 정기 Drive 정리 때 남은 구버전을 지우는 절차도 그대로 둔다.
     - 범위: Claude가 만든 산출물의 버전 체인만(`capabilities.canTrash=true`). 다른 AI·사용자가 만든 파일, canTrash=false 파일, 발송 고정본(`_SENT_YYMMDD` 등 스킬이 보존을 정한 파일)은 건드리지 않고 남아 있다고 보고한다.
     - 새 버전 검증이 실패하면 구버전을 지우지 않는다. 지운 파일명 목록은 결과 보고에 한 줄로 남긴다.
     - 구버전 `trash_file`이 권한 분류기에 거부되면 재시도하지 않고 파일명·링크를 보고한다(정기 Drive 정리 때 처리). 실측 2026-11-27: 5개 중 2개 거부.
   - **외부 AI 파일과 버전명 충돌**: 같은 폴더에 다른 앱(ChatGPT 커넥터 등)이 같은 이름·버전(`_vN`)으로 만든 파일이 있으면 덮어쓰거나 휴지통으로 옮기지 않는다(canTrash=false인 경우가 많고, 사용자가 대조용으로 둔 것일 수 있다). 겹치지 않는 다음 번호를 쓰고 보고에 한 줄 남긴다. '직전 버전 정리'는 이 세션이 만든 파일에만 적용한다(2026-12).
   - **다른 세션 작업 중 확인**: 새 버전 파일·메일 초안을 만들기 전에 같은 종목 폴더에서 최근 1시간 안에 수정된 파일이 있는지 `search_files`(modifiedTime > now−1h)로 확인한다. 있으면 다른 세션이 작업 중인 것으로 보고 그 산출물(초안·발송본)은 만들지 않고 보고에 남긴다(실측 2026-12: 질문지 송부 초안을 만들려던 시점에 다른 세션이 새 버전을 올리고 직전 버전을 휴지통으로 옮긴 상태였다 — 그대로 진행했으면 구버전 첨부 초안이 생길 뻔했다).

## 9. 다운로드/업로드 기술 표준 (collector 계열)
- 런타임에 Chrome download path 확인 (`request_cowork_directory`).
- binary download는 same-origin `fetch → blob` (curl/wget 아님).
- **Drive 업로드는 방법 D(`drive_uploader.py`, Drive API resumable+md5)를 최우선**으로 쓴다. Cowork에 연결된 폴더에 `drive_uploader.py`+`credentials.json`+`token.json` 이 있으면 브라우저 없이 무인 동작. 실행: `py|python3 drive_uploader.py --folder <ID> [--name-suffix _v2] <파일들>` (셋업: ir-collertor `scripts/SETUP_Drive_API_uploader.md`).
  - 커넥터 `create_file`은 `base64Content`에 **파일 참조 `sha256:<hex>:<절대경로>`**를 넣으면 앱이 바이트를 직접 채운다(모델 전사 없음, 2026-11 실측: 115KB txt·131~479KB PDF 5건·0.37MB docx 용량 일치, txt는 내려받아 sha256 일치). 한도는 커넥터 1회 호출 4.2MB(파일 실효 약 3.1MB) — 6.3MB·11MB PDF는 거부됐다(2026-11-27 재실측: 3,104,532 B 성공 / 4,137,449 B 거부). 파일 참조 방식은 업로드 후 응답 fileSize = 로컬 바이트(`wc -c`)로 검증 충분. 방법 D가 없는 세션(클라우드·claude.ai)에서는 파일 참조가 1순위이고 xlsx·md도 같다(2026-11-30 실측: xlsx를 `contentMimeType`=xlsx MIME, `disableConversionToGoogleType=true`로 업로드, 응답 fileSize 일치). PDF도 `disableConversionToGoogleType=true`를 반드시 넣는다. 빠뜨리면 Google 문서로 변환된다(응답 mimeType=vnd.google-apps.document, fileSize=1).
    - **대용량 PDF 폴백(약 3.1MB 초과)**: ① qpdf 무손실 재압축 → ② 그래도 크면 `qpdf --pages`로 페이지 범위 분할(`_partNofM_pA-B.pdf` — jp-research-collector `scripts/split_pdf.py`가 파일당 3.0MB 이하로 탐욕 분할한다. 분할은 공유 리소스가 조각마다 복제돼 총량이 늘어난다: 16.3MB → 19.9MB/8조각, +20%) → ③ 분할이 10조각 이상이거나 이미지 위주라 재압축 효과가 없으면(gs/pikepdf 20→15MB 실측) `pdftotext` 읽기 순서 모드(`-layout` 금지 — 다단 편집물이 뒤섞임) 페이지 마커 텍스트를 올리고 원본 URL 기재 + 수동 업로드 요청.
    - 클라우드 세션의 데스크톱 Drive 미러 경유(`device_request_folder_access` → `device_commit_files`)는 auto mode 분류기가 1회 거부할 수 있다 — 사용자가 채팅으로 허용 의사를 밝힌 뒤 재요청하면 승인된다(2026-11 실측, 20건·약 135MB 1회 호출 → 약 30초 후 Drive 반영 → `search_files`로 id 확보 → `copy_file`로 캐논 폴더). 대용량이 예상되면 시작 시 폴더 연결을 먼저 요청하고, 안 되면 보고에 미업로드 목록 + 선택지를 남긴다.
      폴더를 연결할 수 있는 세션이면 3.1MB 초과 PDF는 qpdf 폴백보다 이 미러 경로를 먼저 쓴다(2026-12 4901: 30건·187MB 1회 commit, 분류기 거부 없이 약 30초 내 반영, 전건 용량 일치). qpdf 재압축 효과는 사이트에 따라 0~40%다(이미지 위주 IR PDF·통합보고서 0~7%, 8056 통합보고서 장별 PDF는 `--recompress-flate --compression-level=9 --object-streams=generate`로 −29~−41%, 有報 −7.5%로 전부 3.1MB 아래) — 한도를 조금 넘는 파일은 qpdf 1회를 먼저 해 보고, 그래도 크면 미러로 보낸다.
    - **혼합 업로드 순서(2026-12 실측 4704·5889·3064)**: 3.1MB 이하는 `create_file` 파일 참조로 캐논 폴더에 바로(1파일 1호출), 초과분만 미러 `Desktop\Drive\_{영문사명}{코드}_intake_{YYMMDD}\`에 `device_commit_files` 1회 → `search_files`(parentId=intake 폴더) 1회로 전 파일 id 확보 → `copy_file`(title 지정)로 캐논 폴더에 넣는다. 미러에는 초과분 사본만 남아 정리 대상이 준다. 실측: 초과분 8~13건·29~86MB가 분류기 거부 없이 약 30초~2분 안에 반영, 전건 용량 일치.
    - `device_commit_files`의 stagedPath는 파일당 25MB 한도다 — 더 큰 공개 PDF는 데스크톱 `device_bash`로 원본 URL을 intake 폴더에 직접 curl한다(2026-12 실측: 28.6MB 1회 성공, 용량 일치). intake 폴더 파일은 `canMoveItemWithinDrive=false`라 캐논 폴더로는 `copy_file`만 된다.
    - 미러(`Desktop\Drive`)에 `cp`한 파일은 수십 초 뒤 nlink=2(하드링크)가 되어 `device_stage_files`가 'file is hardlinked'로 거부한다 → 컨테이너로 가져올 파일(텍스트 변환본 등)은 미러가 아니라 다운로드 폴더에 python으로 새로 써서 스테이징한다(2026-12).
    - claude.ai 샌드박스에서 `/mnt/user-data/outputs`·`/mnt/project-files` 아래 파일은 파일 참조가 거부된다("can't be sent by reference") — 세션 작업 폴더(`/home/claude`, `/home/user/upload` 등) 아래로 복사한 뒤 참조한다(2026-11 실측, docx 4건 용량 일치. `/mnt/project-files`는 2026-12 실측).
    - 업로드 직후 `read_file_content`가 빈 문자열을 줄 수 있다(docx 인덱싱 지연). 30초 뒤 1회 재확인하고, 그래도 비면 '본문 재확인'(§4-3)은 `download_file_content`로 받아 sha256 일치 + python-docx 문단 추출로 대체한다. 해시가 다르면 손상으로 보고 재업로드.
  - 파일 참조 미지원(인라인 base64만) 환경에서만 아래 한도·방법 D 폴백을 적용한다. 인라인 base64를 직접 타이핑하는 경우만 **≲30KB**(2026-10 실측: 45KB docx에서도 1글자 전사 오류). 약 3MB를 넘거나 파일 참조를 쓸 수 없으면 방법 D, 업로더가 없으면 연결된 로컬 Drive 동기화 폴더 경유 또는 사용자 수동 업로드로 돌리고 실패 항목으로 flag한다. `file_upload`(Chrome)는 Google Drive가 HTML `<input type=file>` 을 안 열어 **부적합**.
  - 인라인 base64 업로드는 용량 일치만으로 검증되지 않는다(1글자 전사 오류도 용량 동일). 업로드 후 `download_file_content`로 받아 로컬 md5 비교 + docx/xlsx는 zip `testzip`. 같은 위치에서 오류가 반복되면 해당 zip 엔트리 압축방식을 바꿔(예: STORED) 새 파일명으로 재업로드하고, 손상본 정리는 사용자 확인 후.
- 로그인 없는 JS 페이지 본문은 Chrome 스크린샷 대신 Crawl4AI로 markdown을 받는다(`crwl URL -o markdown`, GitHub Actions는 `_ops/fetch_markdown.py`). 로그인이 필요한 페이지만 Claude in Chrome. Crawl4AI가 없는 환경(claude.ai·모바일, 스마트 앱 컨트롤이 막는 업무 데스크톱)에서는 Chrome을 그대로 쓴다.
- EDINET은 API v2 + `Investment Research/_config/edinet_api.txt` 구독키.
- 클라우드 셸 allowlist에 막힌 일본 회사 IR PDF(eir-parts)·EDINET PDF는 데스크톱 기기 연결 세션의 `device_bash` curl로 받아진다(2026-12). 받은 뒤 `head -c4` = `%PDF` 확인.
- **Drive에 이미 있는 PDF 재활용(클라우드 세션)**: Drive 커넥터 `download_file_content`는 바이너리를 컨테이너 파일로 바로 저장한다(base64 아님, 2.7MB도 성공, 2026-12) → `pdftotext`/`pdftoppm` 파이프라인에 넣는다. 재수집보다 이 경로를 먼저 쓴다.
  `pdftotext` 일본어 추출은 컨테이너 환경에 따라 다르다 — 클라우드 컨테이너는 Adobe-Japan1 language pack이 없어 빈 출력이나 'Missing language pack' 오류가 나므로 pypdf로 대체한다. pypdf도 일부 글꼴 인코딩(특히 適時開示·DATABOOK PDF)에서 문자가 깨진다(mojibake) → 수집 단계에서 텍스트층 추출 가능 여부를 일괄 점검하고, 실패 파일명을 수집 요약에 flag한다(실측 3046, 2026-12: 78건 중 15건).
- **有報가 이미지 PDF(텍스트층 없음)일 때 숫자 대조**: OCR 전에 regfis.com 보고서 페이지(`https://regfis.com/reports/{제출일}_{docID}_{EDINET코드}_...`)를 WebFetch하면 관련당사자·주요고객·계약부채 수치를 텍스트로 받을 수 있다(검증 사례 5599, 2026-12).

## 13. 대용량 Drive 파일 처리 (커넥터 응답 폭증 대응)
- **토큰 초과로 파일 저장된 응답은 재시도 금지.** `read_file_content`/`search_files` 결과가 커서 파일로 떨어지면, 같은 호출을 다시 하지 말고 bash `python3`로 그 JSON의 `fileContent`(또는 결과 배열)를 슬라이스해 청크 단위로 읽는다. 예: `python3 -c "import json; d=json.load(open(P)); print(d['fileContent'][A:B])"`.
- **폴더구조·title 탐색은 `search_files`에 `excludeContentSnippets:true`.** 콘텐츠 스니펫이 응답을 폭증시켜 토큰 초과를 유발한다. 스니펫은 본문 검색(fullText)이 목적일 때만 켠다.
- **docx는 .docx 원형을 유지해 올린다**: `base64Content` + `contentMimeType`=`application/vnd.openxmlformats-officedocument.wordprocessingml.document` + `disableConversionToGoogleType:true`. (생략하면 Google Docs로 변환돼 서식이 깨진다.) 업로드 후 §4대로 id·수정시각·용량 3점 검증.
- **soffice로 렌더한 미리보기 이미지는 Windows outputs 경로로 Read한다.** `/sessions/...`(기기 마운트) 경로는 Read 툴로 못 읽으므로, device로 commit된 사용자 디스크 outputs 경로를 지정해 읽는다.

## 14. EDINET DB
- 일본 재무·대주주·대량보유: EDINET DB(무료 100 req/일, 질문 1건에 6~10 req). 대화형 개별 종목은 MCP `edinetdb`(경량 `/mcp/lite`), 전수 스캔은 REST(`X-API-Key`, 'RootN API Keys' 시트 `EDINETDB_API_KEY`) 또는 EDINET API v2(§9). 제3자 가공 데이터라 판정에 쓰는 핵심 숫자는 EDINET API v2 원천과 대조하고, 한도에 걸리면 EDINET API v2로 넘어간다.
