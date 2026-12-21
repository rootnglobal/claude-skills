# RootN 스킬 공통 규칙 (canonical — 이 파일이 유일한 원본)

> 각 스킬 SKILL.md에는 이 규칙을 복제하지 않는다. 워크플로우 첫 스텝에
> "`_shared/common-rules.md`(로컬 실행 시 스킬 폴더 기준 `../_shared/common-rules.md`)를
> 읽고 전 구간에 적용한다" 한 줄만 둔다. 문구 수정은 반드시 이 파일에서만 한다.

## 1. Fail-fast, never stall
- 소스당 시도 1~2회. 로그인·2FA·CAPTCHA·robots 차단·무응답이면 즉시 포기하고 다음 소스로.
- CAPTCHA: invisible(reCAPTCHA v3 등 사용자 조작 없이 통과)은 그대로 진행한다. 이미지·퍼즐 등 챌린지가 뜨면 풀지 않고 즉시 중단해 사용자 처리로 넘긴다.
- 같은 동작 3회 반복 금지. 우회를 "조금만 더" 시도하며 머무르지 않는다.
- 실패분은 뭉뚱그리지 않고 개별 보고: 항목·소스·날짜·사유·링크. ("n건 실패" 금지)
- **수집 경로 우선순위와 화면 조작 폴백 (수집 계열 공통, 2026-12-17)**: 자동 수집이 어려운 자료는 아래 순서를 검토한 뒤에 '수집 불가'로 판단한다. 3)은 필수 단계가 아니라 필요할 때만 쓴다.
  1) API·커넥터·공시(DART·EDGAR·EDINET·TDnet 등)·blpapi → 2) Claude in Chrome — 웹 서비스 전부(CapIQ 웹·FnGuide 웹·스크리너·구독 사이트, 로그인된 세션) → 3) 화면 조작(컴퓨터 사용) — 데스크톱 앱만(단말 프로그램, 엑셀 애드인, 원격 접속 프로그램으로 들어가는 회사 전용 시스템) → 4) 사용자에게 요청(파일 첨부 등). 화면 조작은 브라우저 안을 클릭·입력하지 못하므로(보기 전용) 웹 서비스는 2)로만 한다.
  - 3)은 2)까지 실패했거나 데스크톱 앱에만 있는 데이터일 때, 조건을 넣어 결과를 받는 검색·스크리닝·조회·허용 범위 export 단건에만 쓴다. 대량 수집, 인증 우회, 추가 과금, 주문 화면, 비밀번호 입력(로그인은 사용자가 직접)은 하지 않는다. 본인 유료 계정(ChatGPT·Grok·회사 Google 계정 등) 화면을 자동 조작하지 않는다는 기존 예외는 그대로다.
  - 대상 PC가 Claude 데스크톱 앱으로 연결돼 있고 화면이 깨어 있을 때만 한다. 연결이 없으면 4)로 바로 가지 않고 실패 보고에 '화면 조작 가능'을 표시한 뒤 넘어간다. 스크린샷 기반이라 느리고 토큰이 많이 들므로 마지막 수단으로 몰아서 처리한다. 같은 방식으로 반복 실패하는 수집 항목은 재시도 대신 3) 전환 가능 여부를 검토한다.
  - 수집 계열 실패 보고에는 '화면 조작 가능 여부(가능-앱명 / 불가 / 미테스트)'를 더하고, 다음 PC 연결 때 몰아 처리할 '화면 조작 대기' 목록을 남긴다. 서비스별 가능 여부는 아직 미테스트다 — 첫 실사용 결과는 `_config/tool_decisions.md`에 기록한다.

