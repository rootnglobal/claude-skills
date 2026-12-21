---
name: ir-meeting-reply
version: 261221
description: "IR 담당자의 미팅 일정 제안·확정·링크·통역·언어 문의 메일에 답장 초안(Gmail 임시보관함)을 만들고, 사용자가 '보내줘'라고 하면 발송한다. 회사명+일시를 주거나 회사 지정 없이 미회신 IR 메일을 훑어(스캔 모드) 스레드·수신자·요일·종료시각·통역·링크 문구를 채운다. 일본=일본어+영어, 한국=한국어, 영어 메일=영어. 트리거: IR 답장, IR 메일 답장 적어줘, ○○에 답장 12/8 9:30, 답장 안 쓴 IR 메일 다 써줘, 적은 대로 보내줘."
---

# IR 미팅 회신 초안 스킬

> **공통 규칙**: 작업 시작 전 `_shared/common-rules.md`(로컬 실행 시 `../_shared/common-rules.md`)를 읽고 적용한다 — fail-fast, 자동진행/사전확인, §8 발신자·CC(`_config/sender.txt`), §12 스킬 피드백 루프. 기본은 **초안까지**다. 사용자가 "보내줘"처럼 발송을 명시하면 그 지시를 §2 이메일 발송 사전 확인으로 보고 Step 5c로 발송한다. "적어줘"만 있으면 초안까지만 만든다.

요청 메일(첫 연락)은 `ir-meeting-request`·`ir-meeting-request-jp` 몫이다. 이 스킬은 **상대가 답장을 보낸 뒤의 회신**만 다룬다. 질문지 파일 작성은 `ir-question-prep`, IR 시트 반영은 `ir-tracker` 몫이다.

## 입력

- 필수: 회사명(약칭·오타 허용) + 일시(예: `12/8 9:30`, `12/14 14:30~15:30`). 단, 회사명·일시 없이 "IR 메일 답장 안 쓴 거 다 답장 써줘"처럼 요청하면 → Step 0 스캔 모드.
- 선택: 추가 지시(통역 확정, 링크 방식, 자료 요청 등). 없으면 아래 기본값으로 진행하고 묻지 않는다.
- 시각은 상대국 현지시간으로 본다(일본 JST = 한국 KST). 그 외 시간대 회사면 1회만 확인한다.
- 여러 회사를 한 번에 주면 회사별로 Step 1~6을 반복한다.
- 사용자가 일시를 정하지 않았는데 상대가 후보 슬롯을 여러 개 줬으면 → 후보를 한 줄씩 나열한 **선택용 초안**을 만든다(Step 3). 사용자가 남길 줄만 두고 지운 뒤 바로 보낸다.
- 상대가 **일정 예약 링크**(TimeRex·msetsu·Calendly 등)로 고르라고 하면 → 답장 초안을 만들지 않는다. 링크, 스피커, 상대의 미결 질문(언어·통역 등)을 사용자에게 알리고 멈춘다. 사용자가 예약한 뒤 "답장해줘"라고 하면 그때 회신을 쓴다.
- 상대가 Shared Research 'IR One' 초대 링크로 일정 등록을 요청하면 → 예약 링크와 같이 답장 초안을 만들지 않고 `ir-webform`의 'IR One(Shared Research) 초대 링크' 플로우로 넘긴다.

## Step 0. 스캔 모드(회사명·일시 없이 요청했을 때)

1. Gmail `search_threads`(view `THREAD_VIEW_SUMMARY`): `in:inbox newer_than:30d -label:no-reply-needed`. 요약에서 마지막 메시지 발신자가 외부(자사 도메인 §8 밖)이고 IR 미팅 관련(미팅·取材·面談·ミーティング·meeting·通訳 등)인 스레드를 후보로 고른다.
2. 후보마다 `get_thread`로 마지막 메시지를 읽어 확정한다. 제외:
   - 답이 필요 없는 마무리 메일(「承知いたしました」「追ってご連絡いたします」처럼 상대가 받기만 했거나 다음 연락을 예고한 메일)
   - 미팅 일시가 이미 지난 스레드(미팅 후 감사·자료 송부 등)
   - IR 미팅과 무관한 메일
