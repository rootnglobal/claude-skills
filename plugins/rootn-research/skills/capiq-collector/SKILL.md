---
name: capiq-collector
version: 261230
description: "S&P Capital IQ에서 Claude in Chrome으로 종목 자료를 수집하는 스킬: 어닝콜 transcript 최근 2년→IR/transcripts/, 셀사이드 리포트→리서치/, 컨센서스 상세 Excel→리서치/consensus/, Key Developments·comps(요청 시). CapIQ 로그인 필요. 트리거: CapIQ, Capital IQ, 캡아이큐, transcript 받아줘, CapIQ 컨센서스/셀사이드. 파이프라인·jp-research-collector에서도 호출."
---

# capiq-collector — S&P Capital IQ 자료 수집

> **공통 규칙**: 작업 시작 전 `_shared/common-rules.md`를 읽고 전 구간에 적용한다 — fail-fast, 추가로 읽을 공통 파일: 수집·다운로드·Drive 업로드 단계 전에 `_shared/collect-upload.md`.
> 자동진행/사전확인, ASCII 파일명, 드라이브 3점 검증, 신뢰도 표기, 수집기간 기본 2년.
> 태스크 완료 후 스킬 피드백 루프: 새로 확인된 CapIQ 경로·엘리먼트·우회법은
> 수정 지시 txt로 Drive `Skill/` 폴더에 남긴다(`references/capiq-paths.md` 반영은
> 업무 데스크톱 Claude Code가 SSOT repo claude-skills-2에서 한다, 공통 규칙 §12).

미국·중국 종목 셀사이드와 일본 중소형주 transcript 공백 보완에 특히 유용하다.

## 0. 전제 조건 (하나라도 미충족 시 즉시 중단·보고)

1. **Claude in Chrome 연결** — 브라우저 도구(`mcp__remote-devices__` 경유 Chrome MCP)가 살아 있어야 한다.
   모바일·헤드리스 세션이면 이 스킬은 실행 불가 → "메인 컴퓨터에서 실행 필요"로 보고하고 종료.
2. **CapIQ 로그인 상태** — www.capitaliq.spglobal.com 접속 시 로그인 화면·2FA가 나오면
   **자동 로그인 시도 금지**. 즉시 사용자에게 로그인 요청 후 중단. (fail-fast)
3. 대상 종목의 Drive 폴더(`Investment Research/[영문명 (코드)]/`)가 없으면 생성한다
   (drive-folder-organizer 규칙 준수).
4. **클라우드 세션이면 시작 시 폴더 연결부터 요청** — CapIQ 다운로드는 PC 다운로드 폴더(Drive 연동)에 저장되지만 8분 내 Drive 검색에 안 잡힌 사례가 있어(2026-12, 동기화 지연 또는 다른 계정) 폴더 연결 없이는 다운로드 검증이 불가하다. 사용자 기본 방침이 '폴더 연결 항상 허용'이므로 묻지 않고 바로 `device_request_folder_access`로 다운로드 폴더와 `Desktop\Drive`(업로드 미러, `references/capiq-paths.md` §5) 두 곳을 요청한다. auto mode 분류기가 1회 거부할 수 있다 → 사용자에게 채팅으로 허용 의사를 밝혀 달라고 한 뒤 1회 재요청한다(사용자가 앱에서 직접 연결했으면 재요청하지 않는다). 연결이 안 되면 다운로드는 '검증 불가'로 보고하고 목록 인벤토리를 산출한다(셀사이드 본문·transcript 전문은 docviewer `get_page_text` 텍스트로 보관할 수 있다, capiq-paths §6·§2-2의 5).

## 1. 수집 대상 — 기본 수집 세트(요청 없어도 전부 수집)

> **정책**: 종목이 지정되면 아래 A(기본 수집)를 **요청 없이 전량 수집**한다. 각 항목은 실패해도 다음 항목으로
> 넘어가고 개별 보고(§3 fail-fast). B(route-only)는 기본 스킵하되 route/존재만 기록, 명시 요청 시 수집.