## 2. 자동 진행 vs 사전 확인
- 자료 수집·다운로드·드라이브 업로드·폴더 생성은 묻지 않고 바로 진행한다.
- **비차단 요청(ask-async)**: 사용자 입력이 꼭 필요한 지점(순수 식별·MI KEY·자격 등)에서도 **작업을 멈추지 않는다**. 필요한 입력은 **한 번에 모아** 요청하되, 그 사이 입력 없이 가능한 나머지 항목·소스·태스크를 **먼저 다 진행**한다. 응답이 없으면 **막힌 항목만 스킵**하고 계속하며, 스킵분은 개별 보고(항목·필요입력·사유). 요청은 결과 보고에 함께 싣고, 그 하나 때문에 전체를 대기시키지 않는다. (되돌릴 수 없는 작업의 사전 확인은 예외 — 아래 원칙 유지.)
- **파일 산출물 전 추가 입력 확인(2026-12-15 사용자 지시)**: 대화형 세션에서 문서·스프레드시트·PDF 같은 파일 산출물(Drive 업로드 포함)을 만들기 직전에, 사용자에게 더 줄 자료(다른 AI 답변·메모·추가 문서)가 있는지 한 번 묻고 답을 받은 뒤 만든다. 사용자가 같은 건을 다른 AI(ChatGPT 등)에게 병행해 묻는 경우가 많아, 먼저 만들면 곧 다시 만들게 되기 때문이다(실측 2026-12: 질문지·모델 새 버전을 올린 직후 추가 자료가 두 번 와서 재작업). 위 비차단 원칙의 예외로 파일 생성만 기다리고, 자료 수집·분석·변경안 설계처럼 그 전 단계는 계속 진행한다. 물을 때 지금까지 정리한 변경 요지를 몇 줄로 함께 보여 준다(질문 도구가 있으면 그것으로). 묻지 않는 경우: 사용자가 이미 '자료는 이게 전부'·'바로 만들어'라고 한 경우, 예약·무인 실행(물을 사람이 없으므로 만들고 그 가정을 보고 첫 줄에 적는다), 같은 태스크에서 이미 확인을 받은 뒤의 작은 수정본.
- **기본 업로드 정책**: 클로드가 수집하거나 생성한 최종 산출물(수집 자료·노트·모델·문서 등)은 기본적으로 해당 종목/테마 Drive 폴더에도 업로드한다(§9 방법 D로 올리고 §4로 검증). 폴더 구조는 `Investment Research/[종목명 (티커)]/{IR/, 리서치/, Model/}`; 대상이 모호하면 기존 폴더 우선, 없으면 사용자에게 확인. 임시·중간 파일은 업로드 제외.
- 되돌릴 수 없는 작업은 반드시 사전 확인: 드라이브 파일 이동/휴지통, 이메일 발송, 웹폼 제출.
  예외: §4의 '새 버전 업로드 후 직전 버전 휴지통 이동'은 사전 확인 없이 진행한다(사용자 지시 2026-11-27).
  (이메일은 임시보관함 저장까지, 웹폼은 작성까지가 스킬의 몫이다.)
- **IR outreach 웹폼 예외**: IR 미팅 요청 웹폼(ir-webform, ir-meeting-request-jp의 웹폼·みんせつ 경로)은 **기본 제출**한다 — 확인 화면(確認)이 있으면 입력값과 대조한 뒤 送信. 제출에 필수인 개인정보 처리 동의는 체크하고, 마케팅·뉴스레터 수신 동의는 체크하지 않는다. 그 외 폼은 위 사전 확인 원칙을 유지한다.
- **Bloomberg 덤프 재사용**: 종목의 재무·컨센·가이던스·리비전을 다루는 분석 스킬은 시작 시 최신 `*_bbg_*.xlsx`
  (bbg-sync 덤프)를 **1차 소스로 확인·활용**한다(시트 Meta/Consensus/Guidance/Recs/Revisions/
  Actuals_Q/Px/Macro; 상세 스키마는 bbg-sync SKILL §6). **위치**: Drive 검색 `title contains '{코드}JTEquity_bbg_'`
  (한국 `KSEquity`)로 찾아 파일명 날짜 최신본 사용 — 보통 `Bloomberg_Inbox/dumps/`(BBG PC 자동 동기화, 주 1회 월요일
  갱신), 예전 인제스트분은 `[종목]/Model/`. 파일명 날짜를 데이터 기준일로 명시. 없으면 기존 소스.
  BEst/CEst **레벨 절대치는 이상치 QC 후** 사용(bbg-sync §4a).

## 3. 파일명·폴더명
- 산출물 파일명은 ASCII (NFC/NFD 이슈 회피). 한글/일문 표시명이 필요하면 Drive 표시명에서만.
- 드라이브 폴더명: `[종목명 (티커)]` — 한국어 또는 영어만, 일본어 표기 금지.
- 로컬 수집 폴더도 영문/로마자 기본 (예: `sony_6758_2607/`).
- 멀티바이트 기호(×→↑↓÷)가 든 파일은 bash heredoc('EOF')으로 생성하거나 ASCII 대체(x, ->).