3. 남은 회사마다 Step 1의 3~5와 Step 2~6을 적용한다. 일시 기본값: 상대가 슬롯 1개를 제시했으면 그 슬롯, 여러 개면 선택용 초안(Step 3), 일정과 무관한 문의(언어·취지 등)면 그 답변만.
4. 보고는 회사별 표 1개: `회사 | 스레드 | 답장 내용 요약 | 판단한 부분 | 플래그(동료 회신 가능성·FW 전용·슬롯 밖 등)`. 제외한 스레드는 표 아래에 `회사 — 제외 사유` 한 줄씩.

## Step 1. 스레드 찾기

1. Gmail `search_threads`(view `THREAD_VIEW_SUMMARY`): `({영문명} OR {현지어 사명} OR {도메인}) newer_than:120d`. 사명이 오타·약칭이면 철자 변형과 현지어 표기를 OR로 묶는다(예: 영문 철자 2종 + 가타카나).
2. 대상 = 상대 회사 도메인에서 온 **가장 최근 수신 메시지**가 있는 IR 스레드. 우리 쪽 메시지가 이미 마지막이면 답장 완료로 보고 1줄로 알리고 멈춘다.
3. 후보가 둘 이상이고 구분이 안 될 때만 묻는다(식별 질문).
4. `get_thread`로 읽는다. 결과가 파일로 떨어질 만큼 크면 메시지별로 인용 이력(`From:`, `差出人:`, `On ... wrote:`, `20xx년 ... 작성:`) 앞부분만 잘라 읽는다.
5. 공유 메일함 점검 — 동료가 다른 계정에서 이 메일함을 참조에 넣지 않고 답하는 경우가 있다(2026-12 실측). 동료 계정 = 자사 도메인(§8) 주소 중 `_config/sender.txt`의 `email`(이 메일함)이 아닌 계정.
   - 스레드 참여자(From·To·Cc, 인용 이력 포함)에 동료 계정이 있으면 → 초안 전에 'IR 미팅/콜 관리' 시트 '요청/진행사항' 탭의 J(기타 진행현황)·N(통역가 연락처)열을 확인한다(시트 ID는 `_config/sheet_ids.txt`의 `ir_tracker`). 초안은 만들되 보고에 "동료가 이미 답했을 수 있음" 플래그를 단다.
   - 동료가 FW로만 넘긴 스레드(상대의 원 메일이 이 메일함에 없고 동료의 FW 메시지만 있음) → 상대에게 직접 회신할 메시지가 없으므로 초안을 만들지 않고 플래그만 단다(동료 계정에서 회신하거나 새 메일로 보낼지 사용자가 정한다).

## Step 2. 상대 메일에서 뽑을 것

| 항목 | 쓰임 |
|---|---|
| 담당자 성(姓)·회사 정식명 | 첫 줄 `{会社名}\n{姓}様`, 영어 경칭 |
| 제안 슬롯(날짜·시간 범위·소요시간) | 사용자 일시 검증 |
| 미팅 링크 언급 | ④ 링크 블록 분기 |
| 통역 언급 | ③ 통역 블록 분기 |
| 우리 쪽 참석자·직함·인원·긴급연락처 문의 | ⑤ 참석자 블록 |
| 일정 예약 링크(TimeRex·msetsu·Calendly 등) | 초안 없이 사용자에게 알림 |
| 질문지(質問シート·質問票) 제출 기한 | 회신에 기한 확인 1줄 + Step 5b 리마인더 예약 |
| 그 밖의 질문·요청(자료 등) | 답변하거나 사용자에게 플래그 |
| To·Cc | 수신자 설정 |

## Step 3. 일시 확정 — 계산은 코드로

- 요일은 반드시 코드로 계산한다(예: `python3 -c "import datetime as d;print(d.date(2026,12,8).strftime('%a'))"`). 연도는 오늘 기준 가장 가까운 미래.
- 종료시각: 시작만 주어지면 시작+60분(상대가 다른 소요시간을 정했으면 그 길이). 상대가 정확한 슬롯(예: 14:30–15:30)을 줬으면 그대로 쓴다.
- 사용자가 고른 시각이 제안 슬롯 밖이면 초안은 만들되 보고에 ⚠ 1줄.
- **선택용 초안**(사용자가 일시를 안 정함): 일본어·영어 양쪽에 후보를 한 줄씩 나열한다 — `・{M}月{D}日（{曜}）{HH:MM}－{HH:MM}（日本時間）` / `- {Weekday}, {Month} {D}, {HH:MM}-{HH:MM} (JST)`.
  - 시간 범위로 준 후보는 시작 시각부터 60분으로 잡는다.
  - 줄을 지워도 문장이 성립하게 앞 문장은 단수형으로 쓴다: `日程は、下記でお願いできれば幸いです。` / `We would like to schedule the meeting for the following slot:`
  - 본문에 안내 문구나 표시를 넣지 않는다. 보고에서 "양쪽 언어에서 한 줄만 남기고 보내라"고 알린다.
  - 후보가 Google Calendar 일정이나 확정 대기 중인 다른 IR 일정(메일상 합의, 캘린더 미등록 포함)과 겹치거나 붙어 있으면 보고에 표시한다.
