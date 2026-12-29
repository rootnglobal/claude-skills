# capiq-paths.md — CapIQ 실측 경로·동작·entitlement·커버리지

> 파일럿: 1차 2026-07-22 KST (bbg PC), 2차 2026-07-22 KST (메인 PC).
> Claude in Chrome(Browser 1)으로 조작. 아래는 2차 세션 갱신 반영본.

## 0. 환경 / 로그인
- URL capitaliq.spglobal.com → /web/client?auth=inherit 세션 상속 로그인(Chrome 기 로그인 전제, 별도 입력 없음).
- 제품: S&P Capital IQ Pro. 계정 표시명 = 리서처 본인 계정(실명은 문서에 쓰지 않음).
- **다운로드 위치(메인 PC)**: `C:\Users\user\Desktop\Claude (drive 연동)\다운로드`.
  Chrome이 OS 저장창 없이 이 폴더로 스트리밍 저장. device bridge로 컨테이너 마운트(`mnt/다운로드`).
- 쿠키 배너: "모두 거부"(ref로 클릭).

### ★ 렌더러 대응 — 핵심 우회법(2차 신규 확정)
- CIQ Pro SPA가 무거워 **CDP 스크린샷(Page.captureScreenshot)이 30초 타임아웃으로 거의 항상 실패**.
  프리즈 시 섹션 URL 재navigate로 리셋해도 스크린샷은 계속 실패할 수 있음.
- **해결: 스크린샷 대신 `read_page`(접근성 트리)를 1차 도구로 사용.** transcript 표·estimates 필터·
  버튼이 모두 ref로 잡힘 → `computer left_click {ref}` 로 조작. iframe 표도 read_page엔 노출됨
  (get_page_text/find는 여전히 iframe 표 텍스트 약함, read_page는 OK).
- **다운로드 성공 검증도 스크린샷 불필요**: `device_bash`로 `ls mnt/다운로드/ | grep -i <종목>` (또는 `ls -lat | head`).
  device_list_dir 전량 덤프보다 device_bash grep이 토큰 효율 높음.
- 다운로드는 한 건씩(클릭 → 10~12초 대기(§2) → 폴더 grep 확인 → 다음). 배치 금지.
- `device_bash`가 'Workspace unavailable'이면 CIQ 자동 파일명(§2)을 추정해 `device_stage_files`로 존재만 확인한다(`device_list_dir` 전체 덤프는 수백 건이라 비효율). Detailed Estimates export 파일명은 추정에 실패했다 → 패턴 확인 필요(2026-11-20).
- capitaliq 도메인 `javascript_tool` 허용 여부는 세션마다 다르다 → 1회 시도 후 판단. 2026-11-20(JT 2914)은 'Permission denied'(스크린샷은 정상) → JS 스크랩 경로(Estimate Highlights·Ownership 등) 불가, 스크린샷 판독으로 대체하고 신뢰도 '반'으로 표기. 2026-11-27(SWCC 5805·Yamaichi 6941)은 정상 동작.

## 1. 검색 → tearsheet / MI KEY
- **상단 Search는 자동화 입력 불가**(§9 참조). MI KEY는 Drive 시트 `capiq_mikey_registry` 캐시로 해석(조회·append 방법은 `references/capiq-mikey-registry.md`) —
  미스면 사용자가 CapIQ URL(`id=`) 1회 제공 → 캐시 append(이후 입력 0).
- tearsheet /company/profile?id=<MI_KEY>.
  (캐시 SSOT = Drive `_config/capiq_mikey_registry` 시트.)
- 좌측 페이지 메뉴가 직접 URL 링크로 노출(read_page): transcripts / detailedEstimates(ID 대문자) / profile / investmentresearch.

## 2. Transcripts(2년) — 동작 재확정
- URL /web/client#company/transcripts?id=<MI_KEY>. 기본 필터 Date Range=Last 2 Years, Type=All(그대로 OK).
- **각 이벤트 행에 최대 6개 제공자 버전**(2차 신규 확정):
  S&P Global: ENG / ENG-TRANSL / JPN, SCRIPTS Asia: JPN / ENG-TRANSL / ENG. 각 PDF/WORD/MP3.
  - `read_page filter=interactive`는 행 요약만(SCRIPTS Asia JPN+ENG-TRANSL 정도) → **해당 gridcell ref를
    `read_page ref_id=<cell> filter=all`로 읽으면 6버전 라벨이 모두 보임.** 원하는 라벨의 WORD ref 클릭.
  - 어닝콜 표준: **SCRIPTS Asia: ENG-TRANSL WORD**(기존 업로드분과 일관). 스페셜콜은 ENG 단일본 WORD.
