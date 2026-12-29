---
name: jp-research-collector
version: 261230b
description: "일본 종목 리서치 자료 수집 스킬: Kabutan·Minkabu·株予報Pro 컨센서스, 四季報 독자예상, 공식 IR 결산설명자료 PDF, Shared Research·IR Agents 취재노트·개인투자자 IR Q&A·YouTube 설명회/인터뷰 자막·X 반응을 모아 종목명_티커_YYMM 폴더로 정리. 트리거: 일본 종목 리서치, 일본주 자료 수집, 日本株リサーチ, 株探, 四季報, Shared Research, 일본 결산설명회, 유튜브 자막, X 반응, 4자리 코드와 자료 요청."
---

# 일본 주식 리서치 자료 자동 수집 (JP Research Collector)

> **공통 규칙**: 작업 시작 전 `_shared/common-rules.md`(로컬 실행 시 스킬 폴더 기준 `../_shared/common-rules.md`)를 읽고 전 구간에 적용한다 — fail-fast, 자동진행/사전확인, ASCII 파일명, 드라이브 3점 검증, 신뢰도 표기, 수집기간 기본 2년. 그리고 **태스크 완료 후 스킬 피드백 루프(§12)**: 최종 산출물 전달 직후(태스크 단위 1회) 새로 확인된 소스·URL·우회법, 반복된 실패 패턴, 사용자가 수동으로 고친 부분을 점검한다. 개선점이 있으면 수정 지시 txt를 Drive `Skill/` 폴더에 남긴다(SKILL.md 수정은 업무 데스크톱 Claude Code만 SSOT repo claude-skills-2에서 한다). 없으면 "스킬 업데이트 없음" 한 줄로 종료한다. 추가로 읽을 공통 파일: 수집·다운로드·Drive 업로드 단계 전에 `_shared/collect-upload.md`, 오디오·영상 전사 때 `_shared/audio-transcript.md`.

 
일본 상장 종목의 리서치 자료를 여러 소스에서 자동으로 수집하여 로컬 폴더에 정리하는 워크플로우.
 
## 핵심 원칙

> 본문 규칙의 근거가 된 실측 사례(종목코드·날짜)는 `references/case_notes.md`에 절별로 있다. 규칙이 왜 생겼는지 확인할 때만 읽는다.
 
일본 금융 사이트들은 WebFetch로 직접 접근이 차단되는 경우가 많다. **Claude in Chrome 브라우저를 주요 접근 수단으로 사용**하고, WebSearch는 URL 발견과 보조 검색에만 활용한다. 각 사이트마다 로그인 여부, 동적 로딩, PDF 다운로드 방식이 다르므로, 사이트별로 정해진 접근 전략을 따른다.
 
수집 기간은 **최근 2년**이며, 가능한 한 많은 자료를 다운로드하되, 로그인·CAPTCHA 등으로 접근 불가한 자료는 링크만 수집하여 사용자에게 안내한다.

### 수집 우선순위 (효율성 기반)

실전 테스트 결과, 아래 순서로 자료 수집 효율이 높다:

1. **Kabutan 재무 데이터** — `get_page_text`로 100% 수집 가능, 가장 풍부한 재무 데이터
2. **Kabuyoho 컨센서스** — `get_page_text`로 100% 수집 가능
3. **Minkabu 컨센서스** — `get_page_text`로 100% 수집 가능
4. **공식 IR 페이지 PDF** — `curl`로 직접 다운로드 가능 (irpocket.com, eir-parts.net 호스팅)  ★가장 중요한 PDF 소스
5. **四季報オンライン (Toyo Keizai, ★구독 중)** — 전 상장사 커버. 독자예상·기자 코멘트·대주주.
   셀사이드 커버리지 0인 중소형주에서는 사실상 유일한 제3자 예상 (Step 2-5)
6. **Shared Research** — 로그인 필요하지만 기관급 리포트 (커버리지 약 250개사)
7. **CapIQ transcripts·셀사이드·estimates** — Chrome에 CapIQ 로그인 상태일 때. transcript 1차 소스,
   Shared Research 공백(250개사 외) 보완, BEst 덤프 없을 때 컨센 1차 소스 (`capiq-collector` 호출)
8. **IR Agents 취재노트** — 前애널리스트가 상장사 IR과 1:1 취재한 Q&A 노트. 중소형·저커버리지
   종목에서 IR 콜 대체재로 가치 높음. 무료 공개분 + (구독 시) 유료회원분 (Step 4-4)
9. **ログミーFinance** — 커버리지 제한적, 중소형주는 대부분 없음 (CapIQ transcript 없을 때 fallback)
10. **Kabu Berry Lab · 湘南投資勉強会** — 개인투자자 IR 세미나 Q&A·영상. 중소형주 위주, 무료 (Step 4-5)
11. **FISCO·Bridge Salon** — 무료 리포트가 거의 없음/얕음, 수율 낮음 (선택사항)
12. **カブヨミ (kabuyomi.jp)** — 有報(EDINET) AI 요약·17期 재무·32지표. 무료 범위만, 보조 (Step 2-6)
13. **YouTube 자막·X 반응** — 경영진 육성 발언과 시장 반응 보완. 공식 설명회·사장 대담 영상의 transcript 저장은 기본 산출물이다. 자막은 Agent Reach 또는 연결된 Chrome, X는 Grok이 있는 데스크톱 (Step 4-6)

> **컨센서스 소스 위계 (§5-3 설계)**: BEst 덤프(1차, bbg-sync 인제스트분) > CapIQ estimates
> export(검증·차선) > Kabuyoho/Minkabu(보조·fallback) > **四季報 독자예상(구독 중 — 커버리지 0
> 중소형에서는 1차 소스로 승격, 신뢰도 중)**.
> **Kabutan actual은 항상 수집**한다. 월차(月次) 데이터는 회사 IR·Kabutan 유지.
>
> **취재·Q&A 소스 위계**: CapIQ transcript(원문) > 공식 IR 質疑応答 PDF > IR Agents 취재노트
> (회사 검수로 뉘앙스 완화 가능성, 대신 수치 신뢰도 높음) > ログミー(공식 설명회 전문) >
> Kabu Berry·湘南(회사가 비용 내는 공개 IR 행사 — 홍보 성격 감안, "신뢰도 중" 표기).
> 영상 자막(§4-6)은 공식 설명회 동영상이라도 자동자막이면 ログミー 아래, Kabu Berry·湘南과 같은 "신뢰도 중"으로 둔다. X 게시물은 위계 밖 — 시장 반응 참고용, 기본 "신뢰도 낮음".
 
---
 
## Step 0: 사전 준비

### 증분 수집 모드 (기존 종목 폴더가 있을 때)

기존 종목 폴더가 있으면 `collection_summary`·`ir_index`의 마지막 수집일 이후 delta만 수집한다. 기존 파일과 용량을 비교해 ±수십 바이트면 재생성본으로 보고 재업로드를 생략한다. 요약 파일은 `_YYMM` 신규 이름으로 만든다. source_index가 있으면 그 표와 실제 폴더를 먼저 대조한다(`_shared/source-index.md` B절 1).
- 이전 요약의 '수집 완료' 항목은 Drive 실재 여부로 재대조한다 — 요약에만 있고 Drive에 없는 파일이 생긴다. 없으면 delta에 넣는다.
- 이전에 '미발행/미커버/없음(확인)'으로 기록한 항목(통합보고서·Shared Research 등)은 증분 실행 때마다 재확인한다(6941은 2026-11-05 첫 통합보고서 발행).
- 이전 요약의 '미시도'·'비로그인'·'미확보' 행은 이번에 1회씩 다시 시도한다.
- 마지막 수집일 이후 적시공시 목록(§3-1h의 Kabutan 목록)을 폴더 파일명과 대조해 빠진 공시를 받는다. 없다고 판정하기 전에 Drive 전체를 '{코드} + 자료유형'으로 한 번 더 찾는다 — 자동 수집 폴더에 따로 있는 경우가 있다.
- 꼬리 위험 필수 6항목은 `_shared/tail-risk-check.md` 1절대로 채운다(신규 수집도 같다).
 
### 저장 폴더 확인
 
사용자의 workspace 폴더(Cowork에서 마운트된 폴더, 또는 `/sessions/.../mnt/outputs/`)에 접근할 수 있는지 확인한다.
 
사용자가 특정 경로를 지정한 경우(예: `C:\Users\user\Desktop\Claude`) 해당 경로가 마운트되어 있는지 확인하고, 안 되어 있으면 `request_cowork_directory` 도구로 폴더 마운트를 요청한다.

**기본 저장 전략**: 먼저 `/sessions/.../mnt/outputs/`에서 작업하고, 완료 후 사용자 지정 경로로 일괄 복사한다. 이렇게 하면 중간에 문제가 생겨도 작업물이 보존된다.
 
### 폴더 생성
 
저장 경로에 다음 형식의 폴더를 생성한다:
 
```
{종목명}_{종목코드}_{YYMM}/
```
 
예: `ソニーグループ_6758_2603/` (2026년 3월 수집)
 
이 폴더 안에 수집한 모든 파일을 저장한다. 여러 종목 수집 시 마지막에 `전체_수집_요약_{YYMM}.txt`도 루트에 생성한다.
 
---
 
## Step 1: 종목 정보 확인
 
WebSearch로 기본 정보를 파악한다:
 
1. **정식 회사명** (일본어 및 영문)
2. **종목코드** (4자리 숫자)
3. **상장 시장** (東証プライム / スタンダード / グロース 등)
4. **섹터/업종**
5. **공식 IR 페이지 URL**
 
종목코드가 4자리 숫자이면 일본 주식으로 판별한다. 사용자가 한국어 회사명(예: "소니", "토요타")을 입력한 경우, 일본어 정식명과 종목코드를 매칭한다.
 
---
 
## Step 2: 컨센서스 · 애널리스트 정보 스크래핑
 
아래 3개 사이트에서 컨센서스 정보를 수집한다. 각 사이트의 페이지를 Chrome으로 열고, 페이지 내용을 읽어서 주요 데이터를 텍스트 파일로 정리한다.

