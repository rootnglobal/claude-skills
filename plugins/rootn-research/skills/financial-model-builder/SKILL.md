---
name: financial-model-builder
version: 261230
description: "Bloomberg Excel 템플릿 위에 종목 financial model을 만드는 스킬: IR·셀사이드·뉴스·웹 리서치를 통합해 지역·제품·고객 segment별 매출/이익, 수출입·수주잔고 등 선행지표, 성장 원천(매출·mix·마진)과 가속·지속성을 숫자로 분해. 한·미·일·중 지원. 트리거: 재무모델, financial model, 실적 모델, segment 분해, growth 분해, 어닝 모델, 수주잔고 모델."
---

# Financial Model Builder

> **공통 규칙**: 작업 시작 전 `_shared/common-rules.md`(로컬 실행 시 스킬 폴더 기준 `../_shared/common-rules.md`)를 읽고 전 구간에 적용한다 — fail-fast, 자동진행/사전확인, ASCII 파일명, 드라이브 3점 검증, 신뢰도 표기, 수집기간 기본 2년. 그리고 **태스크 완료 후 스킬 피드백 루프(§12)**: 최종 산출물 전달 직후(태스크 단위 1회) 새로 확인된 소스·URL·우회법, 반복된 실패 패턴, 사용자가 수동으로 고친 부분을 점검한다. 개선점이 있으면 수정 지시 txt를 Drive `Skill/` 폴더에 남긴다(SKILL.md 수정은 업무 데스크톱 Claude Code만 SSOT repo claude-skills-2에서 한다). 없으면 "스킬 업데이트 없음" 한 줄로 종료한다. 추가로 읽을 공통 파일: 수집·다운로드·Drive 업로드 단계 전에 `_shared/collect-upload.md`, 판정·노출 분석 단계 전에 `_shared/judgment-checks.md`.


## 이 스킬이 답하려는 질문

최종 목적은 단 하나다: **"이 회사의 실적 성장(growth)의 delta가 커질 것인가, 그리고 그게 지속 가능한가?"** 를 숫자로 보여주는 것.

그러려면 모델이 네 가지를 분해해서 보여줘야 한다.

1. **어디서 버는가** — 지역·제품·고객 segment별 매출/이익 구조
2. **성장이 어디서 나오는가** — 물량(volume)인가, 단가(price)인가, mix 개선인가, 마진(GP/OP) 개선인가
3. **가속하는가** — 성장률 자체가 빨라지는가 (성장의 2차 미분 = growth delta)
4. **지속되는가** — 후행지표(P&L)와 선행지표(수주잔고·수출입·capex·book-to-bill)가 같은 방향을 가리키는가

숫자를 채우는 것보다 **이 분해를 만드는 것**이 핵심이다. 단순히 Bloomberg 값을 옮기는 작업이 아니다.

## 절대 원칙: 소스 위계 (Source Hierarchy)

리서치 모델이 망가지는 1순위 원인은 출처가 섞이는 것이다. 모든 숫자는 출처 우선순위를 따른다:

> 회사 공시·IR > Bloomberg actual > sell-side estimate > 뉴스/웹 > Gemini·GPT

**컨센서스(추정치)의 위계는 별도로**: BEst 덤프(`*_bbg_*.xlsx`의 Consensus/Revisions
시트, 위치는 공통규칙 §2) > CapIQ estimates export(`리서치/consensus/`, 검증·차선) >
개별 sell-side 리포트 수치 > 무료 소스(FnGuide/Kabuyoho/Minkabu). 위계가 다른 컨센 숫자가
충돌하면 높은 위계를 쓰고 차이를 Assumptions에 메모한다.

- **하드 넘버(모델에 들어가는 실제 숫자)는 1~2차 소스(공시·IR·Bloomberg)에서만** 가져온다.
- **Gemini/GPT 내용은 "가설/정성 색깔"로만** 쓴다. 그 안에서 1차 소스를 인용한 경우에만 숫자로 승격한다. AI 환각 숫자가 모델에 들어가는 것을 막는 가장 중요한 장치다.
- **모든 셀에 출처 태그를 단다** (Assumptions & Sources 탭의 source 컬럼 + 셀 코멘트). 출처 없는 숫자는 모델에 들어가지 않는다.