### A. 기본 수집 (default, 요청 불요)
| 데이터 | 방법 | Drive 목적지 |
|---|---|---|
| **Earnings call transcripts** (최근 2년, Q&A 포함) | Documents/Transcripts → Word/PDF 다운로드 | `IR/transcripts/` |
| **셀사이드 리포트** (Aftermarket, entitlement 범위) | Research 탭 브로커 PDF. **미국·중국 우선** | `리서치/` |
| **컨센서스 상세** (Detailed Estimates) | 화면 덤프 1차(capiq-paths §9 일괄 덤프) + `Export to Excel as Data` 1회 시도(팝업 허용 시 파일, **기간 2026 고정**, 실패 사례 capiq-paths §4) | `리서치/consensus/` |
| **forward 컨센서스** (FY+1~+3 매출·EBIT·순익·EPS·DPS·FCF 등 + TP) | `consensusEstimates?ID=` **JS 스크랩**(1차, 회계기준 무관) + `estimateHighlights?ID=` TP 블록 스크랩 → xlsx | `리서치/consensus/` |
| **Ownership Detailed** (주주·기관·액티비스트·인사이더) | `PublicOwnershipDetailed?ID=` **JS `<table>` 스크랩**(이름/지표 index 조인) → xlsx | `리서치/ownership/` |
| **Analyst Coverage** (커버 애널리스트·투자의견·TP 분포) | `analystCoverage?ID=` **JS `<table>` 스크랩** → xlsx | `리서치/consensus/` |
| **Corporate Structure** (지분법·자회사·모자 관계) | `corporateStructure?Id=` **JS `<table>` 스크랩** → xlsx | `리서치/` |
| **Key Developments** (이벤트 타임라인) | `keyDevelopments` **JS `<table>` 스크랩**(존재 확인 후) → xlsx | `리서치/` |

### B. route-only (기본 스킵, 명시 요청 시 수집)
| 데이터 | route | 비고 |
|---|---|---|
| Business Relationships / Supply Chain | `customers?id=` / `suppliers?id=` | Customers = iframe 안 표, Suppliers 빈 화면(capiq-paths §9) |
| Transactions (M&A·자금조달 이력) | (네비 onClick) | 미검증 |
| Corporate Issuance (발행 이력) | (네비 onClick) | 미검증 |
| Peer Comps | `peerAnalyticsMain?id=` | 커스텀 그리드(비-`<table>`)·export X → 자동 비신뢰 |

> ★ **신규 섹션은 실행 시 `<table>` 유무를 먼저 확인**하고, 없으면(커스텀 그리드) 스킵·기록(억지 스크랩 금지).
> **CapIQ Excel export 신뢰도 상이**: Detailed Estimates=파일 O(팝업 차단 시 실패), Estimate Highlights·Peer Comps=다운로드 X → **JS 스크랩 1차**.
> **Financials**는 CreditStats Direct(iframe)라 자동 수집 실패 → 숫자는 Bloomberg BEst·EDINET로 대체.
> **MI KEY 해석**: 상단 Search 자동화 불가 → Drive `_config/capiq_mikey_registry` 시트 캐시 사용(조회·append 방법 `references/capiq-mikey-registry.md`, §2-1).
> **스크랩 결과 회수**: `javascript_tool` 반환은 약 1,500자에서 잘리므로 표는 페이지 안에서 TSV로 만들어 Blob + `a.download`로 PC 다운로드 폴더에 저장하고, 그 파일을 업로드 절차(capiq-paths §5)로 옮기는 것을 표준으로 한다(capiq-paths §9).
> 신규 섹션 상세 route·방법은 references/capiq-paths.md §9 참조.

역할 분담(스킬 세트 전체 기준): **숫자=Bloomberg BEst 1차(CapIQ는 검증/fallback)**,
**transcript·미중 셀사이드=CapIQ 1차**, 한국 셀사이드=FnGuide, 일본 무료 소스는 기존 스킬 유지.

## 2. 워크플로우