> **효율 팁 (실전 검증, TOWA 6315)**: Kabutan(`stock/finance?code=`)·Kabuyoho(`sp/reportAnalyst?bcode=`)는 클라우드 `curl -sL -A "Mozilla/5.0"`로 200 응답하는 경우가 많다. **먼저 curl로 HTML을 받아 파싱하면 브라우저 탭 없이 훨씬 빠르다** — 재무 테이블은 `pandas.read_html`, 컨센 텍스트는 태그 제거로 추출. 403/차단이면 전체 Chrome UA로 1회 재시도(§2-3)한 뒤 Chrome으로 폴백한다. **Minkabu(`/analyst_consensus`)는 curl 403이 잦지만 종목에 따라 200으로 컨센 HTML이 오기도 한다(검증 사례 6480, 2026-09: 200).** Kabuyoho도 종목·환경마다 다르다(JS 렌더링이라 curl HTML에 컨센이 비는 경우가 있음). → **두 사이트 모두 curl 1회 시도, 403이거나 본문에 컨센 숫자가 없으면 Chrome `get_page_text`로 폴백.** 클라우드 egress 제한 환경(§3-1 네트워크 전제 `000`)이면 처음부터 Chrome 단독.
>
> **목표가 이력**: `https://www.asset-alive.com/rating/?s_code={code}`(curl 200, 신뢰도 반) — 株予報·Minkabu가 403일 때의 폴백이고, 평균 목표가에 최근 하향이 반영됐는지 확인하는 데 쓴다.
>
> **Parallel Search `web_fetch`(캐시) 폴백**: egress `000`이라 캐시 사본을 쓰면 응답의 `acquired_at`을 저장 파일 머리에 적는다. 1개월 넘게 지났으면 `stale`로 표기하고 최신 분기는 決算短信 텍스트로 채운다(실측 2026-12: Kabutan 5243 캐시가 5개월 전 사본, 株予報 3922는 옛 사본만 있고 갱신은 rate limit에 막힘).
 
### 2-1. 株予報Pro (kabuyoho.jp) — 컨센서스 예상
 
IFIS(아이피스)가 운영하는 애널리스트 컨센서스 데이터 소스. Yahoo Finance Japan의 애널리스트 리포트 서비스가 2022년에 종료된 이후, 일본 주식의 컨센서스 정보를 가장 체계적으로 제공한다.
 
```
Chrome navigate → https://kabuyoho.jp/sp/reportAnalyst?bcode={종목코드}
```
 
수집할 정보:
- 애널리스트 수, 레이팅 분포 (강력매수/매수/중립/매도)
- 목표주가 평균·최고·최저
- EPS/매출 컨센서스 예상 (현재 기·다음 기)
- 컨센서스 변동 추이
 
`read_page` 또는 `get_page_text`로 페이지 내용을 읽고, 주요 데이터를 `consensus_kabuyoho.txt`로 저장한다.
- `https://kabuyoho.jp/reportTarget?bcode={종목코드}`는 curl HTML에 목표주가 평균·레이팅 분포·이론주가까지 나온다 → curl 경로에서는 이 페이지를 먼저 받는다. `reportRating`은 404.
- CloudFront 403이 클라우드 curl과 사용자 Chrome 양쪽에서 나는 경우가 있다(5471, 2026-12). 그때는 WebSearch 결과에 실린 kabuyoho 캐시 숫자를 기준일과 stale 표기로 쓴다.
 
### 2-2. Minkabu (minkabu.jp) — 애널리스트 컨센서스
 
```
Chrome navigate → https://minkabu.jp/stock/{종목코드}/analyst_consensus
```
 
수집할 정보:
- 증권사별 목표주가, 레이팅
- 컨센서스 평균 목표주가
- 개인 투자자 예상 vs 프로 예상 비교
 
`consensus_minkabu.txt`로 저장한다.

- `analyst_consensus`가 404('ページが見つかりませんでした')면 오류가 아니라 애널리스트 커버리지 0 신호로 기록한다.
- curl 응답이 수백 바이트면 차단 페이지다 → Chrome `get_page_text`로 폴백.
- Chrome 폴백 때 페이지가 한국어로 자동번역되면 '目標株価' 문자열 검색이 실패한다 → innerText 검색은 `/목표 주가|目標株価|애널리스트 컨센서스/`처럼 한·일 병기 정규식으로 한다(검증 사례 4901, 2026-12).
- 클라우드 브라우저(remote-browser)에서 'Let's confirm you are human'(AWS WAF 계열) 챌린지가 뜨면 풀지 않고 skip하고, 사용자 Chrome(Claude in Chrome)으로만 1회 재시도한다(검증 사례 8056, 2026-12). Claude in Chrome에서도 같은 챌린지가 뜨면(3064, 2026-12) 그 세션은 Minkabu를 중단한다 — 株予報 `reportTarget`·`sp/reportAnalyst`(curl 200)가 목표주가·레이팅을 대신한다.
- curl 403(520B)이고 Claude in Chrome이 있으면 `javascript_tool`로 innerText에서 '目標株価|목표 주가' 주변만 잘라 오면 레이팅 분포·목표가 3M/1M/1W/최신 추이·EPS 컨센 추이까지 2회 호출로 끝난다(6544, 한국어 자동번역 상태에서도 정상, 2026-12).
 
### 2-3. Kabutan (kabutan.jp) — 재무 데이터 (★ 가장 풍부한 데이터)
 
Kabutan의 finance 페이지는 `get_page_text`로 한 번에 방대한 재무 데이터를 추출할 수 있다. 기본 페이지를 거치지 않고 **직접 finance 페이지로 이동**하는 것이 효율적이다.
 
```
Chrome navigate → https://kabutan.jp/stock/finance?code={종목코드}
```
 
`get_page_text`로 추출 가능한 데이터:
- **통기 실적** (최근 4~5년): 매출, 영업익, 경상익, 순이익, EPS, 배당
- **업적수정 이력**: 초기예상 → 수정 → 실적 (상향/하향 방향 포함)
- **수익성 지표**: 영업이익률, ROE, ROA, 총자산회전율
- **캐시플로우**: 영업CF, 투자CF, 재무CF, FreeCF, 현금잔고
- **분기별 실적** (최근 8분기): 3개월 단위 매출·이익·마진
- **3분기 누적**: 통기 진척률 확인 가능
- **재무 상태(BS)**: BPS, 자기자본비율, 총자산, 유이자부채배율
- **과거최고 실적**: 항목별 최고치와 해당 결산기
 
추출한 데이터를 `financials_kabutan.txt`에 구조화하여 저장한다. 저장 전에 '株探プレミアム' 잠김 문구가 든 셀은 빈칸으로 바꾸고 유효 표(연간·분기·CF·BS)만 남긴다 — 잠김 문구가 셀마다 반복되면 80KB 중 대부분이 boilerplate가 되어 다음 단계 읽기에서 토큰을 낭비한다. **특기사항**(상향수정 횟수, 과거최고 여부, 특이 분기 등)도 파일 하단에 코멘트로 추가한다.

- 대량보유 2년 이력은 Kabutan 종목 뉴스(`stock/news?code={code}&page=N`)의 '５％' 기사로 잡는다 — 절차는 ir-collertor §2-5.

> **팁**: Kabutan 페이지의 JavaScript 경고("JavaScriptが無効になっています")는 무시해도 된다. `get_page_text`로 데이터 테이블 내용은 정상 추출된다.

- curl은 UA를 `Mozilla/5.0`만 주면 403이 나는 종목이 있다 — 전체 Chrome UA 문자열(`Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36`)이면 200(검증 사례 6145, 2026-12). 403이면 Chrome 폴백 전에 full UA로 1회 재시도한다.

### 2-4. CapIQ estimates export — BEst 덤프 없을 때 컨센 1차 소스

BEst 덤프(`*_bbg_*.xlsx`, 공통규칙 §2 위치)가 없고 Chrome에 CapIQ 로그인 상태면,
`capiq-collector` §2-4 절차로 Estimates(Consensus Detail·Revisions·Segment)를 **Excel
export**로 받는다 → `리서치/consensus/`. Kabuyoho/Minkabu 평균값보다 깊은
(애널리스트 수·high/low/mean·revisions·세그먼트 추정) 데이터를 확보할 수 있다.
CapIQ 미가용이면 기존 2-1~2-2(Kabuyoho/Minkabu)가 컨센 소스가 된다.

### 2-5. 四季報オンライン (shikiho.toyokeizai.net) — 독자예상·기자 코멘트 (★구독 중)

회사사계보 온라인. **전 상장사 커버**이므로 Kabuyoho/Minkabu에 애널리스트가 0명인
중소형주에서 특히 중요하다. 東洋経済 기자의 독자 업적예상(회사계획과 별도)과
정성 코멘트 2건(업황·재료)이 핵심.

```
로그인: https://id.toyokeizai.net/sol/  (Chrome)
종목 페이지: https://shikiho.toyokeizai.net/stocks/{종목코드}
```

> **계정 정보**: Drive `Investment Research/_config/toyokeizai_account.txt` 참조.
> **계정·비밀번호를 이 문서에 직접 기재하지 않는다.** 비밀번호 입력은 에이전트 안전 규칙상 대행할 수 없다 —
> 사용자가 Chrome에서 먼저 로그인해 둬야 한다. 비로그인(독자예상·코멘트 공란)이면 공개 범위만 저장하고
> "사용자 로그인 후 재수집"으로 flag한다(재시도하지 않는다).

수집할 정보 (`shikiho_{종목코드}.txt`로 저장):
- **四季報 독자예상** (최신호): 매출·영업익·순이익·EPS 예상 (당기·내기) — 회사계획과의 괴리 방향 명기
- **기자 코멘트 2건** (【】헤드라인 포함): 업황 판단·서프라이즈 재료
- 대주주 상위·외국인 지분율·특정주 비율
- 前号比 예상 수정 방향 (상향/하향 화살표), 会社比 강기/약기 마크
- 종목 관련 四季報オンライン 기사(속보·해설)가 있으면 제목·날짜·요지

수집 방법: Chrome `get_page_text` 우선. 로그인 상태에서만 전체 데이터가 보이므로,
값이 비어 있으면 로그인 세션을 먼저 확인한다. Chrome 미가용 세션(순수 클라우드)에서는
curl 로그인이 잘 안 되므로 **skip하고 "四季報 미수집(Chrome 미가용)"으로 flagging**한다.

### 2-6. カブヨミ (kabuyomi.jp) — 有報 AI 요약·장기 재무 (보조, 선택)