- 상대가 제안한 슬롯을 고른 경우 "어려우면 다른 시간도 가능" 같은 **대안 문장은 넣지 않는다**. 사용자가 대안을 명시하면 그때만 넣는다.

## Step 4. 본문 구성 — 짧게, IR 담당자가 한 번에 읽히게

순서: ① 감사 1줄(+늦은 회신 사과) → ② 일정 1줄 → ③ 통역(조건부) → ④ 링크(조건부) → ⑤ 참석자 블록·상대 질문 답변(물었을 때) → ⑥ 자료 요청(기본) → ⑦ 마무리·서명.

원칙:
- 상대가 이미 정한 항목은 확인만 한다.
- 조건을 길게 늘어놓거나 우리 방식을 강요하지 않는다.
- AI 번역 도구는 언급하지 않는다.
- 전달 내용이 달라지지 않고 무례하지 않은 범위에서 최대한 짧게 쓴다. 상대가 알 필요가 적거나 첨부·질문지에 이미 있는 정보는 뺀다. 저장 전에 문장마다 '빼도 상대가 받는 정보·인상이 달라지는가'를 보고, 달라지지 않으면 뺀다.

### ① 늦은 회신 사과

- 상대의 마지막 메시지 이후 오늘까지 3영업일 이상(토·일 제외, 코드로 계산) 지났으면 감사 줄 바로 다음에 1줄 넣는다: `ご返信が遅くなり、大変申し訳ございません。` / `Sorry for the late reply.` / 한국어 `회신이 늦어 죄송합니다.`
- 3영업일 미만이면 넣지 않는다.

### ③ 통역 블록 분기

- 일본 기업 회신에서 통역 여부를 정할 때(상대가 통역·언어를 묻거나 일정 확정 단계) 기본은 통역 없이 진행하고 싶다는 선호를 먼저 밝히는 제안이다(2026-12-18). 질문은 사전 질문지·당일 모두 일본어로 하고(영어 회신이면 당일 추가 질문은 영어 또는 서툰 일본어), 상대가 고를 것은 '서툰 일본어로 진행해도 되는지 / 통역이 필요한지' 둘 중 하나다(사용자 결정 2026-12-15·16). 첫 요청 메일·웹폼에는 통역 문장을 넣지 않는다.
- **상대가 통역을 언급하지 않음** → 아래 표준 블록을 그대로 쓴다.
- **상대가 우리 방식을 안 뒤에도 통역을 요청함 / 통역 수배를 명시적으로 요청함** → 표준 블록 대신 1줄: `通訳は弊社にて手配いたします。` / `We will arrange an interpreter on our side.`
- **상대가 일본어 진행을 희망하거나 "그 외 언어면 통역을 준비해 달라"고 일반 조건으로만 말함**(우리 방식을 아직 설명하지 않음) → 바로 통역을 수락하지 말고 아래 **재확인 블록**으로 다시 묻는다. 우리 방식이면 회사는 일본어만 쓰면 된다는 점을 알리고, 그래도 필요하면 우리가 섭외한다고 쓴다. 참석자 블록의 통역 줄은 `通訳者 1名（必要な場合、弊社手配）` / `One interpreter, if needed (arranged by us)`로 쓴다.