### 2-1. 종목 식별 (MI KEY 해석 — 최소입력·비차단)
- **상단 Search 자동화 불가**(값 주입 리셋·백엔드 gRPC·소스 CORS 차단, capiq-paths §9). 자동 룩업 시도 금지.
- MI KEY를 추측해 URL을 열지 않는다(임의 id는 빈 프로필이 뜬다, 2026-12). 로그인 여부는 레지스트리에 있는 다른 종목의 MI KEY로 profile을 열어 확인한다.
- **해석 순서(비차단)**: (1) Drive 시트 `capiq_mikey_registry`의 `cache` 탭 조회(시트 ID = `_config/sheet_ids.txt`의 `capiq_mikey_registry` 키, 없으면 제목 검색 — `references/capiq-mikey-registry.md`) → 있으면 그 MI KEY로 직행(입력 0).
  (2) 미스면 **멈추지 않는다**(공통규칙 §2 ask-async): 해석되는 종목부터 **먼저 전부 수집**하고,
  미해석 종목들은 **한 목록으로 모아** "CapIQ에서 열고 URL(`.../profile?id=<MIKEY>`) 또는 MI KEY를 달라"고
  **결과 보고에 함께** 요청한다(순수 식별 모호 시 동명·거래소도 함께). 응답이 없으면 그 종목만 스킵하고
  나머지·다른 태스크를 계속하며, 스킵분은 개별 보고(종목·필요입력·사유). **하나 때문에 전체를 대기시키지 않는다.**
- 확보한 MI KEY는 **즉시 시트 `cache` 탭에 append**(티커·회사명·MI KEY·SPCIQ·확보일) → 재입력 불필요. repo에는 쓰지 않는다.

### 2-2. Transcripts (우선순위 1)
1. 좌측 메뉴 Documents → Transcripts (또는 News/Events → Transcripts).
2. 기간 필터 최근 2년. earnings call 유형 위주로 전량 열거 — **목록을 먼저 전부 세고 시작**한다
   (몇 건 중 몇 건 확보인지 보고에 필요).
3. 각 transcript를 Word(우선) 또는 PDF로 다운로드. 파일명:
   `[YYYY-MM-DD]_transcript_[Qn_FYyy].docx` (ASCII).
4. 다운로드 실패 항목은 개별 기록(항목·사유·링크).
5. **PC 다운로드 없이 전문 받기(폴백 — 폴더 미연결·다운로드 실패 시)**: 행의 문서번호(mid, capiq-paths §2)로 `https://www.capitaliq.spglobal.com/apisv3/spg-webplatform-core/docviewer?mid=<mid>`를 탭 여러 개에 먼저 띄우고 20~25초 뒤에 읽는다(한 탭에서 await로 오래 기다리면 45초 제한에 걸린다). `get_page_text`는 약 5만 자에서 잘리므로 본문을 48,000자씩 article 요소에 넣어 나눠 받고, 끝의 S&P 면책문까지 왔는지로 완결을 확인한다. 브라우저 자동번역이 켜져 있으면 일문 앞뒤에 한국어가 섞이므로 그 사실을 파일 머리에 적는다. 임시로 쓴 localStorage 키와 탭은 끝나면 지운다(2026-12-23).

### 2-3. 셀사이드 리포트 (우선순위 2)
1. Research 탭 → 대상 종목 필터, 기간 2년.
2. entitlement 범위 내 브로커 PDF 다운로드. 목록은 `javascript_tool`로 `tr` 스크랩(날짜|브로커|mid|페이지, mid는 헤드라인 링크에서), 원문은 문서마다 `docviewer?mid=` 열기 → 우상단 Download → 모달 다운로드 버튼 클릭을 JS 루프로 돌리고, 성공은 다운로드 폴더의 새 파일로 판정한다(SPA라 fetch로 PDF 바이트가 안 나옴, 모달 대기·재클릭 절차 `references/capiq-paths.md` §6). 파일명: `[YYYY-MM-DD]_리서치_[브로커]_[제목요약].pdf`
   는 비ASCII 우려 시 `[YYYY-MM-DD]_research_[broker].pdf`.
3. entitlement 밖(잠김) 리포트와 건별 구매 문서(제목 링크 class `singleDocPurchase`)는 클릭·구매하지 않고 제목·브로커·날짜·페이지만 목록으로 기록(수집 불가 사유 명시: '미확보(권한 밖)' / '미확보(건별 구매)').