## 4. 드라이브 업로드 3점 검증
1. 덮어쓰기 대신 새 파일명(`_v2` 등 suffix).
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
2. 링크 공유 전 방금 올린 파일의 id·수정시각·용량을 확인.
3. 업로드 후 내용·언어를 재확인.
> `drive_uploader.py`(방법 D)는 업로드 후 size·md5Checksum·수정시각을 자동 대조해 무손실을 확정한다.

## 5. 데이터·출처
- 신뢰 가능한 소스의 숫자는 최대한 끌어온다. 저신뢰 수치도 버리지 않고 "신뢰도 낮음" 표기 후 활용.
- 신뢰도 태그: 별(공시·감사) / 반(실적콜·리포트 2차인용) / 세모(뉴스·추정 = "신뢰도 낮음").
- 읽지 못한 자료는 파일명·위치·실패 사유와 함께 명시적으로 flagging.
- 모든 수치·주장에 출처. 모르면 "확인 필요" — 지어내지 않는다.
- 사용자가 대화 중 "드라이브에 추가된 자료 참고"라고 하면 종목 폴더(ancestors 기준)에서 createdTime > (대화 시작 시각)으로 검색해 새 파일을 열거하고, 하위 폴더(BB_Docs_* 등)까지 nextPageToken으로 끝까지 본다.

## 6. 수집 기간 기본값
- IR·리서치·뉴스 수집은 **최근 2년** (사용자가 달리 지정하지 않는 한).

## 7. 예시 작성 규칙
- 스킬 문서·템플릿의 예시에는 generic placeholder만 사용한다. 실존 종목명·수치 하드코딩 금지.
- 예외: 참조 데이터 표(IR 도메인·사이트 URL 패턴 등)와 기술 근거의 "검증 사례(YYYY-MM)"·"실측" 표기(IR 위젯·CapIQ 동작 등 = 종목코드 + 현상)는 실존 종목명을 허용한다. 미팅 답변·지분·마진 서열·가이던스·thesis 같은 리서치 내용은 "실측 A사"로 일반화한다(2026-12-04). 템플릿·지시 본문은 여전히 placeholder.

## 8. 발신자·CC 표준 (아웃리치 계열)
- 자사 발신 계정·CC·서명은 Drive `_config/sender.txt`에서 읽는다(개인 주소를 문서에 직접 기재하지 않는다).
- `_config/sender.txt` 항목: `email`(발신), `cc`(IR 미팅요청·질문지 발송 공통 CC), `name`/`company`(서명), `name_kr`/`name_en`(리서처 국문·영문 이름 — 템플릿에 실명을 쓰지 않고 이 값으로 채운다), `phone`, `postal_code`/`address_en`(주소 필수 폼용 — 해외 폼은 `address_en`), `address_kr`(선택 — 파일에 없을 수 있음, 국내 폼은 회사 주소 불필요).
- IR 미팅 기본 참석자는 Drive `_config/ir_meeting_attendees.txt`(비공개)에서 읽는다 — 키: `attendee_en`/`attendee_ja`/`title_en`/`title_ja`/`interpreter_count`/`emergency_1`/`emergency_2`(ir-meeting-reply). 값은 문서에 쓰지 않는다.
- 자사 도메인(답변 판정 시 '우리 쪽'): rootnwm.com, rootnglobal.com 전체

