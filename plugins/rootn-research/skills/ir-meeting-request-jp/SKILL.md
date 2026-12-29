---
name: ir-meeting-request-jp
version: 261222
description: "일본 상장사 IR 미팅 요청 메일(일본어+영어)을 작성해 Gmail 임시보관함에 저장하는 스킬. 회사명·4자리 코드로 IR 이메일을 찾고, 웹폼 전용이면 ir-webform으로 진행. 트리거: 일본 IR 미팅 요청, 일본 회사 미팅, JP IR meeting, 일본 기업탐방, 7203T 같은 코드와 미팅 요청. 여러 회사면 회사별 반복."
---

# 일본 상장사 IR 미팅 요청 이메일 자동 작성 스킬

> **공통 규칙**: 작업 시작 전 `_shared/common-rules.md`(로컬 실행 시 스킬 폴더 기준 `../_shared/common-rules.md`)를 읽고 전 구간에 적용한다 — fail-fast, 자동진행/사전확인, ASCII 파일명, 드라이브 3점 검증, 신뢰도 표기, 수집기간 기본 2년. 그리고 **태스크 완료 후 스킬 피드백 루프(§12)**: 최종 산출물 전달 직후(태스크 단위 1회) 새로 확인된 소스·URL·우회법, 반복된 실패 패턴, 사용자가 수동으로 고친 부분을 점검한다. 개선점이 있으면 수정 지시 txt를 Drive `Skill/` 폴더에 남긴다(SKILL.md 수정은 업무 데스크톱 Claude Code만 SSOT repo claude-skills-2에서 한다). 없으면 "스킬 업데이트 없음" 한 줄로 종료한다.

 
## 개요
 
이 스킬은 RootNGlobal Investors가 일본 상장사 IR 담당자에게 미팅을 요청하는 이메일을 자동으로 작성하고 Gmail 임시보관함에 저장한다. 이메일은 영어와 일본어를 병기하여, 영문 IR 담당자와 일본어만 사용하는 담당자 모두 읽을 수 있도록 한다.
 
## 워크플로우
 
### Step 0: 기존 발송 이력 확인

IR 이메일을 찾기 전에 같은 회사로 보낸 요청이 있는지 Gmail에서 확인한다.
- 검색: `in:sent subject:(IRミーティング OR "IR Meeting Request") ({회사 도메인} OR {会社名} OR {Company Name})` — 도메인을 아직 모르면 회사명으로 먼저 검색.
- 이력이 있으면 신규 메일·웹폼 대신 그 스레드에 follow-up 답장 초안을 만든다(`create_draft`의 `replyToMessageId` = 마지막 발송 메시지 ID, to·cc는 원 메일과 동일, 본문은 원 요청을 상기시키는 짧은 일본어+영어 리마인드).
- 보고에 1줄: 마지막 발송일·답장 없음 경과일, 반송(mailer-daemon) 여부. 반송된 주소는 쓰지 않고 Step 1에서 새 주소를 찾는다.
- 반송 없이 나간 수신 주소는 Step 1의 0순위 IR 이메일 소스다(사례: Soliton 3040은 이전 발송 주소가 있었는데 웹 검색에서 못 찾아 웹폼으로 우회했다).
- 무응답이 5영업일 이상이고 그 수신 주소가 IR 전용이 아니었으면(pr@·info@ 등) follow-up 초안 전에 Step 1의 'IR 전용 주소가 아닐 때' 탐색을 먼저 한다. 더 나은 경로가 없으면 같은 스레드 재요청 초안과 함께 전화·증권사 경로를 제안한다.

### Step 1: 회사 식별 및 IR 연락처 찾기
 
사용자가 일본 회사명(한국어, 영어, 일본어 모두 가능) 또는 4자리 종목코드를 제공하면, 먼저 해당 회사의 정식 영문명과 일본어명을 확인한 뒤 IR 담당 이메일을 검색한다.
 
**회사명 확인:**
- 종목코드가 주어진 경우: 웹 검색으로 해당 종목코드의 회사명(영문 + 일본어)을 확인
- 한국어 회사명이 주어진 경우: 정식 영문명과 일본어명을 웹 검색으로 확인
- 사용자가 "T"를 붙이는 경우(예: 7203T)는 도쿄증권거래소 종목을 의미하며, 숫자 부분만 종목코드로 사용
 