EDINET 유가증권보고서를 AI로 요약·가공해 보여주는 무료 중심 사이트.
`https://kabuyomi.jp/stock/{종목코드}`. 무료 범위: AI 요약(사업리스크·전년 변화·
동업비교), 주요 수치, 세그먼트 구성(예: 지역별 매출 비중), 図解 BS/PL.
유료(월 980엔): 10년 차트·전년 差分 등 — **구독하지 않고 무료 범위만 쓴다**.

- 시도 순서: curl 1회 → 403이면 Chrome `get_page_text` → 실패 시 즉시 skip
- 유용한 경우: 有報 원문을 읽기 전 사업구조·리스크 조감, 세그먼트 비중 빠른 확인
- **AI 가공물이므로 "신뢰도 중" 표기**, 수치는 Kabutan·有報 원문과 교차 확인
- 저장: 핵심 요지만 `kabuyomi_{종목코드}.txt` (다른 소스와 중복되는 수치는 생략)

**「この会社をnoteで読む」 섹션 (확인):** kabuyomi 종목 페이지 하단에 해당
종목을 다룬 note.com 개별주 분석글 링크가 붙는다 (예: 밸류에이션 위화감 지적,
경쟁사 비교, 수요처 분석 등 심층글). 처리:
1. 링크 전부 수집 → 제목·작성자·날짜를 `kabuyomi_{종목코드}.txt`에 목록화
   - 링크 실체는 `https://money.note.com/companies/{code}` → `note.com/tag/vm/investment_money/company-{code}`(noteマネー 종목 페이지) 리다이렉트다. 클라우드 curl은 202/0B라 목록은 Chrome `get_page_text`, 개별 글 href는 `read_page`(ref_id)로 얻는다(검증 사례 5889, 2026-12).
2. 투자 판단에 유용해 보이는 글(실적 드라이버·경쟁 구도·bull/bear 논점을 다루는 것)은
   본문을 Chrome 대신 note API `https://note.com/api/v3/notes/{note_key}`(curl 200, JSON)로 받아 `note_{작성자}_{YYYY-MM}.txt`로 저장한다.
   `data.body`(무료분 HTML)·`price`·`can_read`·`is_limited`·`publish_at`·`user.urlname`을 쓴다. `price`>0이면 무료 도입부만 들어오므로 파일명에 `_free_part`를 붙이고 3번 구매 검토 목록에 올린다.
   `is_limited=true`이고 body가 비면 멤버십 한정 → 제목·링크만 기록(검증 사례 5714·5889, 2026-12).
3. **유료 note 기사**(유료 라인 이후 잠김)는 무료 도입부로 논지를 파악하고, 가치 있어
   보이면 **결과 보고에 제목·작성자·가격·링크를 "note 유료 기사 구매 검토"로 표기**
   — 사용자가 승인하면 구매 진행(결제는 항상 사전 확인). 개인 작성 글이므로
   "신뢰도 낮음~중" 표기.

---
 
## Step 3: 공식 IR 페이지 PDF 다운로드 (★ 핵심 단계)
 
### 3-1. 공식 IR 페이지에서 결산설명자료 PDF 수집

**이 단계가 PDF 자료 수집의 핵심이다.** 대부분의 일본 상장사는 공식 IR 페이지에서 결산설명자료를 PDF로 제공하며, PDF 호스팅은 주로 `irpocket.com` 또는 `eir-parts.net`을 사용한다.

> **네트워크 전제 (매 세션 첫 1회만 확인)**: 클라우드 컨테이너의 egress 정책은 조직·계정마다 다르다.
> `curl -s -o /dev/null -w '%{http_code}' https://pdf.irpocket.com/` 로 1회 판별하고, `000`(CONNECT 403)이면
> **클라우드 curl·WebFetch 경로를 전부 포기하고 Chrome 단독으로 진행**한다. 같은 세션에서 재시도 금지.
> (2026-09 RootN 환경 실측: kabutan / kabuyoho / minkabu / 회사 IR 도메인 / pdf.irpocket.com / tdnet / edinet
> 전부 차단. 데스크톱 로컬 VM도 연결 폴더가 없으면 device_bash 사용 불가 → Chrome이 유일 경로.)
> (2026-12 실측: 같은 클라우드 환경에서 kabutan / kabuyoho / irpocket / 회사 도메인 모두 200 — 정책이 바뀌므로 세션마다 1회 판별을 유지한다.)

**공식 IR 페이지 찾기:**

```
WebSearch → "{회사명} 決算説明会資料 site:{공식도메인}"
WebSearch → "{회사명} IR 決算説明 投資家情報"
```

일반적인 IR 페이지 URL 패턴:
- `https://www.{company}.co.jp/ir/briefing/` — 결산설명회 자료
- `https://www.{company}.co.jp/ir/library/` — IR 라이브러리
- `https://www.{company}.co.jp/ir/result/` — 결산단신

**S3/CloudFront 정적 IR 사이트**: `/ir/`가 HTTP 200인데 0바이트(`Content-Type: application/octet-stream`, `server: AmazonS3`)이고 `/ir/library/` 같은 디렉터리형 경로가 403이면 차단이 아니라 S3 키가 없는 것이다 → 경로 끝에 `index.html`을 붙여 재시도한다(`/ir/index.html`, `/ir/library/index.html`). 이 403을 차단으로 보고 Chrome으로 넘어가지 않는다(검증 사례 3064, 2026-12).

**★결산설명회 페이지가 IR 라이브러리 하위에 없을 때 (흔함)**

회사에 따라 결산설명회 자료가 `library` 계열이 아니라 전혀 다른 경로에 있다.
(실측: NIPPON EXPRESS HD 9147 = `/ja/ir/event/data-room/`. IR資料室에는 決算短信·有報·統合報告書만 있고
설명회 자료는 "IRイベント" 하위에 들어 있었다.)
**IR 라이브러리 목록만 보고 "결산설명자료 없음"이라고 단정하지 말 것.** 아래 2단계로 찾는다.

1) **앵커 텍스트 스캔** — IR 톱·library·event 3개 페이지를 페이지 컨텍스트에서 `fetch`해 DOM 파싱하고,
   링크 텍스트에 설명회 계열 키워드가 있는 것만 뽑는다. 네비게이션만 보면 안 보이는 링크가 잡힌다.

```javascript
const urls = ['/ja/ir/', '/ja/ir/library/', '/ja/ir/event/'].map(p => location.origin + p);
const res = [];
for (const u of urls) {
  const h = await (await fetch(u)).text();
  const d = new DOMParser().parseFromString(h, 'text/html');
  [...d.querySelectorAll('a[href]')].forEach(a => {
    const t = a.textContent.replace(/\s+/g, ' ').trim();
    if (/説明|プレゼン|ファクト|補足|データ|決算/i.test(t))
      res.push(new URL(a.getAttribute('href'), u).href + ' | ' + t.slice(0, 60));
  });
}
JSON.stringify([...new Set(res)].slice(0, 60));
```

2) **후보 URL 일괄 HEAD 판별** — 1)로도 안 나오면 흔한 경로를 한 번에 때려본다 (탭 이동 없이 status만 확인).

```javascript
const base = location.origin + '/ja/ir/';
const cands = ['library/presentation/','library/briefing/','library/settlement/','event/data-room/',
               'finance/presentation/','library/financial/','library/factbook/','event/presentation/'];
const r = [];
for (const c of cands) { try { r.push(c + ' -> ' + (await fetch(base + c)).status); } catch(e) { r.push(c + ' -> ERR'); } }
JSON.stringify(r);
```

**PDF 링크 일괄 추출 (JavaScript 활용):**

Chrome으로 IR 페이지에 접속한 후, `javascript_tool`로 모든 PDF 링크를 한 번에 추출한다.

> **전처리**: 일본 IR 페이지는 연도별 아코디언(`<details>`)으로 과거 자료를 접어두는 경우가 매우 많다.
> 접힌 상태에서는 링크가 DOM에 있어도 누락되기 쉬우므로, **추출 전 모두 펼친다**:
> `document.querySelectorAll('details').forEach(d => d.open = true);`
> 펼치기 전후로 추출 건수를 비교해 차이가 크면 아코디언이 원인이다. (실측: NXHD 9147은 펼치기 전 0건 → 펼친 후 111건)
> 탭(연도·자료 종류)을 클릭해야 링크가 DOM에 들어오는 라이브러리도 있다(검증 사례 2782 `/corp/ir/library/resultdata/`, 2026-12) → 탭을 차례로 클릭한 뒤 추출한다.

```javascript
document.querySelectorAll('details').forEach(d => d.open = true);
const links = document.querySelectorAll('a[href$=".pdf"]');
const results = [];
links.forEach(l => {
  const parent = l.closest('li') || l.closest('tr') || l.parentElement;
  const text = parent ? parent.textContent.trim().substring(0, 120) : l.textContent.trim();
  results.push({ href: l.href, text: text });
});
JSON.stringify(results);
```

eir-parts.net 호스팅인 경우 (Nomura Micro Science 등):
```javascript
const links = document.querySelectorAll('a[href*="eir-parts.net"]');
const urls = [];
links.forEach(l => urls.push(l.href));
JSON.stringify([...new Set(urls)]);
```

**curl로 PDF 다운로드 (Bash):**

```bash
cd /sessions/.../mnt/outputs/{종목폴더}/
curl -sL -o "ir_presentation_YYYY-MM_설명.pdf" "{PDF_URL}"
head -c4 ir_presentation_YYYY-MM_설명.pdf  # %PDF 이면 정상 (HTML 404 페이지 걸러내기)
```

- curl로 받은 HTML에서 링크를 뽑을 때 상대 href(예: `session/main/...pdf`)는 사이트 루트가 아니라 **그 페이지 URL** 기준으로 `urllib.parse.urljoin(page_url, href)` 한다. 루트 기준으로 붙이면 HTML 404(약 28KB)가 온다(검증 사례 4901 presentations/session 페이지, 2026-12). 브라우저 JS의 `a.href`는 이미 절대 URL이다.

주요 PDF 호스팅 도메인 (curl 다운로드 가능 확인됨):
- `pdf.irpocket.com` — 오르가노 등 다수 기업 사용
- `ssl4.eir-parts.net` — 노무라마이크로 등 사용
- `finance-frontend-pc-dist.west.edge.storage-yahoo.jp` — Yahoo Finance 경유 공시