## 9. 다운로드/업로드 기술 표준 (collector 계열)
- 런타임에 Chrome download path 확인 (`request_cowork_directory`).
- binary download는 same-origin `fetch → blob` (curl/wget 아님).
- **Drive 업로드는 방법 D(`drive_uploader.py`, Drive API resumable+md5)를 최우선**으로 쓴다. Cowork에 연결된 폴더에 `drive_uploader.py`+`credentials.json`+`token.json` 이 있으면 브라우저 없이 무인 동작. 실행: `py|python3 drive_uploader.py --folder <ID> [--name-suffix _v2] <파일들>` (셋업: ir-collertor `scripts/SETUP_Drive_API_uploader.md`).
  - 커넥터 `create_file`은 `base64Content`에 **파일 참조 `sha256:<hex>:<절대경로>`**를 넣으면 앱이 바이트를 직접 채운다(모델 전사 없음, 2026-11 실측: 115KB txt·131~479KB PDF 5건·0.37MB docx 용량 일치, txt는 내려받아 sha256 일치). 한도는 커넥터 1회 호출 4.2MB(파일 실효 약 3.1MB) — 6.3MB·11MB PDF는 거부됐다(2026-11-27 재실측: 3,104,532 B 성공 / 4,137,449 B 거부). 파일 참조 방식은 업로드 후 응답 fileSize = 로컬 바이트(`wc -c`)로 검증 충분. 방법 D가 없는 세션(클라우드·claude.ai)에서는 파일 참조가 1순위이고 xlsx·md도 같다(2026-11-30 실측: xlsx를 `contentMimeType`=xlsx MIME, `disableConversionToGoogleType=true`로 업로드, 응답 fileSize 일치).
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
- **오디오·영상 transcript (팟캐스트·인터뷰·설명회 — Claude가 음성에서 만드는 전사본)**: 공개 팟캐스트·오디오는 아래 경로가 1순위다. YouTube 영상은 자막(Agent Reach)·사용자 제공(Gemini Neon 등, jp-research-collector §4-6)이 안 될 때의 폴백으로 쓴다.
  - 찾기: Apple Podcasts 링크면 show id로 `https://itunes.apple.com/lookup?id=<id>` → `feedUrl` → RSS의 해당 에피소드 `enclosure`(mp3). RSS에 `podcast:transcript` 태그가 있으면 그것부터 쓴다. 에피소드 검색은 `https://itunes.apple.com/search?term=<q>&media=podcast&entity=podcastEpisode&limit=200`(키 불필요, releaseDate·trackTimeMillis·episodeUrl).
  - 받기: `curl -L`. 클라우드 세션에서 itunes·anchor.fm·cloudfront·megaphone·podtrac·libsyn·acast·art19·blubrry·huggingface 접속 확인(2026-12-15). YouTube는 클라우드에서 봇 차단('Sign in to confirm')이라 자막·오디오 모두 안 된다 → 데스크톱 Agent Reach 또는 사용자 제공. 원본 오디오는 용량 때문에 Drive에 올리지 않고 링크만 머리말에 남긴다.
  - 전사: `pip install --break-system-packages faster-whisper` → `WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=<코어수>)`, `transcribe(beam_size=1, vad_filter=True, language="en", initial_prompt=<출연자·핵심 고유명사>)`. 일본어 등은 다국어 small/medium + `language` 지정. 파일 경로를 넘겨 `TypeError: open() got an unexpected keyword argument 'metadata_errors'`(설치된 av 버전 충돌)가 나면 ffmpeg로 16kHz mono s16le 디코딩한 numpy float32 배열을 넘긴다. 2코어에서 75분 오디오가 약 11분(small.en) — 백그라운드로 돌리고 진행만 확인한다.
  - 정리본 형식(사용자 요청 2026-12-15 "요약이 아니라 빠짐없이, 잘 읽히게"): 머리말(제목 — 쇼·회차·주제, 공개일·녹음일·길이, 진행자·게스트 직함, 원본 링크 — 에피소드·오디오·쇼 노트, 정리 방식 1줄 "자동 받아쓰기 후 정리. 요약·생략 없음, 말버릇·되풀이·맞장구·광고만 제거. 화자는 맥락으로 구분. [?] 잘 안 들린 부분, [ ] 정리자 보충. 인용 전 숫자는 오디오 확인") → 목차(주제 섹션 보통 8~25개, 각 [타임스탬프]) → 본문(섹션 제목 = 사용자 언어로 쓴 주제 + [타임스탬프], 발화는 화자별 문단 `**성:** [mm:ss] 본문`, 1시간 넘으면 [h:mm:ss], 본문은 원어 그대로 — 번역은 요청 시만).
  - 정리 규칙: 내용·숫자·고유명사·여담은 모두 남긴다(요약 금지). 말버릇·같은 말 반복·하다 만 문장·의미 없는 맞장구만 지우고 표현은 바꾸지 않는다. 오인식은 맥락상 확실할 때만 고치고 불확실하면 [?]/[불명확]. 화자의 사실 오류는 고치지 않고 [sic]. 광고·후원·면책 고지는 "(광고 생략 mm:ss–mm:ss)" 한 줄. 정리 뒤 원문의 숫자·핵심 고유명사 목록을 python으로 정리본과 대조해 누락 0을 확인한다.
  - 산출: md를 Drive에 Google 문서로 올린다(`create_file`, contentMimeType `text/markdown`, 변환 허용 — 제목·굵게·목록 유지 확인). 새 버전은 §4(`_v2`, 직전 버전 휴지통).
  - ir-meeting-transcript의 Transync 원문 저장은 원문 보존 목적이라 이 형식을 적용하지 않는다(정리본이 필요하면 별도 파일로 추가).