**IR 이메일 검색 전략** — 0을 먼저 보고, 1~6은 병렬로 수행한다(사용자 결정: 공시 DB·IR 자료 확인은 최후 수단이 아니라 병렬). 확인된 IR 이메일이 하나라도 나오면 탐색을 마친다.

0. **Gmail 발송 이력**(Step 0): 반송 없이 나간 과거 수신 주소.
1. **웹 검색**: `"{회사명 영문} IR contact email"`, `"{회사명 일본어} IR お問い合わせ メール"`, `"{社名} IR Email"`, `"{社名}" "ir@"`, `"{Company} \"For Investors\" email"`
2. **회사 공식 홈페이지**: IR 페이지를 WebFetch로 확인. WebFetch가 실패하면(client_error·403·ROBOTS_UNREACHABLE 등) 재시도하지 않고, Chrome 전에 Parallel Search(`web_search`/`web_fetch`)로 같은 사이트를 1회 시도한다 — Chrome은 브라우저 선택 질문으로 한 번 더 멈출 수 있다(사례: DOWA 5714는 WebFetch 실패, Parallel `web_search`로 IR 페이지·문의폼·IR 캘린더·ディスクロージャーポリシー까지 텍스트로 확보). 그래도 안 되면 Claude in Chrome으로 같은 URL을 연다(사례: Seria 2782 회사 사이트). 일본 기업의 IR 페이지는 보통 다음 경로에 있다:
   - `/ir/`, `/investor/`, `/en/ir/` (영문 IR 페이지)
   - `/ir/contact/`, `/ir/inquiry/` (IR 문의 페이지)
3. **JPX(일본거래소그룹)**: `www.jpx.co.jp` 에서 해당 종목의 기업정보 확인
4. **株探(Kabutan)**: `kabutan.jp/stock/?code={종목코드}` — 기업 개요에 연락처가 있을 수 있다
5. **IR 자료 본문의 연락처**: IR 자료 하단·마지막 페이지의 문의처를 본다.
   - 최신 決算説明資料 PDF의 마지막 1~2페이지(Contact / お問い合わせ先 / IRに関するお問い合わせ)
   - TDnet·irpocket·IR 공지 PDF 하단 문의처(예: 「〇〇部 TEL / Email」)
   - 영문 보도자료(Press release) 하단 "Contact: ... For Investors: ..."
   - 統合報告書의 "Contact information" 페이지
   - 검색 예: `site:www2.jpx.co.jp {社名} 説明資料`
   - 사례(2026-11): TRIAL Holdings(141A)는 결산설명자료 마지막 페이지 Contact와 irpocket IR 공지 PDF 하단에, Japan Tobacco(2914)는 영문 보도자료 PDF 하단 Contact에 IR 이메일이 있었는데 이 확인 없이 웹폼으로 보냈다. Seria(2782)는 決算短信에 TEL만 있었다.
6. **EDINET/TDnet**: 有価証券報告書의 "企業の概況" 등에 IR 담당 연락처가 기재된 경우가 있다.
   - 검색 방법: `"site:disclosure.edinet-fsa.go.jp {회사명}"` 또는 `"{회사명} 有価証券報告書 IR 連絡先"` 로 웹 검색

**웹폼 라우팅 게이트**: 웹폼을 찾아도 0~6을 모두 마치기 전에는 `ir-webform`으로 넘어가지 않는다. 공식 IR 페이지에서 웹폼을 찾는 것은 이메일 탐색의 종료 조건이 아니다. 이메일과 웹폼이 둘 다 있으면 이메일(Gmail 초안)을 우선한다.

**이메일을 끝까지 찾지 못한 경우:**
- **0~6을 모두 확인해도 IR 이메일이 없고 IR 문의 웹폼만 운영하면 되묻지 말고 `ir-webform`으로 진행**한다(같은 언어 규칙·침묵기간 체크 적용, 기본 제출). 제출 후 Gmail 자동응답에서 IR 주소가 노출되면 회수해 follow-up용으로 보고한다.
- 대표 이메일(info@, contact@ 등)이나 IR 문의 폼 URL을 대안으로 제시하되, IR 전담 이메일이 아님을 명확히 알린다.
- 어떤 이메일도 찾지 못하면 사용자에게 직접 이메일 주소를 요청한다.
- 찾은 이메일의 출처를 항상 함께 보고한다.