**수집 대상 자료 (최근 2년):**
- 결산설명회자료 (決算説明会資料) — 매 반기/통기마다
- 결산보충자료 (決算補足資料) — 매 분기
- 질의응답 요약 (質疑応答要旨) — 있으면 수집 (투자 인사이트 풍부)
- 결산단신 (決算短信) — 최신 1~2개만
- **Supplemental Financial Data (Excel) — 매 분기.** 결산설명 라이브러리(`/ir/library/`, `/ir/briefing/`) 하위가 아니라 **IR 톱페이지(`/ir.html`)의 IR News 피드나 `presentation.html`에 `[XLS]` 아이콘으로 걸려 있는 경우가 많다.** 라이브러리 목록만 보고 "Excel 없음"이라 단정하지 말고, 톱페이지 뉴스 피드·presentation 페이지의 첨부 아이콘까지 확인한다. (검증 사례: Sansan은 분기별 `Supplemental Financial Data for Qx FYxxxx.xlsx`를 톱페이지 피드로 제공)
- 適時開示 타임라인(2년) — 회사 IR 뉴스 RSS(`rss.php`, `/feed/` 등)나 전량 피드 JSON이 있으면 TDnet보다 먼저 1차 인덱스로 쓴다. 날짜·제목·PDF 링크가 한 번에 나온다(검증 사례 8056, 2026-12: RSS 619건 중 2년치 59건. 3064는 `/js/json/ir_release.json`). WordPress NEWS 피드는 §3-1g, 회사 사이트 접근 불가면 §3-1h.
- **소형 적시공시 번들**: 1~5p 공시(지배구조 이벤트·자사주·CG보고서·배당·업적수정·자회사)는 `qpdf --empty --pages a.pdf b.pdf … -- bundle.pdf`로 유형별 1개 PDF로 묶고, 수록 순서를 적은 index txt를 같이 올린다 — Drive 파일 수와 업로드 호출 수가 준다(검증 사례 5889: 24건 → 4건, 2026-12). 묶은 목록은 수집 요약에도 적는다.

**XLS/CSV 링크 추출 (위 PDF 추출과 별도로 톱페이지·presentation 페이지에서 1회 실행):**

```javascript
const links = document.querySelectorAll('a[href$=".xlsx"], a[href$=".xls"], a[href$=".csv"], a[href$=".zip"]');
const results = [];
links.forEach(l => {
  const parent = l.closest('li') || l.closest('tr') || l.parentElement;
  results.push({ href: l.href, text: parent ? parent.textContent.trim().substring(0, 120) : l.textContent.trim() });
});
JSON.stringify(results);
```

아이콘이 이미지·의사요소로 렌더되어 확장자가 href에 없을 수 있다. 위 셀렉터가 0건이면 `a[href*="xls"], a[href*="excel"], a[href*="supplement"]` 로 한 번 더 훑고, 그래도 0건이면 "Excel 없음"으로 기록한다.

**Euroland 대체 (xlsx·csv 0건일 때)**: '業績・財務情報 > チャートジェネレーター'가 Euroland Interactive Analysis iframe(`asia.tools.euroland.com/tools/ia/?companycode=<code>`)이면 그 HTML(curl 200)에 연간·분기 재무·세그먼트·지역 데이터가 `LevelZeroItems : [...]` JSON으로 통째 임베드돼 있다. 브라우저 없이 처리한다:
- `<code>`는 iframe src에서 읽는다(예: `jp-fji`).
- `LevelZeroItems` 다음 `[` 위치부터 `json.JSONDecoder().raw_decode`로 파싱 → `Series`/`ChildSeries`를 평탄화 → xlsx(시트 '年間', '四半期'), 파일명 `ir_financial_data_euroland_YYYYMMDD.xlsx`.
- 수집 기록 표기: `없음(확인) → Euroland 대체 수집`. 검증 사례(2026-12) 4901: 데이터북 Excel 미제공, 이 경로로 세그먼트 분기 영업익까지 확보.

**파일명 규칙:**
```
ir_presentation_YYYY-MM_FYxxxx_설명.pdf
ir_qa_YYYY-MM_FYxxxx_질의응답.pdf
ir_supplement_YYYY-MM_FYxxxx_보충자료.pdf
ir_tanshin_YYYY-MM_FYxxxx.pdf
ir_supplemental_data_YYYY-MM_FYxxxxQx.xlsx
```

### 3-1b. ★월차 매출·물량 KPI 페이지 (선행지표 — 확인)

결산설명 자료만 받고 끝내지 말 것. 상당수 일본 기업이 **월차(月次) 데이터를 IR 사이트에 상설 공개**하며,
이것이 growth delta 판정의 1차 선행지표가 된다. `peer-momentum-screener`(선행지표 growth delta 판정 기준)가
그대로 소비하는 입력이므로 수집 단계에서 확보해 둔다.

확인할 경로 (IR 톱의 "財務・業績" 또는 "月次" 계열 하위):
- `/ir/finance/monthly/` — 월차 매출고 (사업부문별 전년동월비). 통상 PDF 월 1건
- `/ir/finance/airfreight*`, `/ir/finance/marine*`, `/ir/finance/sky*` — 물류·해운의 취급물량
- 소매·외식이면 기존점 매출, 장비면 수주/BB비 — 업종별로 명칭이 다르므로 "月次""取扱実績""受注" 키워드로 탐색

처리:
1. 최근 24개월치 PDF를 §5의 JSZip 일괄 다운로드로 확보 (`monthly_YYYY_MM.pdf`)
2. **최신 1건만** pdf.js로 텍스트 추출해 `leading_indicators_*.txt`에 표로 정리. 12월분 PDF 하나에 당기·전기 12개월이 다 들어 있는 회사가 많다 — 그때는 3년치 표를 연말 PDF 2개 + 최신 1건(3파일)만 파싱해 만든다(나머지는 보관용). curl 경로면 `pdftotext -layout`으로 '当期/前期/営業日数/新規顧客' 행을 읽는다(검증 사례 3064, 2026-12).
3. 요약에는 **YoY 수준이 아니라 YoY의 가속/감속(2차 미분)** 을 적는다.
   예) "日本発 항공 1Q +112% → 2Q +110% → 7·8월 +125% = 가속"
4. 회사가 "경영계획 KPI에 대응한다"고 주석을 단 지표는 ★표기 — 회사 스스로 책임지는 숫자다
5. YoY 외에 2년 누적(복리) 기존점 성장률을 같이 적는다 — 고베이스·저베이스 직후에는 YoY 부호 전환이 기저효과뿐인 경우가 많다.
6. 영업일수가 공시되면 일당 YoY를 같이 계산한다 — 명목 YoY와 차이가 크다.
7. 월차 개시 종료 공지('月次業績開示…終了' 등)를 grep해 있으면 수집 요약 맨 위에 적는다.

> 실측(A사): 월차에서 주력 국내 사업 물량은 전부 마이너스인데 세그먼트 이익은 증익 계획
> → "증익은 물량이 아니라 가격개정"이라는 결론이 월차 하나로 검증됐다. 이런 교차검증이 이 단계의 목적이다.

### 3-1c~3-1f. 위젯형 IR 라이브러리 (판별 순서 → references/ir_widgets.md)

IR 라이브러리 정적 HTML에 PDF 링크가 0건이면 페이지 소스를 다음 순서로 판별하고, 해당 위젯 절차는 `references/ir_widgets.md`의 같은 절 번호를 읽는다(순서·URL 패턴이 결과를 좌우하므로 절차는 그대로 따른다).
1. `WllIrLibrary`·`xj-storage`·`XjStorageLoaderLibrary` → §3-1c (xj-storage / Wizlabo)
2. `irpocket.com/{code}/irpocket/loader_*.js` → §3-1d (irpocket)
3. eir-parts JS 위젯(`eir-parts.net`) → §3-1e (eir-parts)
4. `azcms.ir-service.net` JSONP → §3-1f (azcms)

### 3-1g. 회사 웹 NEWS (목록 1회 + WordPress RSS) — 적시공시 밖 이벤트

WordPress가 아니어도 회사 NEWS 목록(예: `/ja/news.html`)을 1회 훑는다. IR 뉴스와 별도 페이지인 경우가 많고, 생산계획·자회사 매각·거점 신설이 여기에만 있다. 비철·소재 종목은 '地金生産計画'(4월·10월 공표, 전기 실적 포함)을 수집한다 — P×Q의 Q 입력이다. 실측(5714, 2026-12): 適時開示만 훑어 회사 뉴스 전체를 놓쳤다.

회사 NEWS가 WordPress면 `/news/feed/?paged=N` RSS를 N=1부터 빈 페이지까지 받아 2년치를 일괄 인덱싱한다(제품 출시·전시회·재해/조업 공지 등 TDnet에 안 나오는 이벤트). 제목·날짜·링크만 `news_index.txt`에 남긴다. 실측: 6941, 2026-11.

### 3-1h. 회사 IR 사이트 접근 불가 시 — TDnet·EDINET 폴백

- **증상**: 회사 도메인이 클라우드 curl·데스크톱 VM curl 모두 connection reset(`000`)이고 Chrome 이동도 응답이 없다(검증 사례 5889, 2026-12).
- **適時開示**: Kabutan 종목별 개시 목록 `https://kabutan.jp/stock/news?code={code}&nmode=3&page=N`(N=1..8 ≈ 2년, curl 200)을 파싱해 `<time datetime>`과 href `kabutan.jp/disclosures/pdf/{YYYYMMDD}/{docid}/`를 뽑는다 → PDF 실주소 `https://tdnet-pdf.kabutan.jp/{YYYYMMDD}/{docid}.pdf`(클라우드 curl 200). `https://kabutan.jp/disclosures/?code=`는 code를 무시하고 전체 시장 목록을 주므로 쓰지 않는다. 영문 중복(제목이 영문 대문자로 시작)은 빼고, 출점 공시는 PDF 대신 목록 txt로 남긴다.
- **有報·半期**: EDINET API v2 `documents.json`을 제출 예상 기간(有報는 결산월 +3개월 말, 半期는 반기말 +45일 전후)만 일별 조회해 `(x.get('secCode') or '') == '{code}0'`으로 docID를 찾고(`secCode`는 null일 수 있다) `/api/v2/documents/{docID}?type=2`로 PDF를 받는다(5889: 4건 1회 성공).