## 10. Self-review 위치
- self-review 섹션은 마지막 워크플로우 스텝 바로 뒤에 둔다 (문서 말미 원칙 블록보다 앞).

## 11. 판정 근거의 검증 가능성 (분석·판정 계열 스킬 공통)
- **전제 검증**: 사용자 질문·다른 AI 결과·이전 세션 요약에 들어 있는 전제(수치·사실·사용자 계정/구독/보유 상황)는 확인 전까지 가설로 다룬다. 확인 안 된 전제 위에 결론을 쌓지 않고, 먼저 '확인 안 된 전제' 한 줄로 표시한 뒤 검증한다. 사용자 가설과 외부 AI 주장은 둘 다 원자료로 반증을 시도한다.
- **노출은 절대치 단독 금지**: 테마 노출은 자산/매출/이익 비중 %와 단위 민감도 %(가격변수 1단위당 순이익 영향)로 정규화해 제시하고, 절대치는 산출 근거로만 병기한다. 개수 기준 %(척수·건수·점포수)는 자산 크기(용량)·시장 구분·계약 부착을 모두 무시하므로 단독으로 판정하지 않는다.
- **계약구조 레이어 (스팟 vs 장기)**: 자산이 있어도 장기계약(COA·기간용선·CVC·장기공급 등)이 부착되어 있으면 시황 수혜는 0에 수렴한다. 회사 공시 익스포저(시황:안정 비율, 익스포저 자산수/일수)를 최우선으로 하고, 해외 종목은 현지어 IR 원문 검색을 포함한다. 미공시면 추정 후 "신뢰도 낮음" 표기.
- **노출 크기보다 구성**: 노출 %가 비슷해도 최대 이익원이 테마와 무관하거나 역행(드래그 자산)하면 판정이 갈린다. 이익 비중 상위 1~2개 사업이 테마의 순풍/무풍/역풍 중 어디인지 한 줄로 명기한다.
- **다축 테마는 축별 분리**: 테마가 복수의 가격축이면 노출표를 축별로 따로 만든다 — 같은 회사가 축에 따라 순위가 뒤집힌다. thesis(어느 가격에 베팅하는가)를 먼저 정의한다.
- **시황 방향 사전 검증**: 판정 근거로 시황 방향을 쓰기 전에 스크리닝 시점의 최신 스팟 데이터(주간 지수, 연속 상승/하락 주수, 컨센서스 리비전)를 검색·확인한다. '구조 전망'(공급 사이클, 수년)과 '현재 delta'(스팟 방향, 주·월)는 별도 축으로 분리 표기하고, 구조 프레임만으로 단정하지 않는다. 두 축이 상충하면 상충 사실 자체를 명시한다.
- **수치 최신성**: 노출의 분자(선대·캐파·점포수 등)는 M&A·연결범위 변경으로 급변한다. 셀사이드 수치를 쓰기 전 최신 공시 원문과 대조하고, 6개월 이상 지난 수치는 기준일을 명기한다.

## 12. 태스크 완료 후 스킬 피드백 루프
- 태스크의 최종 산출물을 전달한 직후(매 turn이 아니라 태스크 단위 1회), 이번 실행에서 사용한 스킬에 반영할 개선점이 있는지 검토한다.
- 검토 대상: 이번 실행에서 쓰이지 않았거나 방해가 된 규칙(삭제 후보 — 추가 제안보다 먼저 적는다), 새로 확인된 소스·URL·기술적 우회법, 반복된 실패 패턴, 사용자가 수동으로 고친 부분. 새 규칙 제안은 같은 실패가 두 번째일 때만 한다(에이전트는 규칙을 지우는 것보다 훨씬 자주 추가한다 — Anthropic 2026-12-09 연구).
- 스킬 수정은 SSOT repo(`rootnglobal/claude-skills-2`)에서만 한다. 설치된 플러그인 사본·업로드본은 고치지 않는다.
- 업무 데스크톱 Claude Code: master 직접 push(CLAUDE.md 검증 절차).
- 그 밖의 세션(클라우드·모바일·Cowork)에서 repo push 권한을 얻을 수 있으면: `claude/<주제>` 브랜치 → master 대상 PR. master 직접 push 금지(pre-commit 훅의 내부 식별자 검사가 데스크톱에만 있고 pr-check가 그 역할을 대신함), 병합은 업무 데스크톱 Claude Code가 pr-check 통과·충돌 없음·미해결 리뷰 없음을 확인한 뒤 한다(사용자 결정 2026-12-21). 커밋 전 `git config core.hooksPath .githooks`, check_skills·CLAUDE.md 식별자 grep 통과, 지시된 부분만 수정·version·CHANGELOG는 skill-authoring 규칙대로.
- push 권한을 얻을 수 없는 세션은 수정 지시 txt를 Drive `Skill/` 폴더에 남긴다(무엇을·왜·어느 섹션). 데스크톱 세션이 모아서 일괄 처리한다.
- 개선점이 없으면 "스킬 업데이트 없음" 한 줄로 종료한다.