재확인 블록: 아래 표준 블록 맨 앞에 `通訳について、改めてご相談させていただけますでしょうか。` / `Regarding the interpreter, may we kindly check with you once more?` 1줄을 더하고, 선호 줄 머리의 `通訳について、` / `Regarding the interpreter, `는 빼서(영어는 `We would prefer…`로 시작) 나머지는 그대로 쓴다.
- **상대가 통역 불필요라고 함** → 생략하거나 `通訳の件、承知いたしました。` 1줄.
- **사용자가 통역을 확정함**(예: "통역 붙일 거야") → 그 지시를 따른다.
- 통역이 이미 정해졌는지 헷갈리면 Gmail 스레드 → 'IR 미팅/콜 관리' 시트 '요청/진행사항' 탭(통역가 연락처·기타 진행현황 열, 시트 ID는 `_config/sheet_ids.txt`의 `ir_tracker`) → 사용자 질문 순으로 확인한다(ir-question-prep §8-1과 같은 순서).
- 통역을 우리가 섭외하기로 정해지면 당일 질문은 통역 경유 한국어다 — 그 뒤 회신에는 '英語で質問' 류 문구를 다시 쓰지 않는다(질문지 언어는 `ir-question-prep` §0).

표준 블록 구성(사용자 결정 2026-12-18): 긴 한 문단 대신 ⓐ 선호 1줄(괜찮다면 통역 없이 진행 희망) → ⓑ 진행 방식 불릿 3줄(질문지 사전 송부·당일 번호로 참조 / 답변은 일본어 환영 / 추가 질문 언어) → ⓒ 효율 1줄(다른 회사와는 통역 시간이 없어 더 효율적이었음) → ⓓ 선택지 1줄(유창한 일본어로만 원하거나 회사 방침이 있으면 우리가 통역 섭외, 어느 쪽인지 질문). 추가 질문 언어는 일본어 회신이면 `弊社より日本語で`, 영어 회신이면 `in English or in our limited Japanese`.

표준 블록(일본어):

```
通訳について、差し支えなければ通訳なしで進めさせていただければと存じます。
・質問は事前に質問票でお送りし、当日は質問票の番号をお伝えする形で進めます。
・ご回答は日本語でいただければ問題ございません。
・追加の質問がある場合は、弊社より日本語で直接お伺いいたします。
他社様とはこの形の方が、通訳の時間がかからない分、効率よく進められました。
ただし、流暢な日本語でのみの進行をご希望の場合や、貴社の方針がございます場合は、弊社にて通訳を手配いたします。どちらがよろしいか、ご意向をお知らせいただけますでしょうか。
```

표준 블록(영어):

```
Regarding the interpreter, we would prefer to proceed without one, if that works for you:
- We will send our questions in advance as a questionnaire, and on the day we will refer to each question by its number.
- You are very welcome to answer in Japanese.
- We will ask any follow-up questions in English or in our limited Japanese.

In our meetings with other companies, this format has worked more efficiently, as no time was needed for interpretation.

That said, if you would prefer to proceed in fluent Japanese only, or if your company has a policy on this, we will be happy to arrange an interpreter on our side. Could you let us know which you would prefer?
```

쓰지 않는 표현(사용자 교정 이력):
- "다른 회사와도 늘 이 방식으로 한다"처럼 늘 그렇게 하는 듯한 표현. "다른 회사들과는 이 방식이 더 효율적이었다"는 쓴다(2026-12-18).
- "원활한 진행을 원하시면(smoother discussion / 円滑な進行)"처럼 답이 정해진 선택지 — 상대는 원활한 쪽을 고를 수밖에 없어 묻는 의미가 없다. 묻는 것은 '이 방식(통역 없이)으로 괜찮은지 / 통역이 필요한지(유창한 일본어 진행·회사 방침)'다.
- AI 실시간 번역 도구의 이름을 대거나 강조하는 표현
- 숫자만 영어로 전달되면 충분하다는 표현(상대에게 영어 부담을 상기시킴)

### ③-2 언어 선택 질문 블록(상대가 "일본어/영어 중 어느 쪽?"이라고 물었을 때)

- 적용: 일본 법인이 외국계이거나 담당자가 비일본계일 때 기본으로 쓴다. 그 외(일본계 회사·일본인 담당자)는 사용자에게 1회 확인한다 — 다른 회사 초안은 먼저 진행하고 확인 요청은 보고에 모은다(§2 비차단).
- 이 블록을 쓰면 ③ 표준 통역 블록은 넣지 않는다. 상대가 일본어를 고르면 다음 회신에서 ③ 분기를 적용한다.

```
ミーティングの言語は英語を希望いたしますが、日本語でも対応可能です。
```