### 3-2. CapIQ transcripts — transcript 1차 소스 (Chrome 가용 시)

Chrome에 CapIQ 로그인 상태면 `capiq-collector` §2-2 절차로 earnings call transcripts
최근 2년치(Q&A 포함)를 다운로드한다 → `IR/transcripts/`. ログミー가 커버하지 못하는
중소형·B2B 종목도 CapIQ에는 있는 경우가 많다.
- CapIQ에 없으면: §3-1의 질의응답 PDF(質疑応答) → §3-3 ログミー 순으로 fallback.
- 회사 materials 페이지에 'スクリプト付き'로 `www.magicalir.net/{code}/slideshow/{id}/html/01.html` 링크가 있으면, 01.html 한 페이지에 전 슬라이드 제목과 발표 스크립트 전문(n/총장수 구분)이 들어 있다 → curl 200, BeautifulSoup `get_text`로 `ir_script_YYYY-MM_FYxxxx.txt` 저장(브라우저·자막 불필요, 신뢰도 별). 공식 質疑応答 PDF와 합치면 CapIQ·ログミー transcript를 대신한다(검증 사례 5714, 2026-12: 5회분).
- 이미 확보한 분기는 재수집하지 않는다.

### 3-3. ログミーFinance (finance.logmi.jp) — 결산설명회 서면 기록 (CapIQ 없을 때 fallback)
 
> **실전 결과**: ログミーFinance 커버리지는 대형주·인기주에 편중되어 있다. 중소형주·B2B 기업은 최근 2년 transcript가 없는 경우가 대부분이다. **공식 IR PDF 확보를 우선하고, 시간이 남으면 시도**한다.

```
WebSearch → "{회사명} site:finance.logmi.jp 決算説明会"
```
 
최근 2년치 결산설명회 기사가 있으면:
1. 각 기사의 URL을 수집
2. Chrome으로 열어 `get_page_text`로 전체 텍스트를 추출
3. `transcript_YYYY_Q{n}.txt` 형식으로 저장

> **주의**: `get_page_text`가 타임아웃(45초)되면 `read_page`를 대신 사용한다.

- 회사 `irmovie.html` 등에 logmi 기사 링크가 모여 있는 경우가 많다 → 검색보다 먼저 스캔한다.
- curl 200으로 받을 수 있으나 본문은 'ここから先は会員登録(無料)で' 이후 잘린다(전반부+일부 Q&A). 'もっとみる' 이후 푸터는 지우고 파일 상단에 `partial`을 표기한다.
- Chrome이 ログミー에 로그인된 상태면 기사 탭 1개에서 같은 출처 `fetch('/articles/{id}')`로 여러 회차의 전문과 Q&A를 한 번에 받는다(검증 사례 2183, 2026-12: 5회분).
- ログミー 회사 페이지 ID는 종목코드가 아니다(5889 → `/companies/4218`, `/companies/5889`는 404). 기사 1건 HTML의 `/companies/숫자` 링크나 `site:finance.logmi.jp` 검색 결과에서 ID를 얻는다(2026-12).
- TDnet에 '決算説明書き起こし公開' PDF를 올리는 회사가 있다 — 25~35p면 전문, 1p면 ログミー 링크 고지뿐이므로 페이지 수로 판별한다(검증 사례 5889 1Q·3Q, 2026-12).
 
---
 
## Step 4: 리서치 리포트 수집

### 4-0. 셀사이드 갭 점검 기준 — 회사 アナリスト・カバレッジ 페이지

회사 IR에 'アナリスト・カバレッジ'(커버 증권사 목록) 페이지가 있으면 1회 확인해 **커버 증권사 vs 보유 리포트**를 대조하고, 빠진 증권사를 결과 보고에 갭으로 적는다(기준일 표기 포함). 없으면 skip. 예: SWCC(5805) `/jpn/ir/stock/analyst_coverage.html`.

회사 IR 뉴스에 '○○によるアナリストレポート公開のお知らせ'(스폰서드 리서치)가 있으면 그 뉴스 페이지의 PDF 링크를 받아 `리서치/`에 `report_{발행사}_{YYYY-MM}.pdf`로 저장하고 "회사 비용 리포트, 신뢰도 중"으로 표기한다(검증 사례 6544, 2026-12: 3건).
 
### 4-1. Shared Research (sharedresearch.jp) — 기관급 분석 리포트
 
Shared Research는 약 250개 일본 상장사에 대한 독립적인 기업 분석 리포트를 제공한다. 기관투자자급 품질이며, 무료 계정으로 열람·PDF 다운로드 가능하다.

**커버리지 확인:**
```
WebSearch → "{회사명} site:sharedresearch.jp"
```
`sharedresearch.jp/{ja,en}/companies/{종목코드}` 페이지는 **미커버 종목에도 존재**하므로 URL 존재만으로 커버로 판정하지 않는다(2026-10 SWCC 5805 요약에서 오판). 페이지 HTML의 `window.state.reportContent`가 null이고 `company.coverageInitiatedAt`도 null(status `DRAFT`)이면 `커버리지 없음(확인)`, 본문이 있으면 커버.

**로그인 전에 임베드 본문부터**: `https://sharedresearch.jp/ja/companies/{code}` 페이지 HTML(curl 200, 약 3.7MB)에 리포트 본문 HTML이 JSON 문자열로 통째 임베드돼 있다(로그인 불필요). 가장 긴 JSON 문자열을 `json.loads` → BeautifulSoup으로 텍스트화하면 전문을 얻는다(3040: 약 14만 자). 회사 IR 사이트에 SR 리포트 링크가 있어도 이 임베드 경로를 먼저 쓴다(3046, 2026-12: `reportContent` 1개 문자열 1.5MB HTML에서 약 21만 자). PDF 다운로드·로그인은 이 경로가 실패할 때만.

**로그인 절차 (★ React 사이트이므로 특별한 처리 필요):**

1. Chrome에서 `https://sharedresearch.jp/ja/login` 으로 이동
2. `form_input`으로 이메일·비밀번호 입력
3. **React 호환 방식으로 값 설정** (일반 form_input만으로는 React state가 업데이트되지 않을 수 있음):

```javascript
const nativeInputValueSetter = Object.getOwnPropertyDescriptor(
  window.HTMLInputElement.prototype, 'value').set;
const emailInput = document.querySelector('input[placeholder="Eメール"]');
const pwInput = document.querySelector('input[type="password"]');

nativeInputValueSetter.call(emailInput, '{이메일}');
emailInput.dispatchEvent(new Event('input', { bubbles: true }));
emailInput.dispatchEvent(new Event('change', { bubbles: true }));

nativeInputValueSetter.call(pwInput, '{비밀번호}');
pwInput.dispatchEvent(new Event('input', { bubbles: true }));
pwInput.dispatchEvent(new Event('change', { bubbles: true }));

document.querySelector('button[type="submit"]').click();
```

4. 로그인 성공 시 `https://sharedresearch.jp/en/dashboard`로 리다이렉트됨
5. 실패 시 "メールアドレス／パスワードが無効" 에러 표시 → 사용자에게 비밀번호 확인 요청

**리포트 다운로드:**

1. `https://sharedresearch.jp/en/companies/{종목코드}` 로 이동
2. 페이지 우측 하단의 초록색 **"Download"** 버튼 클릭
3. "Your PDF is now ready and downloading" 확인 모달이 뜨면 성공
4. PDF는 **사용자의 브라우저 다운로드 폴더**에 저장됨 (sandbox가 아님)
5. 커버리지에 없는 종목은 skip

> **계정 정보**: 'RootN API Keys' 시트의 `service = Shared Research` 행(`account` = 로그인 ID, `key_value` = 비밀번호)을 우선 읽는다(`api-key-registry` §1). 시트에 없으면 legacy 위치 Drive `Investment Research/_config/sender.txt`의 Shared Research 항목을 쓰고 "시트 이전 필요"를 flag. **계정·비밀번호를 이 문서에 직접 기재하거나 출력·로깅하지 않는다.**
> 로그인 실패 시 사용자에게 비밀번호 변경 여부 확인 요청
 
### 4-2. CapIQ Aftermarket Research — Shared Research 공백 보완 (Chrome 가용 시)

Shared Research 커버리지(약 250개사) 밖 종목이거나 리포트가 오래됐으면, Chrome에 CapIQ
로그인 상태에서 `capiq-collector` §2-3 절차로 Aftermarket Research 브로커 PDF
(entitlement 범위)를 수집한다 → `리서치/`. 잠긴 리포트는 제목·브로커·날짜만 기록.

### 4-3. FISCO (fisco.jp) — 기업조사 리포트 (선택사항, 수율 낮음)

선택 소스다. FISCO 무료 리포트는 FISCO와 IR 컨설팅 계약을 맺은 기업에만 있고 Bridge Salon(bridge-salon.jp)은 깊이가 얕다 — 다른 소스가 비었을 때만 `WebSearch → "{회사명} FISCO 企業調査レポート PDF"` 1회, 직접 PDF 링크가 없으면 넘어간다.
- 회사 IR의 'フィスコによるショートコメント' 공지 PDF에 web.fisco.jp/platform/market-news/{id} 링크가 있어도 클라우드 curl 403, Yahoo!ファイナンス 경유 링크는 수개월 뒤 404(기사 만료) — 필요하면 Chrome에서만 시도한다(436A, 2026-12).
- **신규 상장(상장 2년 이내) 종목**은 証券リサーチセンター '新規上場会社紹介レポート'(holistic-r.org/adm/wp-content/uploads/{YYYY}/{MM}/{code}{YYMMDD}.pdf, curl 200)를 먼저 찾는다 — 셀사이드 0인 신규상장주의 유일한 제3자 리포트인 경우가 많다. 검색어 `{회사명} 新規上場会社紹介レポート`(436A, 2026-12).

### 4-4. IR Agents 취재노트 (ir-agents.com/media) — IR 1:1 인터뷰 Q&A ★중소형주 핵심 소스