**IR 전용 주소가 아닐 때(pr@·info@·webmaster@·대표 주소 등)**: 발송 전 아래 순서로 대체 경로를 더 찾는다(사례: 3064는 pr@로 보내 13영업일 무응답이었는데, 확인해 보니 그 주소가 회사 공식 IR 문의처(IR・広報 부서)였다).
- a) IR 사이트의 IRお問い合わせ / Contact IR 페이지(일·영 둘 다)
- b) 統合報告書·有報·コーポレートガバナンス報告書의 IR 문의처, IR 담당 임원·부서명
- c) 자사 Gmail 과거 스레드에서 이 회사 IR 담당자 개인 주소(과거 미팅 회신자). 개인 주소는 이 문서에 적지 않는다.
- d) IR 문의 웹폼(있으면 `ir-webform`)
- e) IR 부서 직통 전화·FAX, 증권사 corporate access(주관사) 경로
- 공식 IR 문의처가 그 주소로 명시돼 있으면(부서명 근거) 그 주소를 그대로 쓰되, 수신 줄을 `{会社名} IR・広報ご担当者様`로 바꿔 PR 문의로 분류되지 않게 한다(제목의 `IRミーティングのご依頼`는 그대로).
- 보고: 공식 IR 문의처가 맞는지(부서명 근거), 더 나은 주소가 있으면 그 주소, 없으면 대체 수단 목록.

**최후 수단 채널 — みんせつ (minnano-setsumeikai, 기관투자자 IR 플랫폼):**

일본에서 기관투자자·상장사 간 IR 일정 조정에 널리 쓰이는 플랫폼. 약 3,000개 상장사의
결산설명회 등록·그룹 미팅 신청·1:1 미팅 요청·일정 조정을 지원한다 (JPX도 공식 소개).

- **접촉 우선순위: IR 이메일 주소(콜드메일) > IR 문의 웹폼(`ir-webform`) > みんせつ.**
  이메일이나 웹폼이 하나라도 있으면 그 경로로 진행하고 みんせつ는 쓰지 않는다.
  둘 다 끝내 못 찾은 경우에만 みんせつ에서 대상 회사 등재 여부를 확인해 활용한다.
- 계정 유무는 레지스트리(api-key-registry)에서 'みんせつ/minnano-setsumeikai' 조회로
  확인. **미등록 상태면 이 스킬에서 가입을 진행하지 않는다** — 한국 소재 운용사의
  등록 요건·비용은 별도 문의가 필요하므로, "みんせつ 기관 등록 검토"를 결과 보고에
  1줄 언급만 한다.
- みんせつ 사이트 내 미팅 신청도 IR outreach 웹폼과 동일하게 **기본 제출**(확인 화면 대조 후 送信,
  common-rules §2의 IR outreach 웹폼 예외).

### Step 1.5: 침묵기간(quiet period) 체크

IR 캘린더(決算発表予定日)에서 **다음 결산발표일**을 확인한다. 오늘이 **분기말 다음 날 ~ 발표일** 사이면 본문 맺음말 앞에
일본어 「決算発表（MM/DD）以降の日程でご調整いただけますと幸いです。」, 영어 "We would be glad to schedule the meeting after your earnings announcement on MM/DD." 를 각각 한 문장씩 넣는다. 발표일을 못 찾으면 넣지 않고 보고에 "발표일 미확인" 1줄.
- **희망 기간 변형**: 사용자(또는 오케스트레이터·브리프)가 미팅 희망 기간을 주면 침묵기간 문장 대신 아래를 쓴다.
  - 일본어 「決算発表（M月D日）以降、M月D日～M月D日頃の日程でご調整いただけますと幸いです。」
  - 영어 "We would be glad to schedule the meeting after your earnings announcement on Month D, ideally around Month D to D."