```
We would prefer to hold the meeting in English, but Japanese also works for us.
```

### ③-3 첫 회신 — 상대가 취지·대응자·언어를 물었을 때

상대가 일정 전에 취지(取材の趣旨)·희망 대응자·사용 언어를 물으면 ②·③·④ 대신 아래 3블록과 진행 방식 문단을 쓴다(①·⑥·⑦은 그대로).

- `{취지}`: 이 스레드의 우리 첫 요청 메일(ir-meeting-request 산출물)의 취지 문장을 1~2문장으로 다시 쓴다. 없으면 `貴社の事業内容および中長期の成長戦略について理解を深めたく、ミーティングをお願いしております。` 투자 판단·보유 여부는 쓰지 않는다.
- `{대응자}`: 첫 요청 메일에서 희망한 대응자가 있으면 그것, 없으면 `IRご担当者様で問題ございません。`
- 상대가 외국계(③-2 적용 대상)면 【使用言語】 본문을 ③-2 문구로 바꾼다.

```
【取材の趣旨】
{취지}

【ご対応者】
{대응자}

【使用言語】
日本語でのご対応で問題ございません。質問は事前に日本語の質問票でお送りし、当日は質問票の番号をお伝えする形で進めます。追加の質問がある場合は、弊社より日本語で直接お伺いいたします。他社様ともこの形で通訳なしで進めたことがございますが、通訳の時間がかからない分、かえって効率よく進められました。
ただし、弊社の日本語は流暢ではございません。このようなつたない日本語でのやり取りでも差し支えないか、それとも通訳を介した方がよろしいか、ご意向をお知らせいただけますでしょうか。通訳が必要な場合は、弊社にて手配いたします。

形式はオンラインにて60分程度を想定しております。ご都合のよい候補日時をいくつかお知らせいただけますと幸いです。ミーティングのリンクは、弊社にてGoogle Meetをご用意できます。
```

```
[Purpose of the meeting]
{purpose}

[Attendees from your side]
{attendees}

[Language]
Japanese is perfectly fine on your side. We will send our questions in advance as a questionnaire in Japanese, and on the day we will refer to each question by its number. If we have follow-up questions, we will ask them directly in Japanese. We have held meetings with other companies in this format without an interpreter, and they went more efficiently, as no time was needed for interpretation.
That said, our Japanese is not fluent. Could you let us know whether you are comfortable proceeding with our limited Japanese, or whether you would prefer that we bring an interpreter? If an interpreter is needed, we will arrange one on our side.

We would like to hold the meeting online for about 60 minutes. Could you kindly share a few candidate dates and times that work for you? We can set up a Google Meet for the meeting link.
```

### ④ 링크 블록 분기

툴 이름은 상대가 쓴 표현을 따른다.

- **상대가 Zoom/Teams 등을 보내겠다고 함** → `Zoomのご案内をお待ちしております。` / `We look forward to receiving the Zoom invitation.`
- **상대가 자사 툴로 설정하겠다고 제안함** → 수락: `Teamsでのご設定をお願いできますと幸いです。` / `We would appreciate it if you could set up the Teams meeting.`
- **상대가 우리에게 설정을 요청함** → `弊社にてGoogle Meetのリンクをお送りいたします。` / `We will send you a Google Meet link.`
- **링크 언급이 없음** → `ミーティングのリンクは、弊社にてGoogle Meetをご用意できます。貴社で別のツールをご設定いただける場合は、そちらを使用いたします。` / `Regarding the meeting link, we can set up a Google Meet. If you would prefer to set up another platform, we will be happy to use that instead.`

### ⑤ 참석자·긴급연락처 블록(상대가 물었을 때만)

- 값은 Drive `_config/ir_meeting_attendees.txt`에서 읽는다(`attendee_en`, `attendee_ja`, `title_en`, `title_ja`, `emergency_1`, `emergency_2`). 이름·전화번호를 SKILL.md에 쓰지 않는다. 파일을 못 읽으면 자리표시로 두고 보고에 플래그한다.
- 기본값: 사용자가 따로 말하지 않으면 참석자는 `attendee` 1명, 통역이 있으면 통역 +1명.
- 묻지 않은 항목(긴급연락처 등)은 넣지 않는다.
- 풀네임(フルネーム)을 물으면 `_config/sender.txt`의 `name_en`을 쓰고, `attendee_ja`의 가타카나를 괄호로 붙인다.