자세한 규칙: `references/source-hierarchy.md` 를 읽을 것.

## 데이터룸 구조 (Google Drive)

자료는 이 구조에서 읽고, 결과도 여기 `Model/` 에 저장한다. (기존 `ir-collertor` 스킬과 동일한 컨벤션)

```
Investment Research/
└── [종목명 (티커)]/              예: 롯데에너지머티리얼즈 (020150)
    ├── Model/                    Bloomberg 템플릿 (_Q.xlsx 분기, _A.xlsx 연간) + 산출 모델
    ├── 리서치/                    sell-side PDF
    ├── IR/                       IR 자료 (실적발표, 사업보고서, 분기보고서)
    └── AI리서치/ (선택)           Gemini/GPT에서 붙여넣은 .md/.txt + 링크
```

Drive 폴더/파일 접근은 Google Drive MCP 도구(`search_files`, `get_file_metadata`, `download_file_content`, `read_file_content`)를 사용한다. 데이터룸을 찾고 자료를 정리하는 상세 규칙은 `references/data-room.md` 를 읽을 것.

## 워크플로우

### 0. 범위 확인 (필요 시)
종목명/티커가 모호하거나 모델 범위(과거만 vs 추정 포함, 분기 vs 연간)가 불명확하면 먼저 짧게 확인한다. 명확하면 바로 진행한다.

### 1. 데이터룸 찾기 + Bloomberg 템플릿·덤프 수집
- Drive에서 `Investment Research/[종목명 (티커)]/Model/` 의 `*_Q.xlsx`(분기)와 `*_A.xlsx`(연간)를 찾는다.
- **BEst 덤프도 함께 찾는다**: `[티커]_bbg_[YYYYMMDD].xlsx`(공통규칙 §2: Drive 검색, 보통 `Bloomberg_Inbox/dumps/`,
  최신 날짜 1개). 있으면 Consensus(FY1~3+분기)·Guidance·Recs·Revisions 시트를 로드해
  컨센 비교·guidance 갭 분석의 1차 소스로 쓴다. 없고 데스크톱 브리지가 살아 있으면
  `bbg-sync` 종목 모드를 먼저 1회 시도한다(오프라인이면 skip 보고).
- **종목 폴더 digest 우선(단독 실행 시)**: 종목 폴더(하위 포함)에 `공시_타임라인_*`·`수출입_*` digest가 있으면 원자료 재수집 전에 먼저 읽고(최신 1개) 소스로 명시한다. 없으면 skip.
- 템플릿을 로컬로 내려받아 `scripts/inspect_template.py` 로 구조를 파악한다. 이 스크립트는 시트 목록, 표준 IS/BS/CF 라인아이템, **Segments 탭의 segment 종류·기간 컬럼**, 그리고 캐시된 실적값(있으면)을 JSON으로 덤프한다.
- **IS/BS/CF/Ratios 시트의 전 라인아이템(라벨+기간값)을 추출**해 `inputs.statements`로 옮긴다(값 있는 라인 모두 보존). 기간은 `meta.periods`에 정렬. Bloomberg 구조·mnemonic은 `references/bloomberg-template.md` 참고.

**중요**: Bloomberg 셀이 `#NAME?` 면 add-in이 비활성 상태로 export된 것이다. 이 경우 캐시값(`data_only=True`)을 우선 읽고, 비어 있으면 공시·IR에서 actual을 보완한다. 모델 historicals는 반드시 실제 값이어야 한다.

### 2. 자료 수집 (소스 위계 순서대로)
- **IR 폴더**: 실적발표 자료, 사업보고서/분기보고서에서 segment 매출·이익, 수주잔고, capex, 가동률, 물량/단가(ASP)를 추출한다. 한국이면 필요 시 `ir-collertor` 스킬로 최신 IR을 먼저 수집할 수 있다.
- **리서치 폴더**: sell-side PDF에서 segment 추정, mix 가정, 마진 전망, 수출입·통계 데이터를 추출한다. (이미 들어있는 PDF는 PDF 도구로 읽는다.)
  `리서치/consensus/`에 CapIQ estimates export(xlsx)가 있으면 BEst 덤프 검증·보완용으로 로드한다(둘 다 없으면 무료 소스 fallback).