### 2-4. 컨센서스 상세 (우선순위 3)
1. Estimates 탭 → Consensus Detail / Estimates Revisions / Segment Estimates.
2. 화면 덤프(capiq-paths §9 일괄 덤프)를 1차로 받고, Excel export는 1회만 시도한다(팝업 차단 경고·항목 미검출 사례, capiq-paths §4).
3. 파일명: `[티커]_capiq_consensus_[YYYYMMDD].xlsx` 등.
4. 컨센서스·주주 표는 읽은 즉시 작업 폴더에 TSV로 저장한다. 저장 없이 진행했다가 엑셀을 만들 때 출처를 못 찾아 화면을 다시 연 사례가 있다(2026-12).

### 2-5. Drive 업로드
- 표준 구조 `Investment Research/[영문명 (코드)]/{IR/transcripts/, 리서치/, 리서치/consensus/}`.
- 공통 규칙의 3점 검증(새 파일명, id·수정시각·용량 확인, 내용·언어 재확인) 적용.
- 새 파일명에는 영문 사명과 종목코드를 넣는다. 단독 실행이면 업로드 뒤 `_shared/source-index.md` A절로 source_index·evidence_summary를 갱신한다(다른 스킬이 부른 경우는 부른 쪽이 한다).
- 기존 자료와 중복이면 재업로드하지 않고 스킵 목록에 기록.
- 커넥터 `create_file`은 파일 참조(`sha256:...`) 방식으로 약 3MB까지(`_shared/collect-upload.md` §9). 그보다 큰 파일(예: 11MB PDF는 '참조 불가'로 거부)은 방법 D(`drive_uploader.py`) 또는 Drive 동기화 폴더 경유(`references/capiq-paths.md` §5).

## 3. fail-fast 규칙 (엄격 적용)

- 세션 만료·2FA·CAPTCHA → **즉시 중단**, 사용자에게 재로그인 요청. 자동 재시도 금지.
- 커버리지 없음(transcript 0건 등) → "없음(확인)"으로 기록하고 다음 항목으로.
- 건너뛴 항목은 '미시도'로 끝내지 않고 사유(MI KEY 없음, 로그아웃)를 적는다. MI KEY가 없으면 §2-1대로 URL을 요청한다.
- 발표자료 PDF만 있고 전문이 없는 이벤트는 transcript '없음(확인)'으로 적고 ログミー로 넘어간다.
- 같은 클릭·같은 페이지 로드 3회 반복 금지. 소스당 시도 1~2회.
- 실패분은 항목·소스·날짜·사유·링크로 **개별** 보고 (모호한 "n건 실패" 금지).
- 수집 경로 우선순위와 화면 조작(컴퓨터 사용) 폴백은 공통 규칙 §1을 따른다. CapIQ 웹은 Claude in Chrome으로만 조작한다(화면 조작 도구는 브라우저 안을 클릭하지 못한다). 웹에서 반복 실패하는 항목(Detailed Estimates export 등)은 연결된 PC의 Excel용 CapIQ 플러그인이 화면 조작 후보이므로 실패 보고에 '화면 조작 가능(미테스트)'로 표시한다.

## 4. 결과 보고 형식

| # | 자료 | 기간/건수 | 상태(수집/미확보/없음(확인)) | Drive 경로 |
|---|---|---|---|---|

+ 실패·잠김 항목 개별 목록, entitlement 관찰 사항.

## 5. 경로·entitlement 기록 (첫 실행 시 필수)

첫 실행에서 실측한 것들을 `references/capiq-paths.md`에 기록한다:
- 메뉴 경로·URL 패턴 (transcript 목록, research 필터, estimates export)
- Excel export 버튼 위치·동작 방식
- entitlement 범위 (열람 가능 브로커, Aftermarket 여부, 잠긴 항목 패턴)
- 일본 중소형 transcript 커버리지 하한 (설계 오픈 이슈 #2)

기록은 수정 지시 txt로 Drive `Skill/` 폴더에 남긴다(repo 반영은 업무 데스크톱 Claude Code, 공통 규칙 §12).