출석자 소속·이름을 물었을 때(일본어 / 영어):

```
【弊社出席者】
・{company}　{title_ja}（{title_en}）　{attendee_ja}
・通訳者 1名（弊社手配）
```

```
Attendees from our side:
- {attendee_en}, {title_en}, {company}
- One interpreter (arranged by us)
```

직함·인원·긴급연락처를 물었을 때(일본어 / 영어):

```
【対応者・役職】
{attendee_ja}／{title_ja}（{title_en}）
【参加人数】
{N}名（{attendee_en}、通訳者1名）
【緊急連絡先】
・{emergency_1}
・{emergency_2}
```

```
- Attendee / title: {attendee_en}, {title_en}
- Number of participants: {N} ({attendee_en} and one interpreter)
- Emergency contacts: {emergency_1} / {emergency_2}
```

통역이 없으면 통역 줄과 인원 +1을 뺀다. 통역 여부가 미정이면 통역 줄에 `（必要な場合、弊社手配）` / `if needed`를 붙인다.

### ⑥ 자료 요청 블록(기본)

- 일정 회신·확정 회신에 기본으로 1줄 넣는다. 위치는 링크·참석자 블록 뒤, 마무리 앞.
- 넣지 않는 경우: 이 스레드에서 우리가 이미 자료를 요청했음, 상대가 IR deck 등이 없다고 했음, 상대가 자료를 이미 보내왔음.

```
貴社IRページに掲載されていない資料（IRデッキ等）がございましたら、ミーティング前に共有いただけますと幸いです。
```

```
If there are any materials not available on your IR website (such as an IR deck), we would appreciate it if you could share them with us before the meeting.
```

한국 기업: `IR 페이지에 공개되지 않은 자료(IR deck 등)가 있으시면 미팅 전에 공유해 주시면 감사하겠습니다.`

### 선택 블록(사용자가 요청할 때만)

- 질문지 송부 시점: `質問票はミーティングの1～2日前までにお送りいたします。` / `We will send the questionnaire 1-2 days before the meeting.`

### 표준 골격 — 일본 기업(일본어 먼저, `---` 뒤 영어)

```
{会社正式名}
{担当者姓}様

ご返信いただき、誠にありがとうございます。

日程は、{M}月{D}日（{曜}）{HH:MM}－{HH:MM}（日本時間）でお願いできれば幸いです。

{③ 일본어}

{④ 일본어}

{⑥ 일본어}

引き続きよろしくお願い申し上げます。

{서명}

---

Dear {경칭},

Thank you very much for your reply.

We would like to schedule the meeting for {Weekday}, {Month} {D}, {HH:MM}-{HH:MM} (JST).

{③ English}

{④ English}

{⑥ English}

Best regards,
{서명}
```

- 시간 표기: 일본어는 전각 `：`·`－`, 영어는 `14:30-15:30`.
- 영어 경칭: 기본은 `{Surname}-san`. 상대가 영문 서명에 Mr./Ms.를 썼거나 스레드에서 이미 그렇게 불렀을 때만 그것을 쓴다(한자 이름만으로 성별을 추정하지 않는다).
- 서명: `_config/sender.txt`의 `company`(없으면 회사명). 이 스레드에서 우리 쪽이 개인 이름을 넣어 왔으면 같은 형식(`{name_en}` + 회사명)을 따른다.
- 첫 줄은 상대가 이미 쓴 우리 쪽 인사 형식과 맞춘다. 첫 회신이면 `いつもお世話になっております` 없이 `ご返信いただき…`로 시작한다.

### 언어 분기

- **일본 기업이 일본어로 보냄** → 일본어+영어(위 골격).
- **영어로만 보냄**(일본 기업 포함) → 영어 블록만. 상대가 일본어 진행이나 통역을 말했으면 ③ 분기를 적용한다.
- **한국 기업** → 한국어만. 통역 블록 없이 ①②④⑥⑦만 쓴다(⑥은 한국어 문구).
- **그 밖의 비영어권**(중국 등) → 같은 구조를 상대 언어+영어로 쓰되, 그 언어의 통역 블록 문구는 처음 쓸 때 사용자에게 1회 확인한다.

## Step 5. 초안 저장