前애널리스트·PM이 상장사 IR과 1:1 취재를 진행하고 문답식 Q&A(取材ノート)로 정리하는
서비스. capacity·share·마진·리드타임 등 IR 콜 수준의 디테일이 담기며, 결산 직후 같은
회사를 반복 취재해 분기 추적이 가능하다. 상당수 자료는 회사가 게시 전 검수하므로
공격적 뉘앙스는 완화될 수 있으나 수치 신뢰도는 높다.

```
취재노트 목록: https://ir-agents.com/media/category/取材ノート/
무료 공개분: https://ir-agents.com/media/tag/完全公開記事/
검색: WebSearch → "{회사명} site:ir-agents.com"
유료회원 안내: https://ir-agents.com/media/paid-membership-info/ (3개월 3,300엔, 가입 https://ir-agents.com/media/register/)
```

> **계정 정보**: Drive `Investment Research/_config/iragents_account.txt` 참조 (RootN
> 계정 보유, 2026-08 가입). **계정·비밀번호를 이 문서에 직접 기재하지 않는다.**
> 잠긴 기사가 있으면 Chrome으로 로그인 후 재시도한다.

절차:
1. 대상 종목의 취재노트 존재 여부를 검색으로 확인 (사이트 내 검색 또는 WebSearch)
2. **완전공개(무료) 기사**는 `get_page_text`로 전문 추출 → `iragents_note_YYYY-MM_{주제}.txt`
3. **유료회원 전용 기사**: Chrome으로 로그인(계정은 위 `_config` 파일) 후 전문 수집.
   로그인해도 잠겨 있으면(유료 플랜 미전환·업종 열람 제한 등) 제목·날짜·링크만
   `수집불가_링크모음.txt`에 기록하고, **결과 보고에 "IR Agents 열람 불가 N건 — 사유"
   형태로 표기**한다. 유료 전환·결제는 사용자 확인 필요.
4. 대상 종목 취재노트가 없으면: 취재 리퀘스트 가능(1회 최대 5개 기업) 사실을 결과
   보고에 언급한다. 리퀘스트 제출 자체는 웹폼 제출이므로 사전 확인 대상.

> **주의**: 경쟁 가능성이 있는 업종 독자는 열람이 제한될 수 있다. 계정 상태(무료/유료)는
> `_config` 파일의 plan 항목이 기준 — 유료 전환이 완료되면 그 파일만 갱신하면 된다.

### 4-5. Kabu Berry Lab · 湘南投資勉強会 — 개인투자자 IR 세미나 Q&A (무료)

기관 커버리지가 없는 중소형주의 경영진·IR Q&A를 무료로 볼 수 있는 소스.
회사가 비용을 내는 공개 IR 행사이므로 홍보 성격을 감안해 **"신뢰도 중"을 명기**하고
쓴다. Q&A 분량은 길고(행사당 질문 ~20개+) 구체적인 편.

```
Kabu Berry: https://kabuberry.com/ (행사 목록) + YouTube "KabuBerry Channel"
검색: WebSearch → "{회사명} Kabu Berry 質疑応答" / "{회사명} site:note.com KabuBerry"
湘南투자회: YouTube "湘南投資勉強会オンライン" + WebSearch → "{회사명} 湘南投資勉強会"
```

절차 (종목당 검색 1~2회로 fail-fast):
1. 대상 종목의 과거 등판 여부를 검색. 없으면 즉시 skip — **중소형주라도 없는 게 정상**
   - WebSearch에 안 잡히는 Q&A 書き起こし가 noteマネー 종목 페이지(§2-6)에만 있는 경우가 있으므로 그 목록도 확인한다(검증 사례 5889, 2026-12).
2. Q&A 전문이 note 등 텍스트로 공개된 경우 → `get_page_text` 추출 →
   `kabuberry_qa_YYYY-MM.txt` / `shonan_qa_YYYY-MM.txt` (참가 회사 IR note에 올라오는
   경우가 많음: 예 `note.com/{회사}_ir`)
3. 영상만 있는 경우 → §4-6(a) 대상 3번으로 넘겨 자막을 시도한다. Agent Reach·연결된 Chrome이 모두 없으면 링크·행사일·제목만 `수집_요약.txt`에 기록한다(음성 인식은 하지 않음).

### 4-6. 영상·X 채널 — YouTube 자막 + X 반응 (보조, 신뢰도 표기)

IR PDF·transcript에 없는 경영진 육성 발언과 시장 반응을 보완한다. 공시·IR 원자료를 대체하지 않으며, 숫자·사실 주장은 원자료로 확인하기 전에는 결론에 쓰지 않는다.

**실행 조건**: 셸에서 `agent-reach`와 `XAI_API_KEY`를 쓸 수 있는 환경(업무 데스크톱 Claude Code·Mac mini)에서는 자막·Grok을 셸로 실행한다. 그 밖의 세션(모바일·클라우드)은 자막을 연결된 Chrome으로 받고((a)의 'Chrome 스크립트 패널'), X는 아래 폴백만 하고 결과 보고에 "데스크톱 재실행 시 X 확인 가능" 1줄을 남긴다.

**(a) YouTube 자막** — 명령·파일 처리·실패 처리는 `value-chain-scan` 스킬 references 폴더의 `industry_video.md` 경로 1을 따른다(로컬 실행 시 형제 스킬 폴더 `../value-chain-scan/`).
- 대상(종목당 최대 8개, 우선순위 순):
  1. 회사 공식 결산설명회·사업설명회 동영상(회사 `irmovie`·IR 이벤트 페이지 링크 → 공식 YouTube 채널). 최근 2년. CapIQ·ログミー 등 텍스트 transcript가 이미 있는 분기만 빼고, 사용자가 따로 말하지 않아도 전부 받아 `IR/`에 저장한다(사용자 지시 2026-12-22). 링크는 회사 IR 목록 JSON·IR 뉴스의 '動画' 항목에도 있다(예: `vspm.irstreet.com` 중계 페이지 HTML 안의 `youtu.be/` 주소)
     - 회사 IR 페이지가 eir-parts 등 JS 위젯이라 WebFetch로 동영상 링크가 안 보이면 キタイシホン `https://kitaishihon.com/company/{code}/ir-meeting`에서 결산설명 동영상 목록을 본다(로그인 없이 열람, 검증 사례 5599, 2026-12).
     - 회사 IR 페이지·キタイシホン에 영상 링크가 없으면 東証IRムービー・スクエア(TSE IR MOVIE SQUARE) YouTube 채널을 본다 — 기관투자자용 결산설명회 영상이 올라온다(`{日本語社名} 決算説明動画 東証IRムービー・スクエア` 또는 채널 내 검색, 검증 사례 5599, 2026-11).
  2. 社長·CFO 인터뷰·IR 대담(日経CNBC·テレ東BIZ·IRTV·日興アイ・アール 등 미디어 채널, 회사 채널). 최근 12개월. 회사 IR 뉴스에 실린 것은 1번과 같이 기본으로 저장한다
  3. Kabu Berry·湘南 등 개인투자자 IR 세미나 영상(§4-5에서 텍스트 Q&A를 못 찾았을 때)
  4. 개인투자자 유튜버의 종목 리뷰. 최근 12개월, 조회수 상위 최대 2개, "신뢰도 낮음"
- 검색어: `{日本語社名} 決算説明会` / `{日本語社名} 社長 インタビュー` / `{코드} 銘柄分析`
- 자막 JSON은 파일로 받고 Python으로 본문만 txt로 저장한다(세션에 통째로 붙이지 않음, 공통 규칙 §14). 파일 첫 줄에 영상 URL·채널·게시일·자막 종류(수동/자동)·신뢰도. 자동자막은 "신뢰도 중 — 숫자·고유명사는 PDF 대조".
- **대상 1번(공식 설명회 영상)에 텍스트 transcript(CapIQ·IR 페이지·ログミー·magicalir)가 없을 때** — 질문지 품질에 바로 영향을 주므로 링크만 남기고 끝내지 않는다. 순서:
  ① 업무 데스크톱·Mac mini: Agent Reach로 YouTube 자막(위 절차).
  ② ①이 안 되는 세션(모바일·클라우드·Agent Reach 실패·429): **Chrome 스크립트 패널** — 클라우드 셸(yt-dlp)과 클라우드 브라우저는 YouTube 봇 확인에 막히므로 연결된 사용자 Chrome(`mcp__claude-in-chrome__*`)을 쓴다. 영상 페이지에서 설명란 '더보기' → '스크립트 표시'를 `javascript_tool`로 누르고, `ytd-transcript-segment-renderer, transcript-segment-view-model`의 텍스트를 모아 머리말(URL·채널·게시일·자막 종류·신뢰도)과 함께 Blob txt로 다운로드한다. 다운로드 폴더가 Drive와 동기화되면 `search_files`로 찾아 `copy_file`로 `IR/`에 넣는다. 한 탭에서 연속 다운로드하면 두 번째부터 저장되지 않으므로 영상마다 새 탭을 쓴다. 본문을 도구로 읽을 때는 article 요소에 넣고 `get_page_text`(max_chars 120000)로 한 번에 받는다. 추출 전에 Chrome 자동번역을 끄고(켜져 있으면 앞부분이 한국어로 섞임), 그래도 번역 확장이 원문을 덮어쓰면 버튼을 누르기 전에 MutationObserver로 삽입 시점의 원문을 저장한다. 영상 제목·종류는 IR 페이지 라벨이 아니라 자막 첫머리로 확인한다(사업설명회 링크가 결산설명회 영상이었던 사례). 봇 확인·로그인 화면이 뜨면 풀지 않고 ③으로 간다(검증 사례 9960 5편·2183 2편, 2026-12). 업무 데스크톱에서 Agent Reach가 없을 때도 이 경로를 쓴다.
  ③ Chrome 연결이 없거나 자막이 없는 영상: 수집 단계 안에서 바로 사용자에게 요청한다. 결과 보고 끝의 비차단 요청으로 미루지 않고, 질문지 작성 전이면 질문지 확정 전에 받는다. 요청 문구에는 영상 제목·URL·게시일·길이와 받는 방법 1줄을 넣는다 — 'Gemini Neon 앱에서 이 영상 transcript를 받아 붙여넣기, 또는 YouTube 영상 아래 …더보기 → 스크립트 표시 → 전체 복사 후 붙여넣기'. Gemini Neon(Gemini 4 Neon 모델)은 사용자가 모바일 Gemini 앱에서 직접 실행하는 경로이고 Claude가 화면을 조작하지 않는다. `agent-delegate`에 gemini 위임이 생기면 그 경로를 먼저 쓴다. 답을 기다리는 동안 다른 수집은 계속한다.
  ④ 사용자가 붙여넣으면 원문(일본어·타임스탬프 포함)에서 추천 영상 목록 같은 페이지 노이즈만 잘라 IR 폴더에 `{Ticker}_{분기}_briefing_script_ja_{YYYYMMDD}.txt`로 저장한다. 신뢰도는 자동자막과 같다.
  - 응답이 없고 오디오를 받을 수 있는 환경이면 `_shared/audio-transcript.md` '오디오·영상 transcript' 경로(음성 인식)로 받는다. 링크·제목·게시일만 기록하는 것은 이것까지 안 됐을 때의 마지막 폴백이다.