- **AI리서치 폴더**: 작업 시작 시 `AI리서치/` 폴더에 **빈 구글 Doc**(`YYYYMMDD_[종목명]_AI리서치`)을 만들어 사용자에게 링크를 주고, 거기에 Gemini/GPT 내용을 형식 제약 없이 복붙하게 한다(.txt 만들 필요 없음). 그 Doc을 읽어 가설 후보로만 반영. 1차 소스 인용 확인 시에만 숫자 채택. 상세는 `references/data-room.md`.
- **웹서치**: 수출입 통계, 산업 데이터, 최근 뉴스, 경쟁사 동향을 보완한다. 항상 1차 출처로 역추적한다.
  - *일본 종목 선행지표 소스(검증됨 2026-10)*: 재무성 무역통계는 e-Stat `stat-search/file-download?statInfId=…&fileKind=1`(앱ID 불요, 브라우저 UA 필수; 파일 목록은 `/retrieve/api_file?…` + `X-Requested-With: XMLHttpRequest`) — 全国分(국가별)·税関別(세관별, 지역 17개 파일) 9단위 HS. 品別国別表 CSV는 全国分 행(`custom_code='ALL'`)과 税関別 행이 한 파일에 공존해 단순 합산하면 2배 계상 → 총계는 ALL 행만, 관서 분석은 관서 행만 쓴다. 세관=신고지라 생산자 귀속은 추정(공장 소재 세관 매칭)이며 동종 공장이 같은 지역에 있으면 귀속 불가로 표기. METI 生産動態는 meti.go.jp 403 → e-Stat 사본. 日本電線工業会 등 업계 통계는 공개 범위 축소 여부 확인. 美 수입은 Census API 키 필요 → 없으면 UN Comtrade preview(◐). 일본 정부·규제기관 공시(예: 레베뉴캡 投資量, OCCTO 供給計画)는 연 1~2회라 분기 예측보다 연 단위 수요 레벨 체크포인트로 쓴다.
- **원문 파싱·인계 수치**: 결산단신·월차 PDF를 파싱하거나 다른 모델·세션의 인계 수치를 받으면 `references/sheet-model-ledger.md` §3–4(파싱 앵커, 원문 행·열 이름 대조)를 읽는다.
- **연 1회 이벤트의 계상 시점**: 반기·분기 이익에 연 1회 이벤트(실사·재고조사 이익, 연간 계약 정산 등)가 들어 있는지 설명회 Q&A·transcript에서 확인하고, 들어 있으면 해당 분기에만 반영하고 나머지 분기 추정에서는 뺀다(검증 사례 A사: 연 1회 실사 이익이 2Q에 계상돼 2H 배수를 낮춤).
- **원자재 pass-through 기업의 일회성 재고·시차이익**: 회사 공시점(분기별 一時的利益 등)으로 ① 시차 스프레드 모델(판매가=분기평균, 원가=재고일수 시차)과 ② 월말 가격 변화(보유손익) 모델을 각각 보정해 범위로 제시하고 Base는 평균으로 둔다. 공시점이 3개 미만이면 금액 정밀도 낮음을 명시하고, 회사 가이던스가 가정한 원자재 경로(예: 추가 상승 없음)와 비교해 upside/downside로 표기한다.

### 3. 입력 정리 → inputs.json
수집한 내용을 `assets/inputs_schema.json` 스키마에 맞춰 `inputs.json` 으로 정리한다. 각 숫자에는 반드시 `source`(출처)와 `tier`(소스 위계 등급)를 붙인다. 스키마는 segment build, revenue bridge 드라이버(volume/price/mix/fx), margin bridge, leading indicators, assumptions, qualitative(가설) 섹션을 포함한다.

### 4. 모델 빌드
`scripts/build_model.py --inputs inputs.json --out <model.xlsx>` 를 실행한다. **출력은 sell/buy-side 모델처럼 정통 3-statement를 베이스로 깔고 그 위에 분석을 얹는 구조**다:

베이스 (반드시 Bloomberg 데이터 보존):
- **Income Statement / Balance Sheet / Cash Flow / Ratios** — Bloomberg 템플릿(또는 공시)에 값이 있는 라인아이템을 **하나도 빼지 말고 전부** `inputs.statements`에 옮겨 그대로 렌더. IS 하단에 GM%/OPM%/YoY/growth-delta 파생행을 자동 추가.

그 위에 add 하는 분석:
- **Quarterly** — 분기 컬럼 + FY 컬럼(=SUM 분기, 라이브 링크). 분기 OPM·연간 IS와 FY tie-out 자동. (`inputs.quarterly` 채우면 생성)
- **Dashboard** — growth delta 한눈에 (매출·YoY·가속·OPM, 3-statement 참조)
- **Segment build** — 지역×제품×고객 매출·이익 매트릭스
- **Revenue bridge** — segment 기여도(±%p), volume/price 분해 (라이브 수식)
- **Margin bridge** — ΔGP·ΔOP를 매출효과/마진(GM%)효과/opex 레버리지로 분해
- **Leading indicators** — 수주잔고·book-to-bill·수출입·capex·가동률
- **Peer benchmark** (선택) — `inputs.json`의 `peers` 채우면 자동 생성
- **Assumptions & Sources** — 모든 입력의 출처·tier + 가설(tier5)

**원칙: Bloomberg에 있는 IS/BS/CF/Ratios 숫자는 절대 삭제·요약하지 않는다.** 분석 탭은 이 라인들을 `key`(Revenue/COGS/GrossProfit/OpEx/OperatingProfit/NetIncome)로 참조한다. 분석에 필요한 6개 key는 반드시 태깅하고, 나머지 라인은 그대로 보존한다.

**정통 sell/buy-side 스타일 3원칙(참고 모델 기준, `references/model-structure.md`):** ① 분기+연간 둘 다(Quarterly 시트의 FY=SUM 분기 라이브 링크) ② bottom-up 셀 링크(Segment 합계→IS Revenue tie-out, Quarterly FY→연간 IS tie-out) ③ 자세한 breakdown(제품·지역·고객·물량/ASP·선행지표·peer). 값 복붙이 아니라 셀 참조·라이브 수식으로 연결한다.

**Google Sheets 운영모델**(월차·결산단신 원장 기반)을 만들거나 확장할 때는 `references/sheet-model-ledger.md`를 읽는다: §1 입력 원장/계산/검산 3층·활성 키, §5–8 점유율·달력 효과·경로 분해·비용 브리지(시나리오 작업 시), §9 Forecast_Log, §10 Sheets MCP 함정·효율(쓰기 전).

bridge와 growth-delta는 **하드코딩이 아니라 Excel 수식**으로 깐다. 감사 가능하고, 사용자가 가정을 바꾸면 즉시 재계산되도록. 분석 정의(수식)는 `references/analytics-framework.md` 참고.

### 5. 결론 (Dashboard·Summary 시트)
모델의 결론 — 성장의 원천 한 줄, 지속성 판단(후행 vs 선행), 핵심 리스크, 다음 확인 포인트 — 은 Dashboard·Summary 시트에 적는다. 별도 1페이지 메모(md, `assets/memo_template.md`)는 사용자가 요청할 때만 만든다(2026-12 작업에서 Summary 시트의 핵심 판단으로 대신함).
- **결론 문장은 재계산 후에 쓴다**: recalc(`xlsx` 스킬의 recalc 스크립트, 환경 따라 경로 탐색)로 시나리오 선택 셀을 1·2·3으로 바꿔 각각 재계산하고, 그 출력 숫자로 Dashboard·Summary 결론을 쓴다. 이유: 재계산 전 초안에 쓴 지역 기여도·원자재 가격 방향이 재계산 결과와 반대였던 사례가 있다(5857).
- 실적 이벤트 전 판단(선진입 여부 등)이 목적이면 **가이던스 이력**(기초→상향 시점·폭, 실적/최종 가이던스, 최소 5~10년)과 **발표일 주가 반응**(d1·d5, 신가이던스 vs 컨센 대비)을 표로 붙이고, 신가이던스 예상치를 과거 상향 패턴으로 2~3가지 방법으로 산출해 컨센과 비교한다.