- `create_draft` 설정:
  - `replyToMessageId` = 마지막 수신 메시지 id(인용 이력이 자동으로 붙는다)
  - `to` = 그 메시지 발신자
  - `cc` = 그 메시지 To·Cc 중 자사 발신 계정을 뺀 전원 + `_config/sender.txt`의 `cc`(중복 제거)
  - 제목 = `RE: ` + 원 제목(이미 RE:/Re:로 시작하면 그대로)
- 본문은 plain text `body`로 쓴다(마크다운 금지). `includeSignature`는 false(서명은 본문에 직접 쓴다).
- 수정 요청이 오면 → `update_draft`는 인용 이력을 날리므로 **새 초안을 만든 뒤 이전 초안을 `delete_draft`**한다(이번 세션에서 만든 초안만). `delete_draft`가 "Message not a draft"를 돌려주면 사용자가 이미 보낸 것이다 → 방금 만든 새 초안을 지우고 알린다.
- 사용자의 발송 지시 없이는 보내지 않는다(Step 5c).

## Step 5c. 발송(사용자가 "보내줘"라고 명시했을 때만)

- "적은 대로 보내줘"·"이대로 보내줘" → 그 초안을 `send_message`(draftId)로 발송한다.
- 문구 수정과 발송을 함께 요청하면 → 새 초안 생성(`replyToMessageId` 유지) → 그 새 초안 발송 → 이전 초안 `delete_draft`. `update_draft`는 인용 이력을 날리므로 쓰지 않는다.
- 스캔 모드에서 "다 보내줘"면 이번 세션 보고 표에 있는 초안만 회사별로 보내고, 플래그가 달린 초안(동료 회신 가능성·확인 대기)은 보내지 않고 남긴다.
- 발송 후 스레드를 다시 읽어 우리 메시지가 마지막인지 확인하고, 보고에 `발송 완료(시각)`를 적는다.
- "적어줘"·"답장 써줘"만 있으면 초안까지만 만든다.

### 첨부가 있는 회신(질문지 송부 등, 2026-12 실측)

- Gmail `reply` 도구는 첨부의 파일 참조(`sha256:<hex>:<경로>`)를 받지 않는다 → 첨부가 있는 답장은 `send_message`로 보낸다: `replyToMessageId` = 답장할 메시지 id(스레드 유지), `to`·`cc`는 주소를 명시한다. `replyThreadId`·`threadId`는 넣지 않는다(넣으면 파일 참조 첨부가 거부된다). 초안이 필요하면 `create_draft`(`replyToMessageId` + 파일 참조 첨부)로 만든다.
- 발송 후 `get_message`로 첨부 파일명·수신자·스레드를 확인해 보고에 적는다.
- 회사에 보내는 첨부 파일명에는 내부 버전 번호(`_v33` 등)를 넣지 않는다 → `[종목]_IR_Questions_{자사명}_{미팅일 YYYYMMDD}`로 바꿔 붙인다(Drive 원본 파일명은 그대로 둔다).
- 질문지 송부 메일 기본 문안(일본 기업은 일본어 + 영어): 질문지를 보낸다(결론, 미팅 일시) → 진행 방식은 질문지 1쪽 참조 → 감사 인사.
  - 질문지 1쪽에 이미 적힌 진행 방식(번호 순 진행·★ 우선·일본어 답변 등)은 본문에서 반복하지 않는다. 1쪽에 없는 경우에만 '★ 문항 위주로 답해 주면 충분하다 / 답변은 일본어로 괜찮고 당일은 번호 순으로 진행한다'를 1~2줄로 넣는다.
  - 통역사가 누구인지, 통역 회사를 CC에 넣었다는 안내는 넣지 않는다(2026-12-16 사용자 교정).

## Step 5b. 질문지 기한 리마인더 예약(상대가 기한을 정했을 때)