- 2026-11-20 실측(JT 2914): 화면에 보이는 버전은 S&P Global: ENG / SCRIPTS Asia: JPN / SCRIPTS Asia: ENG 3개. `read_page`에 보이는 ENG-TRANSL 링크는 숨김 요소라 클릭해도 다운로드되지 않는다 → **영어로 진행하는 콜(대형주)은 'S&P Global: ENG WORD'를 표준**으로 한다(ENG-TRANSL은 보일 때만).
- 'Include Future Events'가 기본으로 켜져 있어 미래 이벤트 행이 상단에 온다(무시).
- '첫 클릭 무시'로 보였던 건(11/19 콜 1회차 미생성) 실제로는 다운로드 지연(약 10초)이었다(2026-11-27 SWCC 재확인). 6초 만에 확인하고 재클릭하면 '(1)' 중복 파일이 생긴다 → 클릭 후 10~12초 대기 후 폴더 확인, 그래도 없을 때만 1회 재클릭.
- 2026-11-27 실측(SWCC 5805): SCRIPTS Asia ENG-TRANSL WORD 6건은 gridcell ref+19 위치 규칙이 전 행 동일. 배치 클릭에서 1건(2026-06-12 Investor Day) 누락 → 단독 재클릭으로 확보.
- 2026-11-27 실측(ARE Holdings 5857, 일본 중소형): 화면에 SCRIPTS Asia JPN/ENG만 보이고 S&P Global 버전은 숨김.
- 2026-12 실측(2782, 일본 중소형): 행마다 'SCRIPTS Asia: JPN PDF/WORD/MP3' + 'SCRIPTS Asia: ENG-TRANSL PDF/WORD'만 보인다. `find`로 잡히는 같은 행의 WORD 2개 중 첫째 = JPN, 둘째 = ENG-TRANSL. 클릭 후 약 10초에 다운로드 완료(5건 모두 1회 성공).
  - 3064(대형주, 2026-12)도 행마다 6버전 라벨이 있지만 보이는 링크는 이 두 개였고 순서 규칙도 같았다 → 대형주라도 실제로 보이는 링크로 버전을 고른다. 8건 배치 클릭 중 1건 누락 → 단독 재클릭으로 확보.
- **'Transcript & Audio' 열이 빈 종목**(2026-12 실측, 일본 대형 소매 1사): 행은 보이지만 버전 링크(S&P Global / SCRIPTS Asia PDF·WORD·MP3)가 전부 숨김(`offsetParent` null)이고, JS click 후 10초 대기해도 파일이 생기지 않았다 → 이 열이 비어 있으면 entitlement 밖 또는 미제공으로 보고 1회만 시도한 뒤 '미확보(버전 링크 숨김)'로 기록하고 다음 항목으로 간다. 이 경우 이벤트 제목 링크(`docviewer?mid=`)는 transcript가 아니라 Investor Presentation 슬라이드다.
- WORD 링크는 href 없는 JS 이벤트라 파일이 PC Chrome 다운로드 폴더로만 간다 → 다운로드 검증에 그 폴더 접근이 필요하다. 폴더 미연결 클라우드 세션이면 목록만 산출하고 다운로드는 보류·실패 항목으로 보고(5857, SWCC 6건).
- **transcript 문서번호(mid)**: Transcripts 표의 행 innerHTML에 `AddToDocs~<mid>;6~<mid>;6~<mid>;5` 형태가 있다. 앞의 둘(`;6`)이 일문·영문 transcript, 셋째(`;5`)가 발표자료다. 일문·영문 순서는 행마다 달라 받은 뒤 본문 언어로 판별한다. 이 mid로 docviewer 텍스트를 받는다(SKILL.md §2-2의 5, 2026-12-23).
- 스페셜 콜 파일명 예: `<Company>_Shareholder or Analyst Call_<YYYY-MM-DD>_English.docx`.
- 다운로드 파일명(CIQ 자동): `<Company>_<EventType>_<YYYY-MM-DD>_<Language>.docx`
  (ENG-TRANSL·ENG → `_English.docx`, JPN → `_Japanese.docx`).
  ※ 같은 표시일 이벤트라도 소스 기준일로 파일명이 갈릴 수 있음
    (예: Sansan 스페셜콜 표시 2025-10-30 2건 → 파일명 `2025-10-30` / `2025-10-29`, 충돌 없음).

### 2차 수집 실적
- Kioxia 285A 어닝콜 2025-05-15 ENG-TRANSL WORD 재수집 성공: 243,993 B (1차 미생성분 복구).
  (기존 IR/transcripts에 5건 이미 존재·중복 없음: Investor Day 2026-06-02, EC 2026-05-15/02-12/2025-11-13/08-08.)
- Sansan 4443 transcript 전건(7): 어닝콜 ENG-TRANSL WORD 5건(2026-07-14 365KB, 2026-04-10 352KB,
  2026-01-15 360KB, 2025-10-10 145KB, 2025-07-15 399KB) + 스페셜콜 ENG WORD 2건
  (2025-10-30 136KB, 2025-10-29 128KB). 중소형인데 영문번역 커버 양호(설계 '중소형 공백' 재확인·해소).

## 3. 셀사이드(Investment & Market Research) — 미변경(1차 기록 유효)
- URL /company/investmentresearch?id=<MI_KEY>&type=1. 기본 Date Range=Last 30 Days → Filters에서 Last 2 Years → Apply.
- 행 클릭=REPORT DETAILS 모달(다운로드 아님). Wright 등 "Synopsis View only"=전문 미권한.
- Kioxia entitlement: Quant IP, Wright, S&P Global Ratings, Third Bridge, Aequitas (전통 증권사 주식리서치 원문 없음).
- 2차에서는 미착수(우선순위/시간). 전문 권한 문서만 문서별 모달 확인 후 다운로드.