- 대상 2~4번이 429·자막 없음이거나 Agent Reach·연결된 Chrome이 모두 없으면 그 영상은 링크·제목·게시일만 `수집_요약.txt`에 기록하고 넘어간다(재시도 1회 이내, 음성 인식 안 함). 자막을 못 받은 2번 영상 URL은 결과 보고의 비차단 요청에 "Gemini Notebook 소스 추가 후보"로 모은다(industry_video.md 경로 2, 공통 규칙 §2 — 사용자가 Notebook 소스로 넣어 분석하는 경로로, 위 Gemini Neon transcript 요청과는 다르다).

**(b) X 반응** — `agent-delegate` §5-2 Grok `x_search`로 종목당 1회(작업당 상한 공유, task id `jprc_{코드}_{YYMMDD}`). Agent Reach의 X 채널(실험·로그인)은 쓰지 않는다.
- 한 프롬프트에 모두: 日本語社名·영문사명·코드·$티커 표기, 기간 최근 3개월(결산 직후면 결산일 전후 2주 강조), 찾을 것 = 회사 공식 계정 공지(신제품·이벤트), 실적·가이던스 반응, 제품·서비스 평판, 주요 논쟁·우려, 영향력 있는 계정의 주장.
- 출력 `x_check_{YYMM}.md`: 회사 공식 / 전문가 의견 / 커뮤니티 추측으로 구분하고 항목마다 게시물 URL·날짜. 커뮤니티 항목은 "신뢰도 낮음". 호출 비용(`cost_usd`)과 이번 달 누계(`month_usd`)를 파일 끝과 결과 보고에 적는다.
- 폴백(Grok 불가 세션): `feed_store`에 이 종목의 x 행이 있으면 그 적재분을 요약에 쓰고 "적재분(기간)"이라고 적는다. 없고 Chrome에 X 로그인 상태면 검색 1~2회(`{日本語社名} OR {코드}`, 최신순. 사명이 스포츠팀 이름 등과 같으면 제품어(半導体·磁石 등)를 AND로 붙인 검색을 먼저)로 상위 게시물만 요약해 같은 파일명으로 저장하고 "폴백(Chrome)" 표기. Chrome X 검색이 1회 멈추면 다시 하지 않고 다른 LLM 요청(`_shared/llm-handoff.md`)으로 넘긴다(클라우드 세션 2회 모두 멈춤, 2026-12). 로그인 안 돼 있으면 skip하고 보고.

**(c) 커뮤니티 게시판** — Yahoo!ファイナンス 掲示板(종목코드별)과 みんかぶ 掲示板. 최근 3개월 상위 글의 논점 요약과 월별 게시물 수 추이를 `board_check_{YYMM}.md`로 남긴다.
- 적재분 먼저: `feed_store`에 이 종목의 community 행이 있으면 그 기간은 다시 받지 않는다(`_shared/collect-upload.md` §1).
- 모두 "신뢰도 낮음". 사실 주장은 1차 자료로 확인하기 전에는 결론에 쓰지 않는다. 작성자 이름은 남기지 않는다.
- Yahoo 게시판 `https://finance.yahoo.co.jp/quote/{코드}.T/forum`은 curl 200이지만 연속 요청하면 500이 난다 — 7초 간격으로 받고, 500이면 간격을 두고 1회만 다시 한다.
- 소스당 1~2회, 막히면 우회하지 않고 사유만 적는다. 게시물 수를 셀 수 없으면 '미확인'으로 둔다.

**연계**: 상품·고객 리뷰(価格.com 등)는 `company-review-collector`, 경쟁사·고객사 경영진 영상은 `value-chain-scan` 2단계가 맡는다. 이 단계에서 중복 수집하지 않는다.
 
---
 
## Step 5: 파일 다운로드 및 정리
 
### 다운로드 방법 (우선순위)
 
0. **경로 판별 (먼저)**: §3-1의 egress 1회 테스트 결과에 따라 갈린다.
   클라우드 curl이 살아 있으면 1번, `000`이면 **곧장 2번(JSZip)** 으로 간다.

1. **Bash curl** (egress 허용 환경에서만): `irpocket.com`, `eir-parts.net`, `storage-yahoo.jp` 호스팅 PDF를 직접 다운로드.
   ```bash
   curl -sL -o "파일명.pdf" "PDF_URL"
   file 파일명.pdf  # 유효성 확인 (196 bytes 등 극소 파일은 실패)
   ```

2. **★Chrome + JSZip 일괄 다운로드 (차단 환경의 표준 경로 — 실전 검증됨)**

   Chrome 페이지 컨텍스트에서 PDF를 `fetch`해 zip 1개로 묶어 **1회만** 다운로드한다.
   개별 파일을 연속 다운로드하면 Chrome이 중간에 차단하므로, 건수가 5건을 넘으면 무조건 이 방식을 쓴다.
  

   - URL은 페이지의 실제 `a.href`를 그대로 쓴다. 경로 조각을 `split()`으로 재조립하면 실호스트가 다른 경우(예: JT 이벤트 PDF가 `/media/news/` 아래) 404가 난다.
   - 사이트에 따라 JSZip blob 저장이 막힌다(jti.co.jp: `a.click()`·실제 클릭 모두 저장 안 됨, 2026-11 3회). 1회 실패하면 PDF 링크 목록만 남기고 사용자 수동 다운로드로 넘긴다.

   ```javascript
   // 1) 라이브러리 로드 (cdnjs 허용 확인됨). 페이지를 navigate하면 날아가므로 그때마다 재로드.
   await new Promise((res, rej) => { const s = document.createElement('script');
     s.src = 'https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js';
     s.onload = res; s.onerror = () => rej('blocked'); document.head.appendChild(s); });

   // 2) window.__ITEMS = [{h: <url>, name: <ASCII 파일명>}, ...] 를 미리 만들어 둔다
   const zip = new JSZip(); const used = {}; const log = [];
   for (const it of window.__ITEMS) {
     let n = it.name;
     if (used[n]) { used[n]++; n = n.replace(/\.(pdf|xls|xlsx)$/, '_' + used[it.name] + '.$1'); } else used[n] = 1;
     try {
       const r = await fetch(it.h);
       if (!r.ok) { log.push('FAIL ' + r.status + ' ' + n); continue; }
       const b = await r.arrayBuffer();
       if (b.byteLength < 2000) { log.push('TOOSMALL ' + b.byteLength + ' ' + n); continue; }  // HTML 리다이렉트
       zip.file(n, b); log.push('OK ' + (b.byteLength / 1024 | 0) + 'KB ' + n);
     } catch (e) { log.push('ERR ' + n + ' ' + e.message); }
   }
   const blob = await zip.generateAsync({ type: 'blob' });
   const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
   a.download = '{영문사명}_{코드}_IR_{YYMMDD}.zip'; document.body.appendChild(a); a.click();
   JSON.stringify({ zipKB: blob.size / 1024 | 0, log });
   ```

   - **툴 출력이 잘려 log 뒷부분을 못 볼 수 있다.** 성공 여부는 `log.filter(x => !x.startsWith('OK'))` 로만
     따로 뽑아 확인하고, 전량 성공이면 실패 목록이 빈 배열로 나온다.
   - 파일명은 ASCII (`ir_qa_FY2026Q2.pdf` 등). 일본어 파일명은 zip 압축 해제 시 깨진다.
   - zip은 사용자의 **Chrome 다운로드 폴더**(Drive 연동 폴더인 경우가 많음)에 떨어진다.
     컨테이너에서는 확인할 수 없으므로 **결과 보고에 "zip N개 → 종목 폴더 IR/에 압축 해제·이동 필요"와 예상 파일명을 고정 문구로 명시**한다(빠지면 자료가 Drive 종목 폴더에 안 들어간 채 끝난다).
   - 데스크톱 브리지(`device_bash`)가 가용하면 다운로드 폴더의 zip을 Drive 동기화 폴더의 종목 `IR/`로 풀어 옮기고, 보고에는 이동 결과만 쓴다.

3. **★pdf.js 텍스트 추출 → Blob 다운로드 (토큰 절약의 핵심)**

   質疑応答要旨·補足資料처럼 텍스트가 본체인 PDF는 브라우저에서 추출한다.
   **추출한 전문을 툴 출력으로 회수하지 말 것** — `javascript_tool` 출력은 언어와 무관하게 약 1,000자에서 잘리므로,
   3만 자짜리 자료를 끌어오려면 30회 이상 호출해야 해서 토큰이 폭증한다.

   ```javascript
   await new Promise((res, rej) => { const s = document.createElement('script');
     s.src = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js';
     s.onload = res; s.onerror = rej; document.head.appendChild(s); });
   pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
   window.__ext = async (url) => {
     const d = await pdfjsLib.getDocument({ url }).promise; let o = '';
     for (let i = 1; i <= d.numPages; i++) {
       const tc = await (await d.getPage(i)).getTextContent();
       let last = null, line = ''; const lines = [];
       tc.items.forEach(it => { const y = Math.round(it.transform[5]);
         if (last !== null && Math.abs(y - last) > 3) { lines.push(line); line = ''; }
         line += it.str; last = y; });
       lines.push(line); o += '\n--- p' + i + ' ---\n' + lines.join('\n');
     }
     return o;
   };
   ```

   회수 규칙:
   - **전문** → `Blob` 다운로드로 사용자 폴더에 직접 떨군다 (`{코드}_QA_all.txt` 등). 컨텍스트를 거치지 않는다.
   - **툴 출력으로는 구조만** 가져온다 — 섹션 헤딩, `Q\d+` 문항 머리 40~60자, 핵심 수치 1줄.
     예: `[...c.matchAll(/Q\d+[．.](.{0,50})/g)].map(m => m[1])`
   - 표 형식 슬라이드는 페이지 단위로 키워드 필터링해 필요한 페이지만 본다
     (`if (/欧州/.test(body) && /事業利益/.test(body))`).