## 13. 대용량 Drive 파일 처리 (커넥터 응답 폭증 대응)
- **토큰 초과로 파일 저장된 응답은 재시도 금지.** `read_file_content`/`search_files` 결과가 커서 파일로 떨어지면, 같은 호출을 다시 하지 말고 bash `python3`로 그 JSON의 `fileContent`(또는 결과 배열)를 슬라이스해 청크 단위로 읽는다. 예: `python3 -c "import json; d=json.load(open(P)); print(d['fileContent'][A:B])"`.
- **폴더구조·title 탐색은 `search_files`에 `excludeContentSnippets:true`.** 콘텐츠 스니펫이 응답을 폭증시켜 토큰 초과를 유발한다. 스니펫은 본문 검색(fullText)이 목적일 때만 켠다.
- **docx는 .docx 원형을 유지해 올린다**: `base64Content` + `contentMimeType`=`application/vnd.openxmlformats-officedocument.wordprocessingml.document` + `disableConversionToGoogleType:true`. (생략하면 Google Docs로 변환돼 서식이 깨진다.) 업로드 후 §4대로 id·수정시각·용량 3점 검증.
- **soffice로 렌더한 미리보기 이미지는 Windows outputs 경로로 Read한다.** `/sessions/...`(기기 마운트) 경로는 Read 툴로 못 읽으므로, device로 commit된 사용자 디스크 outputs 경로를 지정해 읽는다.

## 14. 반복 작업은 코드로, 세션에는 요약만
- 같은 절차를 2회 이상 반복하거나 결과 데이터가 큰 작업(다운로드·파싱·엑셀 빌드·업로드 검증, 전수 스캔, Drive·Sheets 대량 읽기)은 MCP·도구 결과를 컨텍스트로 흘리지 않고 스크립트로 처리해 요약만 읽는다. 1회성·소량 조회는 MCP 그대로.
- 스킬마다 매번 새로 짜는 코드는 `skills/<name>/scripts/` 실행 파일로 고정하고, SKILL.md에는 언제·어떤 인자로 실행하고 출력의 어느 필드를 읽는지만 둔다.
- 출력 규약: stdout은 요약 JSON 1줄(`ok`·건수·실패 항목·산출 파일 경로), 원데이터는 파일로. `_ops/` 트래커와 같다.
- Chrome 수집: 로그인 탭에서 쓰는 DOM 탐색·다운로드 JS는 `scripts/<site>_snippet.js`로 두고 `javascript_tool`로 그대로 실행한다. 사이트 구조가 바뀌어 실패할 때만 탐색으로 전환하고, 새로 통한 snippet은 §12 경로(데스크톱이면 커밋, 다른 세션이면 `claude/` 브랜치 PR, push 불가면 Skill 폴더 지시 txt)로 남긴다.
- 일본 재무·대주주·대량보유: EDINET DB(무료 100 req/일, 질문 1건에 6~10 req). 대화형 개별 종목은 MCP `edinetdb`(경량 `/mcp/lite`), 전수 스캔은 REST(`X-API-Key`, 'RootN API Keys' 시트 `EDINETDB_API_KEY`) 또는 EDINET API v2(§9). 제3자 가공 데이터라 판정에 쓰는 핵심 숫자는 EDINET API v2 원천과 대조하고, 한도에 걸리면 EDINET API v2로 넘어간다.