## 4. Estimates — Detailed Estimates export(2026 한정) + Estimate Highlights(forward 해법)
- URL /company/detailedEstimates?ID=<MI_KEY> (**ID 대문자**). 하위: Estimate Highlights/Consensus/Detailed/
  Recent Changes/Guidance/Surprise/Trends/Revisions.
- **Export 동작 확정(2차, 렌더러 안정 시 성공)**: 우상단 `Export` 버튼 → `Export to Excel as Data`. 실패 사례: 4901(2026-12) 1회 클릭에 파일 미생성, 6145(2026-12) leaf 텍스트 'Export' 클릭 후 'Export to Excel as Data' 항목 미검출(NO_ITEM), 3064(2026-12) 파일 대신 JS 경고창 "Please disable your pop-up blocker and try again"이 뜨고 탭이 멈춤(Return으로 닫음).
  - 팝업 차단이 원인으로 보인다(4901 미생성도 같은 원인 추정) → 사용자 Chrome 설정에서 capitaliq.spglobal.com 팝업을 허용해 둔다. 자동화는 export를 1회만 시도하고, 실패하면 화면 덤프(§9 일괄 덤프)와 consensusEstimates 스크랩으로 넘어간다 — export는 보조, 덤프가 1차.
  - 기본 Period Range는 종목·시점에 따라 다르다: 6145(2026-12)는 기본 화면이 FY+0~+2(2027~2029)까지 노출됐다. 아래 '2026 고정'은 export 파일 기준이다.
  다운로드 파일명 `SPGlobal_<CompanyName(일문 포함)>_DetailedEstimates_<DD-Mon-YYYY>.xlsx` (~19–31KB).
  ※ 파일명에 일본어 회사명 포함 → **업로드 시 ASCII로 개명** 필요.
- 표 구성: Consensus Estimates(Mean/Median/High/Low/StdDev/#Est/Actual, 회계·통화) + Broker Estimates(브로커별).
  Kioxia 브로커 Arete/China Renaissance/Daiwa/Morningstar(+Not Entitled**), IFRS.
  Sansan 브로커 Ichiyoshi/Tokai Tokyo(+Not Entitled**), Japanese GAAP.
- **★ 미해결: Period Range 향후연도 확장이 export에 반영 안 됨.**
  From/To 연도는 커스텀 위젯 `select.snl-listbox-multi`(id `section_1_control_28`/`_29`).
  - `form_input`으로 <select>.value=2029 설정돼도(“previous 2026→2029” 응답) Apply/Export는 무시하고 **2026-2026으로 리셋**.
  - 오버레이 옵션 클릭도 <select>.value 미변경. 결과 export는 현재/직전 회계연도(FY2026) 상세만 담고
    forward FY2027–2029 컬럼이 통째로 없음(브로커별 200행 모두 2026 기준).
  - **정밀 확정(3차 시도)**: JS로 `<select>` value에 native setter+`change` 이벤트 주입 → **Apply 시 라이브 표는
    forward(FQ1 2027·FY2027)까지 넓어짐**. 그러나 **Export는 여전히 2026-2026을 서버에서 받아** 무시(파일 byte 동일).
    즉 export는 커스텀 위젯의 커밋 상태를 읽고, 자동화로는 그 커밋을 못 바꿈. → **Detailed Estimates export로 forward 확장 불가.**
- **forward 컨센서스 1차 = `consensusEstimates` 스크랩**(2026-12 갱신, 수집법 §9): 이 페이지는 회계기준 필터가 'Primary Accounting Standard' 기본이라 US GAAP·IFRS 종목도 FY+1~+3(매출·EBIT·순익·EPS·DPS·FCF·Capex·ROE)이 정상 표시된다(검증 사례 4901, US GAAP). 아래 Estimate Highlights는 TP 블록 수집용으로 쓴다.
- **`Estimate Highlights` 하위탭(TP 블록용)**(URL /company/estimateHighlights?ID=<MI_KEY>):
  이 페이지는 **FY+1~FY+3(예: FY2027/2028/2029)을 기본 노출**(Target Price 블록 + EPS-by-FY + Multiples NTM/차년FY).
  - 단 **이 페이지의 `Export to Excel as Data`는 파일 미생성**(2회). + 렌더러 프리즈 잦고 find/read가
    "page still loading"으로 막힘(지속 폴링) → **JS가 유일하게 동작**.
  - **채택 방법 = JS 스크랩**: `document.body.innerText`(‘Target Price’ 이후 슬라이스) 또는 `table tr` 순회로
    표를 긁어 컨테이너에서 xlsx 생성(신뢰도=화면 스크랩/반). 2차 실적: A사 EPS FY27~FY29,
    TP mean·추정 인원; B사 TP mean·추정 인원·레이팅·LT growth + Multiples(NTM/2027FY) 확보,
    단 B사 EPS 표는 "No data matches your settings"로 미표시(통화/설정 이슈, 추후 설정 조정 필요).
  - 회계기준 필터 기본값이 Japanese GAAP이라 IFRS 종목은 EPS 표가 'No data'(2026-11-27 ARE Holdings 5857). B사(IFRS)도 같은 원인으로 추정, US GAAP도 EPS·Multiples 표가 'No data'(4901). 필터를 바꾸는 절차는 미확인 → forward는 consensusEstimates로 받는다.
- **통화 전환(수집 전 1회)**: Estimates 계열은 기본 USD로 열린다. detailedEstimates에서 옵션에 'Reported Currency'가 있는
  select(2026-11-27 6941은 id `section_1_control_22`, id는 바뀔 수 있어 옵션 텍스트로 찾는다)에 selectedIndex=0 + `change` 이벤트 →
  Apply 버튼(id `Apply_section_1_control_21`) click. 이후 consensusEstimates·estimateHighlights도 REPORTED CURRENCY 유지(세션 지속).
  - Detailed Estimates export(2026 브로커별 상세)와 Estimate Highlights 스크랩(forward)은 **상보적** — 둘 다 보관.

## 5. 컨테이너/로컬 → Google Drive 업로드 — ★해결(방법 확정)
- **함정**: Chrome 기본 다운로드 폴더 `...\Claude (drive 연동)\다운로드`는 리서치 계정
  Drive로 **싱크되지 않음**(새/기존 파일 모두 title 검색 불검출; 타 계정 싱크 또는 미러 대상 아님 추정).
  연결 폴더에 `drive_uploader.py`/`credentials.json`/`token.json` 없어 방법 D도 즉시 불가.
- **해결(2차 확정)**: 실제 Drive for Desktop 미러 = `C:\Users\user\Desktop\Drive` (device mount `mnt/Drive`).
  이 폴더에 넣은 파일은 **~30초 내** 리서치 계정 Drive에 반영(title 검색 검출, size 일치 확인).
- **표준 업로드 절차(무-base64, create_file 금지 준수)**:
  1) CIQ 다운로드분을 `device_bash`로 `mnt/Drive/_capiq_intake_<date>/`에 `cp`
     (xlsx는 일본어 파일명 → **ASCII로 개명**해서 cp: `Kioxia_285A_capiq_DetailedEstimates_YYYYMMDD.xlsx` 등).
  2) ~30초 대기 후 Google Drive MCP `search_files title=`로 각 파일 fileId 확보(싱크 반영 검증 = 업로드 검증).
  3) `copy_file(fileId, parentId=캐논폴더, **title=원하는 이름**)`로 캐논 위치에 배치.
     ★ **title 반드시 지정** — 생략 시 "Copy of ..." 접두사가 붙어 기존 clean 파일과 불일치·중복 유발.
  4) intake 원본은 아카이브로 두거나 사용자 확인 후 정리.