### 6. 저장 + 검증
- 모델을 Drive `Model/` 폴더에 저장한다 (파일명: `[티커]_[종목명]_Model_v[YYMMDD].xlsx`).
  - 업로드 경로·base64 한도(≲30KB)·md5·`testzip` 검증은 `_shared/collect-upload.md` §9를 따른다. 모델 xlsx는 보통 한도를 넘으므로 방법 D 또는 동기화 폴더/수동 업로드(실패 항목 flag). 메모 md를 만든 경우 base64 대신 `textContent`로 `Model/`에 올린다.
- **검증**: segment 합계 = 전사 매출 일치, bridge 합계 = 실제 ΔRevenue 일치, 출처 없는 셀 0개. 불일치는 Dashboard·Summary에 명시한다.
  - Sheets 운영모델은 검산 탭 표준 목록·切捨 허용오차(n−1)·동결 스냅샷 재현을 `references/sheet-model-ledger.md` §2로 돌린다.

### 운영 노트 (v261014 — 검증 사례: 5801, 2026-10)
- **BBG 템플릿 부재 시**: 일본 종목은 회사 IR의 FACT BOOK xlsx(분기 세그먼트·연결 P&L, 재작성 vintage 포함)가 1차 대체 소스. CF 계산서는 미수록으로 flag. irpocket JS 인덱스는 미사용 회사(404)가 있으니 1회 시도 후 회사 IR로 전환.
- **BBG 템플릿·FACT BOOK 모두 없는 일본 종목(소형주 포함)** (검증 사례 5857·3040, 2026-12):
  - 1차 소스: 결산단신 1페이지(연결 P/L·BS·CF·배당 2개년) + 결산설명회 분기 세그먼트 표. 세그먼트×매출유형이 필요하면 有価証券報告書 세그먼트 주석의 「収益の分解情報」(2개년) + 결산설명자료 9M 분해를 쓰고, 4Q = 연간 − 9M.
  - 잔존 수행의무(残存履行義務)·계약부채 주석을 Leading 시트 기본 항목으로 넣는다(반복 매출 가시성).
  - 결산설명회 차트 수치(회수량·구성비 등)는 이미지라 pdftotext에 안 잡힌다 → 해당 페이지를 `pdftoppm`으로 렌더해 읽고 셀 근거에 "pX 차트"로 적는다.
  - `build_model.py`(BBG 3-statement 전제) 대신 openpyxl 커스텀 빌더를 쓰되 시트 구성은 유지: Dashboard / Inputs(Base·Bull·Bear + CHOOSE 선택열) / Annual / Quarterly(FY=SUM, 연간 tie-out 검산행) / 세그먼트 빌드 / Sensitivity / Questions / Sources / Memo.
  - 매출유형이 뚜렷한 소형 모델은 '매출유형별 증분 마진 브리지'(전년 OP + Σ매출변화×증분마진 − 고정비 인플레)가 3-statement보다 적합했다. 증분마진은 과거 2구간 실제치로 보정하고 시나리오 선택 셀 1개로 연동한다.
  - 수주잔고형 회사는 '지역별 기초잔고 × 분기 소화율 + 대형 수주 별도 인식률'로 매출을 만들고, 유보의 잔존수행의무 '1년 내 인식 비율'로 회사 계획을 교차 점검한다(계획 매출 ÷ 1년 내 인식 예정액을 과거 배수와 비교, 2026-12).
  - 대형 수주 공시 금액과 잔고 순증의 차이는 경과일수 × 추정 매출로 먼저 검산한다. 차이가 그 기간 매출로 설명되면 취소로 해석하지 않는다.
  - 인건비형 회사의 증분 마진은 전 구간 고정값으로 두지 않는다. 1인당 매출 상한을 넘는 구간은 채용·외주비를 따로 두고, 비용식은 과거 3개년 매출을 넣는 백테스트 시트로 점검한다.