- 침묵기간이 아니어도 희망 기간이 있으면 같은 위치(맺음말 앞)에 기간 문장만 넣는다: 일본어 「M月D日～M月D日頃の日程でご調整いただけますと幸いです。」, 영어 "We would be glad to schedule the meeting around Month D to D, if convenient."
- 회사 ディスクロージャーポリシー에 침묵기간(예: 발표일 전 2주)이 명시돼 있으면 그 기간도 확인한다. 오늘이 분기말 2주 이내라 제안 일정이 그 침묵기간에 걸릴 가능성이 크면 보고에 1줄 남긴다(본문 문장은 위 조건일 때만 넣는다). 사례: 5714는 발표일 전 2주가 침묵기간이라 '분기말 다음 날~발표일' 기준과 달랐다.
- 사용자가 '○월 이후'처럼 일정을 지정했는데 그 달이 다음 분기 침묵기간(분기말 다음 날~결산발표일)에 걸리면, 본문은 사용자 지정대로 두고 보고에 "회사가 발표일 이후를 제안할 수 있음" 1줄을 남긴다(사례: 6145, 1월 이후 요청 vs 3Q 발표 2월 중순).
 
### Step 2: 이메일 작성
 
**언어 규칙**: 본문은 **일본어 + 영어** 병기(일본어 먼저, 구분선 후 영어). 웹폼 경로에서 글자수 제한이 있으면 영어 파트를 삭제한다(ir-webform 전역 규칙).

아래 템플릿을 사용하여 이메일을 작성한다. `{Company Name (English)}` 과 `{会社名}` 부분만 실제 회사명으로 교체한다(Step 1.5 문장(침묵기간·희망 기간)은 해당 시에만 추가). 나머지 문구는 그대로 유지한다 — 이것은 RootNGlobal의 표준 일본 IR 요청 양식이므로 임의로 변경하지 않는 것이 중요하다.
 
**제목:** `IRミーティングのご依頼 / IR Meeting Request – RootNGlobal Investors`
 
**본문:**
```
{会社名} IR担当者様
 
拝啓 時下ますますご清栄のこととお慶び申し上げます。
 
私どもRootNGlobal Investorsは、10年以上のグローバル株式運用実績を持つ上場株式ロングオンリーの資産運用会社で、2～3年以上の長期保有を前提とした価値投資を志向しております（会社紹介：http://www.rootnglobal.com/eng/sub1_1.jsp）。最近、日本株の運用商品を立ち上げ、日本企業への投資検討を進めております。
 
現在、{会社名}様の主要事業の現況および中長期的な成長戦略について、より深い理解を得た上で投資検討を進めたく、IRミーティングをお願いしたくご連絡差し上げました。
 
ミーティングはオンラインを希望しております。日程につきましては、14:00～16:30（日本時間）の間ですと幸いですが、貴社のご都合に合わせて柔軟に調整させていただきます。ご都合のよろしい日時をいくつかご提案いただけましたら、速やかにご返信いたします。オンラインでのご対応が難しい場合は、質問書をメールでお送りし、ご回答をいただく形でも差し支えございません。
 
事前にご質問票や追加資料が必要でございましたら、お気軽にお申し付けください。
お忙しい中ご検討いただき、誠にありがとうございます。ご返信をお待ちしております。
 
敬具
RootNGlobal Investors
 
---
 
Dear IR Team of {Company Name (English)},
 
We are RootNGlobal Investors, a long-only equity asset manager with a global equity track record of over 10 years, investing for the long term with a typical holding period of 2-3 years or more (about us: http://www.rootnglobal.com/eng/sub1_1.jsp). We recently launched a Japan equity investment product and are reviewing Japanese companies.
 
We are currently conducting investment research on {Company Name (English)} and would greatly appreciate the opportunity to have an IR meeting to gain a deeper understanding of your business operations and mid-to-long-term growth strategy.
 
We would prefer an online call, ideally between 14:00 and 16:30 JST, but we are flexible and happy to work around your schedule. If you could kindly suggest a few available dates and times, we will promptly confirm. If a live meeting is difficult, we're also happy to send a questionnaire by email and receive written answers.
 
Should you require a questionnaire or any additional materials in advance, please do not hesitate to let us know.
 
Thank you very much for your time and consideration. We look forward to hearing from you.
 
Best regards,
RootNGlobal Investors
```
 