- **클라우드 세션(device_bash 없음)**: `device_request_folder_access`로 `C:\Users\user\Desktop\Drive` 연결 → `device_commit_files`
  (/mnt/user-data/outputs → `_<종목>_intake_<yymmdd>\`) → 위 2)~3)과 같다. 폴더 접근 요청이 auto mode 분류기에 1회 거부되면
  사용자가 채팅으로 허용 의사를 밝힌 뒤 재요청한다(승인 조건·실측은 `_shared/collect-upload.md` §9). 2026-11-27 SWCC: 20건·약 135MB 1회 호출, 전건 용량 일치.
  다운로드 폴더와 미러를 둘 다 연결했으면 `device_bash`로 다운로드분을 `_<종목>_intake_<yymmdd>\`에 `cp`한 뒤 위 2)~3)과 같다(2026-12 2914: 16건 용량 일치).
- **캐논 folderId 확보(문서에 ID 직접 기재 금지)**:
  - `Investment Research` 루트 = Drive `Investment Research/_config/drive_folders.txt`의 `investment_research` 값.
    파일·키가 없으면 `search_files`로 title `Investment Research` 폴더를 찾는다.
  - 종목·하위 폴더(`[종목명 (티커)]/IR/transcripts`, `리서치/consensus`, `리서치/Sell-side` 등)는 런타임에
    `search_files`(title + `parentId`)로 한 단계씩 조회하고, 없으면 common-rules 폴더 규칙대로 신설한다.
  - 2차 실측 때 확정·신설한 예: Kioxia (285A) → IR/transcripts, 리서치/consensus · Sansan → IR/transcripts, 리서치/consensus, Sell-side.

## 6. 셀사이드(Investment & Market Research) — 목록·원문 다운로드
- URL /company/investmentresearch?id=<MI_KEY>&type=1. Date Range 기본이 Last 2 Years로 잡혀 있기도 함(확인).
- 목록은 JS `table tr` 순회로 안정적으로 스크랩 가능(read_page는 파일명 라벨 약함).
- **페이징**: 기본 50행/페이지. 그리드 id 앞부분은 세션마다 `irGrid_i1`·`irGrid_i3` 등으로 바뀐다 → id 끝부분으로 찾는다.
  (a) 페이지 크기 select `[id$="_grid_table_page_size_selector"]`(5~100)에 value=100 + `change` 이벤트, 또는
  (b) `document.querySelector('[id$="_grid_table_next_page"]').click()`(그리드 안 '2' 등 페이지 링크 click도 가능) → 4~6초 대기 후 재스크랩으로 전 페이지 순회.
  실측(2026-11-27): ARE Holdings 5857 158건 = 100행 2페이지, SWCC 5805 2년 153건 = 50행 4페이지.
- **퀀트·자동 발행처 필터**: 정규식 `/Jefferson|Wright|SADIF|Plunkett/`로 걸러 실질 리서치만 인벤토리화. Smart Insider는 별도 표기.
- 목록 부재 ≠ 미발간: Daiwa Securities는 broker estimates에는 나오지만 리서치 목록에는 없었다(2026-11-27 Yamaichi 6941).
- **mid 확보**: docviewer mid는 헤드라인 셀(`cells[6]`)의 `<a class="detailsPage clickHandler" target="_blank">` href(`…/docviewer?mid=<숫자>&searchWithin…`)에 있다. 같은 행의 다른 `<a>`(contributor·company)는 `#company/profile` 링크다. 페이지 안에서 `/mid=(\d+)/`로 숫자만 뽑아 반환한다(href가 인코딩돼 있으면 행 HTML에서 `/mid[^0-9]{1,6}(\d{6,})/`). Third Bridge 행은 mid가 없다(원문 권한 밖 추정). 검증 사례(2026-12) 4901.
- **건별 구매 문서**: 제목 앵커 class에 `singleDocPurchase`가 있는 행은 건별 구매 대상이다 → 클릭·구매하지 않고 제목·날짜·페이지만 '미확보(건별 구매)'로 기록한다. 같은 발행처(S&P Global Ratings·Quant IP 등)라도 종목에 따라 원문 O일 수 있어 행마다 class로 판별한다(2914는 구매 대상, 4901은 원문 O).
- 행 클릭·행의 `pdf` 링크 = Report Details 모달(다운로드 아님), 체크박스 선택도 자동화로 등록되지 않는다 → 원문은 아래 docviewer 경로로 받는다. Wright 등은 Synopsis-only.
- **docviewer 원문 다운로드(표준, 기존 '자동 원문 다운로드 불가' 대체)**:
  1. URL은 SPA 해시 경로(`#docviewer?mid=`, 직접 이동하면 오류 페이지)가 아니라 `https://www.capitaliq.spglobal.com/apisv3/spg-webplatform-core/docviewer?mid=<mid>`다. 헤드라인 링크를 클릭해도 같은 URL(`&amrSearch=1`)이 새 탭으로 열린다.
  2. 문서마다 `browser_batch` 한 묶음: 이동 → 8초 대기 → 아래 3의 클릭 스크립트. 한 batch에 5~7건(6145는 6건씩). 이동은 목록 스크랩 때 mid 배열을 localStorage에 저장해 두고, 문서마다 `javascript_tool`에서 `setTimeout(()=>location.href='.../docviewer?mid='+mid,100)`으로 한다 — URL을 JS 반환값에 넣지 않으므로 BLOCKED(§8)를 피한다.
  3. 클릭 스크립트: 상단 버튼은 `[role=dialog]` 밖의 보이는 버튼 중 innerText `/^(Download|다운로드)/i` → click → 모달(`[role=dialog]`)에 파일 크기 텍스트(`/\d[\d.]*\s?[kM]/`)가 나타날 때까지 500ms 간격 폴링(최대 10초) → 1.5초 대기 → 모달 안 보이는 버튼 중 `/^(DOWNLOAD|다운로드)/i` click → 모달이 닫혔는지 폴링(최대 6초), 안 닫히면 1회 재클릭 → 5초 대기.
     - 모달이 뜬 직후 바로 click하면 무시된다(JS는 성공 반환, 파일 미생성 — 6145 7건 연속). 버튼 렌더까지 2~10초 걸리는 것도 같은 이유로 고정 대기 대신 폴링한다(2.5초 고정 대기는 4901에서는 됐고 2914에서는 실패).
     - 모달 버튼을 dialog 안으로 한정하지 않고 `/i`만 붙이면 상단 'Download' 버튼이 다시 잡혀 'ok'를 반환하지만 파일이 생기지 않는다(141A 1건, 모달 열린 채 남음).
     - JS로 못 찾으면 `read_page`/`find` ref 클릭, 그래도 안 되면 좌표 클릭(1568x744 뷰포트 기준 모달 우하단 파란 버튼 EN (926,440) / KO (952,440), 141A 6건 성공 — 뷰포트가 다르면 쓰지 않는다).
  4. UI 언어는 같은 세션에서도 문서마다 영어/한국어로 바뀐다(141A). EN = 상단 'Download' → 모달 'DOWNLOAD', KO = 둘 다 '다운로드'. Chrome 자동번역 상태에서는 'DOWNLOAD  다운로드' 병기 또는 '다운로드'만 표시된다 → 3의 앞부분 정규식이 모두 맞춘다.
     - 성공 판정은 JS 반환값이 아니라 다운로드 폴더의 새 파일로만 한다: `device_bash`로 `find -newer <기준파일>`(또는 `-mmin -2`) + 파일 앞 5바이트 `%PDF-` 확인. 보통 약 5초 안에 저장된다.
  5. 저장 파일명(CIQ 자동): `<Broker> Research Division_<제목 또는 社名 (코드)>_<DD_Mon_YYYY>.pdf`(141A, 일본어 제목 포함) → 업로드 시 ASCII로 개명.
  6. 저장분은 PC 다운로드 폴더에만 생긴다(9147: 8분 내 Drive 검색에 안 잡힘) → 클라우드 세션은 폴더 연결(SKILL.md §0-4) 없이는 다운로드 검증이 불가하다.
  - 검증 사례(2026-12): 4901 21건 전량, 2914 6건 연속, 일본 대형 소매 1사 2건(ref 클릭) 성공. 6145는 3의 대기·재클릭 절차로 바꾼 뒤 18건 전량 1회 성공.
  - 본문 텍스트만 필요하거나 폴더를 연결하지 못했으면 docviewer에서 `get_page_text`로 본문 전체를 추출해 텍스트로 보관한다(출처에 'docviewer 텍스트' 표기). `javascript_tool`로 iframe `contentDocument.innerText`도 읽히지만(약 1.1만 자) 반환이 1,500자에서 잘린다.
  - href가 필요하면 `window` 변수나 localStorage에 두고 페이지 안에서만 쓴다. JS 반환값에 href·쿼리스트링을 넣으면 BLOCKED(§8).
- entitlement 기록:
  - 9147: 원문 O = Tokai Tokyo·Daiwa(short)·R&I·SADIF·Trucost·Quant IP / Not Entitled = JPM·Mizuho·MS·Nomura·SMBC·GS·CLSA.
  - 4901: 원문 O = Tokai Tokyo(16건)·Marusan(5건)·R&I·S&P Ratings·SADIF·Quant IP·Trucost / 레이팅만 = Daiwa·Okasan / Not Entitled = BofA·Citi·CLSA·JPM·Jefferies·Bernstein·GS·Nomura·Mizuho·MS·SMBC·UBS.
  - 141A: 원문 O = Daiwa(EN·JA 월차/실적 노트)·Marusan(銘柄レポート) / BofA는 CapIQ 목록에 없음(다른 경로로 수집한 리포트는 있음).
  - 6145: 목록 = Daiwa 15·Ichiyoshi 13·Tokai Tokyo 3건. Ichiyoshi Research Institute는 건별 구매(`singleDocPurchase`)인 경우가 많다 → 목록·페이지 수만 기록.
- **커버리지 실측**: Kioxia = 전통 증권사 equity 리서치 **없음**(Quant IP 월간 특허·Wright·S&P Ratings 신용·
  Third Bridge 전문가네트워크·Aequitas placement·Smart Insider만). Sansan = **실제 equity 리서치 있음**
  (Ichiyoshi Research/Hiroshi Naya 英日, Tokai Tokyo Intelligence Lab; 총 86건). → 목록 인벤토리 md로 대체 산출.

## 7. Drive 삭제/정리 — 도구 한계(중요)
- **Google Drive MCP에 삭제/휴지통/이동/이름변경 API 없음**(copy_file·create_file·search만).
- **device_bash는 마운트 파일 rm 불가**, mv도 다른 마운트로 옮기면 원본 remove 단계에서 "Operation not permitted".
  → 컨테이너/브리지로는 Drive·미러 파일 **삭제 불가**.
- 결론: 중복/오생성 파일 삭제는 **Drive 웹 UI(브라우저)만** 가능(단 CIQ 아닌 Drive라도 가상화 리스트·줌으로 오삭제 위험).
  안전책: 애초에 copy_file에 title 지정해 "Copy of" 중복을 만들지 말 것(§5). 생기면 사용자에게 수동 휴지통 목록으로 인계.

## 8. 함정 요약
- 스크린샷 신뢰 금지 → read_page/ device_bash 검증. Estimate Highlights 등 폴링 페이지는 JS만 동작.
- Detailed Estimates export는 forward 확장 불가 → forward는 consensusEstimates JS 스크랩(§4·§9).
- Chrome 기본 다운로드폴더 ≠ Drive 미러(§5). 실제 미러 `C:\Users\user\Desktop\Drive` 사용.
- `copy_file`는 title 미지정 시 "Copy of" 접두사 → 반드시 title 지정(§5). 삭제 도구 없음(§7).
- 프리즈 시 섹션 URL 재navigate.
- `Desktop\Drive` 미러에 `cp`한 파일은 수십 초 뒤 nlink=2(하드링크)가 되어 `device_stage_files`가 'file is hardlinked'로 거부한다 → 컨테이너로 가져올 파일(텍스트 변환본 등)은 미러가 아니라 다운로드 폴더에 python으로 새로 써서 스테이징한다(2026-12, `_shared/collect-upload.md` §9).
- `javascript_tool` 반환은 약 1,500자에서 잘린다. 반환값에 쿼리스트링 포함 URL(`location.href`·링크 href·`docviewer?mid=` 등)이나 'n=' 같은 문자열이
  들어가면 결과 전체가 `[BLOCKED: Cookie/query string data]`로 막힌다 → 짧은 필드의 JSON 배열로 나눠 반환하고 URL은 반환하지 않는다(2026-11-27 5857·5805).

## 9. 신규 수집 섹션 — route·방법 (3차 실측, Kioxia·Sansan)
- **섹션 맵**(좌측 네비): Profile(Corporate Profile·Stock·Corporate Structure·Officers·Analyst Coverage·
  Compensation·Advisers·Products & Services·Competitors·Valuation/Peer Comps) · Financials · Estimates ·
  Investment & Market Research · News/Events/Filings · Transactions · Business Relationships & Supply Chain ·
  Investments · Sustainability · Ownership · Corporate Issuance · Report Builder.
- **route 규칙**: Profile 계열은 `<a href>`로 노출(id 소문자), 그 외 그룹은 라우터 onClick(href 없음) →
  네비로 route 추출 안 됨, 직접 URL 필요. `#company/<route>?ID=`(대문자) 또는 `?id=`(소문자) 혼용.
- **확정 route**: profile(id) · estimateHighlights(ID) · detailedEstimates(ID) · transcripts(id) ·
  investmentresearch(id,&type=1) · peerAnalyticsMain(id) · PublicOwnershipDetailed(ID) ·
  PublicOwnershipSummaryHistory/OwnershipSummary/OwnershipHistory · corporateStructure(Id) · analystCoverage(ID) ·
  products · competitors · incomeStatement(ID)=**CreditStats Direct** · corporateCompensation(Id) ·
  consensusEstimates(ID) · guidance(ID) · keyDevelopments (2026-11-27 Yamaichi 6941).
- **★ CapIQ export 신뢰도(실측)**: Detailed Estimates=파일 O(팝업 허용 시, 실패 사례 §4). **Estimate Highlights·Peer Comps="Export to Excel as Data"
  클릭해도 브라우저 다운로드 X**(서버 큐 추정). → 신규 섹션은 **JS 스크랩** 우선.
- **Ownership Detailed 수집법(✓검증)**: `PublicOwnershipDetailed?ID=`. 데이터가 실제 `<table>`.
  프로즌(이름) 테이블 index 1 + 스크롤(지표) 테이블 index 4를 **row index로 조인**(헤더는 tables[3], 페이지당 25행; 2026-11-27 6941 재확인).
  지표 컬럼 순서: [0]shares [1]%O/S [2]MktValue($M) [3]Chg(shares) [4]Chg% [5]FilingDate ... [14]Country [15]Style [17]HolderType.
  → 컨테이너서 xlsx. A사 실측: 창업자·액티비스트·글로벌 운용사·VC/PE·패시브 보유자가 지분율과 함께 정상 수집됨.
  - %O/S는 자사주를 뺀 발행주식 기준이라 대량보유보고서 비율보다 높게 나온다(자사주 비중이 큰 실측 A사에서 차이 확인, 2026-12) → 표기할 때 기준(CapIQ %O/S, 자사주 제외)을 적는다.
- **Estimate Highlights 수집법(✓검증, §4)**: innerText('Target Price' 이후 슬라이스) 스크랩 → TP 블록(Japanese GAAP 종목은 EPS FY+1~+3도). 웹 화면의 목표주가는 오래된 값일 수 있어 Bloomberg ANR이 있으면 날짜를 대조한다(2026-12-23). forward 실적 1차는 아래 consensusEstimates.
- **consensusEstimates 수집법(✓6941·4901, forward 1차 §4)**: `table tr`에 행 라벨이 없다 → innerText의 라벨 순서(Per Share: EPS/DPS/BVPS/CFPS/Shares,
  Company: Revenue~ROA 18개)와 행 index로 조인. 2026-12 2782는 tables[6] = 라벨(19행), tables[9] = 값(FY+0~+2·분기 포함)을 행 index로 조인해 정상 — 표 index는 바뀔 수 있어 라벨 행 수로 확인한다. 통화는 §4 통화 전환 후 수집.
  - 기간은 사용자 저장값으로 열린다: 3064(2026-12)는 2027~2029로 열려 FY2026 연간 컨센 행이 빠졌다 → 수집 전에 기간 select를 먼저 바꾸거나, FY0는 estimateHighlights의 EPS-by-year 표(연도별 A/E)로 보완한다.
- **표 데이터 회수 = Blob 다운로드(표준, 2026-12 4901)**: `javascript_tool` 반환이 약 1,500자에서 잘리므로 페이지 안에서 TSV/TXT를 만들어 `new Blob` + `a.download`로 PC 다운로드 폴더에 저장 → `device_bash`로 확인·ASCII 개명 → `~/mnt/Drive/_<ticker>_intake_<yymmdd>/`로 `cp` → 약 30초 후 `search_files` → `copy_file`(title 지정)(§5). 클라우드 세션은 다운로드 폴더 + `Desktop\Drive` 두 폴더를 연결하면 이 경로가 완결된다.
- **섹션 일괄 덤프(표준, 2026-12 3064·6145)**: `browser_batch` 1회로 detailedEstimates·consensusEstimates·estimateHighlights·analystCoverage·PublicOwnershipDetailed·corporateStructure·keyDevelopments·guidance를 순회한다. 페이지마다 navigate → 10초 대기 → JS로 innerText('MI KEY' 이후) + 3행 이상 `<table>` 전부를 TSV로 묶어 Blob 1개(`<code>_capiq_<section>_raw_<yymmdd>.txt`)로 다운로드 폴더에 저장. 섹션별 Blob 대신 localStorage 임시 키에 모아 마지막에 파일 1개로 내려받아도 된다(7개 섹션, 2026-12-23) — 끝나면 임시 키를 지운다. 섹션별 조인은 페이지 안에서 하지 않고 원자료를 보존해 컨테이너에서 파싱한다(표 index 조인). 6145 8종 1~11KB, 3064 4종 전량 성공.
- **Key Developments**: 4901(대형주, 2026-12)·3064(2026-12)는 기본 조건에서 'There are no Key Developments' — 기간 필터 조정이 필요한지 미확인.
- **corporateStructure**: 3064(2026-12)는 표 헤더만 있고 데이터 없음. 일본 종목은 이 섹션과 Key Developments가 비는 경우가 많다 → 일괄 덤프로 존재만 확인하고 비면 '없음(확인)'으로 기록한다.
- **analystCoverage(ID)**: 증권사별 Recommendation/TP 열이 'Not Entitled*'로 표시되면 그 증권사 원문은 권한 밖 →
  셀사이드 원문 확보 가능 여부를 먼저 이 표로 판단한다(2026-11-27 SWCC 5805).
- **Peer Comps(✗)**: `peerAnalyticsMain?id=` — 데이터가 커스텀 그리드(비-`<table>`), export도 미다운로드 → 자동 수집 비신뢰(수동).
- **Financials(✗)**: incomeStatement가 CreditStats Direct(iframe), Kioxia 데이터·export 미노출 → Bloomberg BEst·EDINET로 대체.
- **★ Search 위젯 → MI KEY 자동해석(✗ 심층조사 결론, 4차)**: 상단 Search·검색결과 모두 자동화 거부.
  - UI 입력: `computer type`·JS native setter 모두 값 주입 즉시 리셋(`input.value`가 동일 tick에 ''로 복귀) → typeahead XHR 미발생.
  - 백엔드: omni-search는 **gRPC-web**(`/apisv3/spg-search/*` 전 경로가 GET에 `application/grpc` 반환). REST/JSON 검색 엔드포인트 부재
    (`spg-webplatform-core/*/search`류는 SPA HTML fallback). gRPC 메서드 경로·protobuf 스키마 미상 → 자동 재현 불가.
  - 소스 확보 불가: top-search MFE(`cdn.spgi.spglobal.com/spg/search/top-search/...`) JS는 **CORS로 fetch 본문 판독 차단**(전부 ERR).
  - 앱 함수: `topSearch`는 module-federation 로더(검색 아님), `omniSearchRequestor`는 Dojo declare 난독화(호출 메서드 미노출).
  - 티커 라우트: `#company/profile?referenceIdentifier=TSE:1812` **미해석**(빈 프로필).
  - **결론**: 순수 zero-input 해석기 불가 → **Drive 시트 `capiq_mikey_registry` 캐시**(방법: `references/capiq-mikey-registry.md`)로 대체.
    신규 종목만 사용자가 CapIQ URL(`id=` 포함) 1회 제공 → 캐시 append → 이후 입력 0. (수집기 §2-1 프로토콜)
  - 미래 후보(미검증): Screener 그리드 API·Report Builder 엔티티 피커(REST 여지) — 필요 시 조사.
- **route 추가 확정(4차, Sansan 5184024 좌측 네비 `<a href>` 실측)**: corporateStructure(Id) · analystCoverage(ID) ·
  committeeMembership · professionals · products. → analystCoverage·corporateStructure는 route 확정, `<table>` 스크랩 유력.
- **미검증(table 스크랩 가능성 높음, 요청 시 확인)**: Business Relationships/Supply Chain ·
  Transactions · Corporate Issuance. 실행 시 `<table>` 유무 확인 후 스크랩(없으면 스킵·기록).
- **Customers / Suppliers(2026-12-23)**: Customers = `.../company/customers?id=<MIKEY>`. 첫 로딩이 1분 가까이 걸릴 수 있고 표는 iframe `contentDocument` 안에 있다. 오래된 관계가 많아 시작 연도를 함께 적는다. Suppliers(`.../company/suppliers?id=`)는 2회 모두 빈 화면.
- **새 탭 빈 화면**: 새 탭에서 `#company/...` 주소로 바로 열면 빈 화면일 수 있다 → `location.reload()` 뒤 30~40초 기다리면 table이 뜬다(2026-12-23).