- **시나리오 구현**: 선택 셀 1개 + 시나리오별 계산 시트 3장(같은 배치)을 두면 세 결과가 항상 살아 있어 값 붙여넣기가 필요 없다. 선택 셀을 바꿔 재계산한 뒤 검산 시트가 모두 OK인지 확인한다(2026-12).
- **분기 nowcast 모드**(사용자가 특정 분기를 강조할 때): 회사가 1H 가이던스를 공시하면 `내재 Q2 = 1H − Q1 실적`을 기준선으로 두고, 세그먼트별 `Q1 실적 → 드라이버별 QoQ Δ(Bear/Base/Bull) → Q2E` 브리지 시트를 만든다. 각 Δ 옆에 근거(회사 Q&A·무역통계·피어·대만 월매출)와 tier를 달고, 시나리오 선택 셀 하나로 Quarterly→Annual→Segment가 연동되게 한다. 비교열: 회사 내재 / 컨센(1H 컨센−Q1 포함) / 셀사이드 / 전년.
- **IR 미팅 연계 모드**(사용자가 미팅 전에 모델을 요청할 때): 회사 서면 사전 답변·설명회 Q&A는 tier 1(회사)로 Inputs 근거에 직접 인용한다. 모델 빌드 중 공시로 알 수 없고 가정 영향이 큰 변수만 `Questions` 시트(=Key_Unknowns)에 적는다 — 컬럼: IR 질문 번호, 질문(KO/JA), 모델 영향(어느 셀), 영향 규모, 콜 시트 중복 여부. 이 시트를 `ir-question-prep`에 넘긴다. 콜 시트가 이미 있으면 별도 시간 블록을 만들지 말고 "M. 모델 가정 확인 — 해당 번호 답변 직후 끼워서" 표로 넣는다(끼울 곳 번호 표기, 숫자 질문은 2단 구조). 예: 매출유형별 GP, 자사/타사 제품 비중, RPO 증가, 실효세율(검증 사례 3040).
- **xlsx 텍스트 셀은 '='로 시작하지 않게**: openpyxl은 '='로 시작하는 문자열을 수식으로 저장해 메모·노트 셀이 #VALUE!가 된다. 노트에 산식을 적을 때는 '산식: =A+B'처럼 앞에 설명어를 붙인다(빌드 스크립트 공통, 검증 사례 3040).
- e-Stat 品別国別表 중복 계상(ALL vs 税関別)은 §2 일본 선행지표 소스, Drive 업로드 한도는 위 저장 항목·`_shared/collect-upload.md` §9로 통합.

## 산출물 요약
1. **Excel 모델** — 위 7개 탭, 라이브 수식, 셀별 출처
2. **결론** — growth delta + 지속성 결론(Dashboard·Summary 시트. 1페이지 메모 md는 요청 시)

## 참고 파일
- `references/source-hierarchy.md` — 소스 위계·인용 규칙 (반드시 숙지)
- `references/bloomberg-template.md` — Bloomberg FA 템플릿 구조·mnemonic·Segments 탭
- `references/analytics-framework.md` — growth delta·bridge 수식 정의
- `references/data-room.md` — Drive 데이터룸 컨벤션·AI 리서치 입력 규칙
- `references/model-structure.md` — 정통 sell/buy-side 분기+연간·bottom-up 링크 구조 (참고 모델 패턴)
- `references/sheet-model-ledger.md` — Google Sheets 운영모델: 입력 원장/계산/검산 3층, 검산 목록, 단신·월차 파싱, 점유율·달력·경로 분해, 비용 브리지, Forecast_Log, Sheets MCP 효율
- `assets/inputs_schema.json` — 모델 입력 스키마
- `assets/memo_template.md` — 1페이지 메모 템플릿(사용자가 요청할 때만)

## 멀티 지역
한국(DART), 미국(SEC EDGAR), 일본(EDINET), 중국(CNINFO) 모두 지원. 지역별 공시 소스·segment 공개 관행 차이는 `references/data-room.md` 의 "지역별 노트" 참고. 일본 종목은 `jp-research-collector`, 한국 종목은 `ir-collertor`·`fnguide-report-downloader` 스킬의 산출물을 입력으로 재사용할 수 있다.