### Step 3: Gmail 임시보관함에 저장
 
`gmail_create_draft` 도구를 사용하여 다음과 같이 저장한다:
 
- **to**: Step 1에서 찾은 IR 담당 이메일 주소
- **cc**: common-rules §8의 CC 표준(= Drive `_config/sender.txt`의 `cc` 값, 항상 고정) — 개인 주소를 문서에 직접 기재하지 않는다
- **subject**: `IRミーティングのご依頼 / IR Meeting Request – RootNGlobal Investors`
- **body**: Step 2에서 작성한 본문
 
### Step 4: 결과 보고
 
완료 후 사용자에게 다음을 보고한다:
- 회사의 정식 영문명 / 일본어명
- Step 0 결과: 발송 이력 없음, 또는 마지막 발송일·경과일·반송 여부와 follow-up 초안 여부
- 이메일 탐색 경로 체크리스트 1줄 — 누락이 보이게 한다. 예: `탐색: Gmail이력 ✗ · 웹 ✓ · IR 페이지 ✓(웹폼 있음) · JPX ✓ · Kabutan ✓ · IR 자료 ✓(결산설명자료 p.32) · EDINET/TDnet ✓ → 이메일 발견: IR 자료`
- 수신인 이메일 주소와 출처(IR 전용 주소가 아니면 Step 1 'IR 전용 주소가 아닐 때'의 확인 결과·대체 수단)
- CC 수신인
- 침묵기간·희망 기간 문장 사용 여부(Step 1.5)
- Gmail 임시보관함 링크
- 발송 전 확인 요청 안내

---

## IR 미팅 확정 답장 가이드라인

상대가 일정 제안·확인 메일을 보내온 뒤의 회신은 `ir-meeting-reply` 스킬을 따른다(통역·링크·언어 분기 포함).
이 스킬의 Step 0 follow-up(무응답 리마인드)은 그대로 이 스킬에서 처리한다.

---

## 여러 회사를 한꺼번에 처리하는 경우
 
사용자가 여러 회사를 한꺼번에 요청하면, 각 회사에 대해 Step 0~4를 반복한다. 가능하면 IR 연락처 검색을 병렬로 진행하여 시간을 절약한다.
 
## 주의사항
 
- 이메일 본문 템플릿은 회사명 외에는 절대 변경하지 않는다. 이것은 RootNGlobal의 공식 일본 IR 요청 양식이다. 예외: Step 1.5 문장(희망 기간 변형 포함), IR 전용이 아닌 공식 문의처로 보낼 때의 수신 줄(Step 1).
- 희망 시간대 기본값은 14:00~16:30(일본·한국시간 동일)이고 회사 일정에 맞춘다(사용자 지시 2026-12-22). 사용자가 다른 시간대를 주면 템플릿의 시간대만 바꾸고, 시작 월·기간을 주면 시간대 앞에 붙인다(예: 「1月以降の14:00～16:30…」).
- 초기 요청 본문에는 미팅 소요시간(60분 등)을 적지 않는다(사용자 지시 2026-12-22). 사용자가 시간을 지정한 건만 예외.
- 초기 미팅 요청(콜드메일·웹폼)에는 통역 관련 문장을 넣지 않는다 — 통역은 `ir-meeting-reply` 단계에서 그 스킬의 통역 블록으로 묻는다.
- 일본 기업의 IR 이메일은 보통 ir@, investor-relations@, kabushiki@ 등의 형태이다. 개인 이메일이 아닌 공식 IR용 이메일을 우선한다.
- 영문 회사명은 회사 공식 영문 표기를 사용한다 (예: "Toyota Motor Corporation", "Sony Group Corporation").
- 일본어 회사명은 정식 상호를 사용한다 (예: "トヨタ自動車株式会社" → "トヨタ自動車" 로 株式会社는 생략 가능).
- 종목코드에 "T" 접미사가 붙어있으면 도쿄증권거래소 종목이며, 숫자 부분만 사용한다.