- 상대가 질문지·질문 시트 제출 기한을 정하면(예: 「質問シートは12/10（木）午前中までに」) 초안 저장과 함께 1회성 예약 작업을 만든다. 따로 묻지 않는다.
- 실행 시각: 기한 7일 전 같은 요일 09:00(KST). 그 시각이 이미 지났거나 24시간 안이면 다음 날 09:00으로 당기고 보고에 적는다. 사용자가 시점을 따로 말하면 그것을 따른다.
- 만들기 전에 `list_triggers`로 같은 회사·같은 기한의 리마인더가 이미 있는지 확인한다.
- `create_trigger`: `run_once_at` = `YYYY-MM-DDT09:00:00[Asia/Seoul]`, `initiation` = human_request, `notifications` = {}. 작업 이름 = `{영문 사명} ({코드}) IR 질문지 리마인더 (1회, 텔레그램)`.
- 프롬프트는 기존 "(1회, 텔레그램)" 리마인더 예약 작업과 같은 형식으로 쓴다. 텔레그램 자격증명은 'RootN API Keys' 시트에서 /tmp 파일로만 다루고, chat_id는 기존 작업과 같은 값을 쓰며, 텔레그램 1건 발송 외 다른 행동은 금지한다. 시트 id·chat_id는 SKILL.md에 쓰지 않고 기존 작업에서 가져온다.
- 메시지 본문(한국어):
  - 첫 줄 `⏰ {영문 사명} ({코드}) IR 질문지 — {MM/DD(요일) 오전}까지 발송`
  - 미팅 일시·링크 제공 주체·통역 유무
  - 조건(예: 추가 질문까지 전부 사전 송부, 일본어 답변)
  - 할 일: Claude에 "{영문 사명} IR 질문지 만들어줘"(ir-question-prep) → 검토 → 이 스레드에 회신으로 발송(CC 유지)
  - 스레드 링크
- 기한 없이 미팅만 확정됐으면 리마인더를 만들지 않는다(사용자가 원하면 미팅 7일 전으로).

## Step 6. 보고(짧게)

- 대상 스레드, To/Cc
- 일시(요일 포함)
- 넣은 블록과 그 근거(상대 메일의 어느 언급 때문인지)
- 판단한 부분(종료시각, 경칭, 슬롯 밖 여부)
- 초안 링크(발송했으면 발송 시각)
- 플래그: 동료가 이미 답했을 수 있음, FW 전용이라 초안 없음, 언어 선택 확인 필요 — 해당할 때
- 예약한 리마인더(실행 일시·작업 이름) — 있을 때
- 상대가 답을 요구했는데 이번 답장에 반영하지 못한 항목이 있으면 1줄로 플래그한다.

## 후속 회신(상대가 확정 답장을 보낸 뒤)

상황별 최소 문구 — 감사 1줄 + 아래 해당 줄 + (아직 요청 안 했으면 ⑥ 자료 요청 1줄) + `当日はどうぞよろしくお願い申し上げます。`

- 일정 확정 + 링크 수신 → 링크 수신 감사.
- 통역 불필요 확인 → `通訳の件、承知いたしました。質問票は事前にお送りいたします。`
- 통역 필요 → `通訳は弊社にて手配いたします。`
- 질문지 기한 지정 → `質問シートは{M}月{D}日（{曜}）午前中までにお送りいたします。` + Step 5b 리마인더 예약
- 참석자 풀네임·직함 문의 → ⑤ 참석자 블록
- 우리에게 링크 설정 요청 → `Google Meetのリンクは、質問票とあわせてミーティングの1～2日前までにお送りいたします。`
- 독촉 메일(「その後のご状況」「ご検討状況はいかがでしょうか」 등) → 늦은 회신 사과(① 사과 규칙) + 현재 상황 1~2줄. 통역 상태는 IR 시트 '요청/진행사항' 탭 J(기타 진행현황)·N(통역가 연락처)열로 고른다.
  - J에 '통역 섭외 완료'가 있거나 N에 통역가 연락처가 있음 → `通訳は弊社にて手配いたしました。` / `We have arranged an interpreter on our side.`
  - 섭외 중·필요, 또는 근거가 불확실함 → `通訳は弊社にて手配いたします。` / `We will arrange an interpreter on our side.`

미팅이 확정되면(상대가 승낙):
- Google Calendar 등록을 제안한다(같은 일정이 이미 있는지 먼저 확인).
- IR 시트 반영은 `ir-tracker`로 넘긴다.
- 질문지 첨부 발송 메일은 `ir-question-prep` 산출물을 쓴다(보내는 방법은 Step 5c '첨부가 있는 회신').

## 피드백 루프

common-rules §12를 따른다. 사용자가 문구를 손본 부분은 이 파일의 "쓰지 않는 표현"이나 해당 블록에 반영하도록 수정 지시를 남긴다.