4. **텍스트 추출 저장**: Chrome `get_page_text`로 페이지 내용을 `.txt`로 저장. (Kabutan 재무, 컨센서스 등)

5. **링크 수집**: 위 방법 모두 불가 시 `수집불가_링크모음.txt`에 URL·설명·접근불가 사유를 정리. '수집 불가'로 판단하기 전에 `_shared/collect-upload.md` §1 수집 경로 우선순위(웹 서비스는 Chrome까지, 화면 조작은 데스크톱 앱 전용)를 확인하고, 항목마다 화면 조작 가능 여부를 적는다.

> **중요**: curl로 다운받은 PDF는 `file` 명령으로 확인한다. 200 bytes 미만이면 HTML 리다이렉트 응답일 가능성이 높으므로 다른 URL을 시도한다. JSZip 경로에서는 위 코드의 `byteLength < 2000` 가드가 같은 역할을 한다.
 
### 파일명 규칙
 
```
[EnglishName]_[종목코드]_[자료유형]_[YYYY-MM]_[FY정보]_[설명].[확장자]
```
예: `ExampleCo_0000_tanshin_2027-01_FY2027Q3.pdf`. 이름만으로 종목을 찾을 수 있게 새 파일에 붙이고, 기존 파일 이름은 바꾸지 않는다.
 
자료유형 이하 부분의 예시(앞의 사명·코드는 생략):
- `consensus_kabuyoho.txt` — 株予報Pro 컨센서스 데이터
- `consensus_minkabu.txt` — Minkabu 컨센서스 데이터
- `financials_kabutan.txt` — Kabutan 재무 데이터 (통기+분기+CF+BS)
- `shikiho_6758.txt` — 四季報 독자예상·기자 코멘트·대주주
- `iragents_note_2026-05_北米PDU.txt` — IR Agents 취재노트
- `kabuberry_qa_2026-02.txt` / `shonan_qa_2025-11.txt` — 개인투자자 IR 세미나 Q&A
- `transcript_yt_2025-11_FY2026_1H.txt` — 공식 설명회 동영상 자막 (§4-6)
- `yt_interview_2026-03_nikkeicnbc.txt` / `yt_review_2026-05_{channel}.txt` — 인터뷰·개인투자자 리뷰 자막 (§4-6)
- `x_check_2612.md` — Grok X 반응 요약 (§4-6)
- `ir_presentation_2025-11_FY2026_1H説明会.pdf` — 결산설명회자료
- `ir_presentation_2025-05_FY2025決算.pdf` — 통기 결산설명회자료
- `ir_qa_2025-05_FY2025質疑応答.pdf` — Q&A 요약
- `ir_supplement_2026-02_FY2026_3Q.pdf` — 분기 보충자료
- `ir_tanshin_2026-02_FY2026_3Q.pdf` — 결산단신
- `ir_individual_investor_presentation.pdf` — 개인투자자 설명자료
- `monthly_2026_08.pdf` — 월차 매출 리포트 (§3-1b)
- `leading_indicators_volume.txt` — 월별 취급물량·월차 매출 YoY 정리 (§3-1b)
- `segment_guidance_FY2026.txt` — 세그먼트별 가이던스 vs 전기 실적 + 환율 특수요인 분해
- `capital_allocation_*.txt` — 자본배분·주주환원 계획 (자사주·정책보유주 축소·자산매각)
- `qa_agenda_FY20XX-FY20YY.txt` — 질의응답 논점 지도 (전문은 Blob 다운로드본에 위임)
- `수집_요약.txt` — 개별 종목 수집 요약
- `수집불가_링크모음.txt` — 다운로드 불가 자료의 링크 목록

zip 및 브라우저 직접 다운로드분 (사용자 다운로드 폴더 — 컨테이너에서 확인 불가하므로 보고에 명시):
- `{영문사명}_{코드}_IR_{YYMMDD}.zip` — IR PDF·Excel 일괄
- `{영문사명}_{코드}_monthly_{YYYY}-{YYYY}.zip` — 월차 리포트 일괄
- `{코드}_QA_FY20XX-FY20YY_all.txt` / `{코드}_{분기}_supplement_raw.txt` — pdf.js 추출 전문
 
### 최종 폴더 구조 (실전 예시)
 
```
オルガノ_6368_2604/                   ← 13개 파일
├── consensus_kabuyoho.txt
├── consensus_minkabu.txt
├── financials_kabutan.txt
├── ir_presentation_2024-05_FY2024決算説明会.pdf
├── ir_presentation_2024-11_FY2025_1H説明会.pdf
├── ir_presentation_2025-05_FY2025決算説明会.pdf
├── ir_presentation_2025-11_FY2026_1H説明会.pdf
├── ir_qa_2024-11_FY2025_1H質疑応答.pdf
├── ir_qa_2025-05_FY2025質疑応答.pdf
├── ir_qa_2025-11_FY2026_1H質疑応答.pdf
├── ir_individual_investor_presentation.pdf
├── ir_tanshin_2025-05_FY2025.pdf
├── ir_tanshin_2025-10_FY2026_2Q.pdf
└── 수집_요약.txt

전체_수집_요약_2604.txt               ← 여러 종목 수집 시 루트에 생성
```
 
### 자료 색인·근거 요약
업로드가 끝나면 `_shared/source-index.md` A절대로 `source_index_…`와 `evidence_summary_…`를 만든다(표는 `scripts/source_index.py build`). ir-research-pipeline 안에서 불렸으면 Phase 2가 만들므로 여기서는 건너뛴다. `수집_요약.txt`에는 '이후 갱신은 source_index·evidence_summary 참조' 한 줄을 넣는다.

---
 
## Step 6: 결과 보고
 
작업 완료 후 사용자에게 간결하게 보고한다:
 
```
## 일본 종목 리서치 자료 수집 결과: {종목명} ({종목코드})
판단 전 빈칸: 경쟁사·파트너·촉매 일정 가운데 조사하지 않은 것(없으면 '없음 — 셋 다 확인')
 
### 컨센서스 요약
- 애널리스트 수: N명
- 평균 목표주가: ¥XX,XXX
- 컨센서스 레이팅: 매수/중립/매도
 
### 수집 완료된 자료
| # | 파일명 | 소스 | 유형 | 기간 |
|---|--------|------|------|------|
| 1 | ... | ログミー | Transcript | 2025 Q3 |
 
### 다운로드 불가 (링크 제공)
| # | 자료명 | 소스 | 링크 | 사유 | 화면 조작(가능-앱명/불가/미테스트) |
|---|--------|------|------|------|------|
- (egress 차단 클라우드 세션) PDF 원본 미업로드 — 데스크톱에서 `ir-collertor`로 {종목코드}를 실행해 {종목 폴더 링크}/IR/에 수집 필요
 
### 영상·X (§4-6)
- 자막 확보 N건(경로: Agent Reach / Chrome 스크립트 패널 / Gemini Neon / 사용자 제공 / 음성 인식) / 사용자에게 요청한 영상 목록 / 링크만 M건(사유: 429·자막 없음·실행 환경) / Gemini Notebook 추가 후보 URL(Neon 요청과 별개)
- X 확인: Grok / 폴백(Chrome) / skip — 비용 $X (이번 달 누계 $Y)

### 레지스트리 승격 후보
- 소스 / URL / 이유 (없으면 '없음')

### 유료 소스 구독 검토 (해당 시)
- IR Agents 유료 취재노트 N건 존재 (3개월 3,300엔) — 링크 목록
- note 유료 기사 구매 검토 — 제목·작성자·가격·링크 (kabuyomi 경유 발견분)
 
### 저장 위치
{폴더 경로}
```
 
- '판단 전 빈칸'은 매수 판단에 쓰는 줄이라 맨 위에 둔다. 아래 '미실행'·'다운로드 불가' 목록에만 적지 않는다(`_shared/prebuy-check.md` 4가 이 줄을 읽는다).
- 제약 종목은 핵심 약물마다 파트너가 스폰서인 시험을 약물명으로 한 번 더 찾는다(회사명으로만 찾으면 파트너 주도 시험이 빠진다). 못 했으면 빈칸에 올린다.

`수집_요약.txt` 파일에도 동일한 내용을 저장하여 나중에 참조할 수 있도록 한다.
 
---
 
## 주의사항
 
- 수집 기간: **최근 2년** (현재 날짜 기준)
- CAPTCHA/로봇 차단 시 무리하게 우회하지 않고 링크만 제공
- Shared Research는 사용자가 Chrome에서 로그인 상태여야 리포트 접근 가능
- FISCO는 무료 공개분만 수집 (유료 리포트는 링크만 안내)
- 여러 종목은 순차 처리 (종목별로 Step 0~6 반복)
- 일본어·한국어·영어가 혼용될 수 있으므로 검색어를 다양하게 시도
- 유료 서비스 신규 구독·결제·취재 리퀘스트 제출은 자동 진행하지 않는다 — 필요성만 보고하고 사용자 확인 후 진행 (기존 구독분 로그인·수집은 자동 진행)
- 직접 IR 미팅 확보(1:1·그룹)는 이 스킬 범위 밖 — `ir-meeting-request-jp` 스킬 또는 みんせつ(기관 등록) 경로를 안내
- 영상 자막·X 게시물은 해석·가설 자료다. 다운스트림(노트·질문지)이 결론에 쓰기 전에 공시·IR 원자료로 확인하도록 파일 머리에 신뢰도를 적는다.
 
## 트러블슈팅

단계가 실패했을 때만 `references/troubleshooting.md`를 읽는다(증상별 대처 목록).

## 검증된 IR 사이트 도메인 목록

`references/ir_domains.md`를 대상 종목코드로 grep해서 해당 행만 읽는다(예: `grep "| 6254 |" references/ir_domains.md`). 행이 없으면 §3-1 일반 절차로 찾고, 새로 검증한 도메인은 그 표에 행을 추가한다.
