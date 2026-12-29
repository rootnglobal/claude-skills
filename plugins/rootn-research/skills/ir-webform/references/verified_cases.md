# ir-webform 검증 사례

### 참조: 검증 사례 (2026-11, 공통 규칙 §7 예외 — 실존 URL)

| 회사(코드) | 폼 URL | 특징 |
|---|---|---|
| Trial Holdings (141A) | https://trial-holdings.inc/contact/ir/ | Next.js. 확인 `/contact/ir/confirm/` → 완료 `/contact/complete/`. JS setter 금지(렌더러 멈춤) → `form_input`. tel maxLength 13·예시 00-0000-0000 → 국내형 하이픈. 자동응답 메일 있음 |
| Seria (2782) | https://seria-otoiawase-form.spiral-site.com/corp_ir | SPIRAL 폼, 入力→確認→完了, 필드 f01~f07 + 동의 체크. 회사 사이트는 WebFetch client_error → Chrome으로 진입. 자동응답 메일 있음 |
| Japan Tobacco (2914) | https://www.jt.com/inquiries/media_investors/input.html | 영어 전용·본문 500자 → 영어 압축본. invisible reCAPTCHA, input → check.html → complete. 2026-11-24 Submit 후 check.html에서 페이지가 멈춰 완료 미확인(재제출하지 않음) |
| DOWA Holdings (5714) | https://hd.dowa.co.jp/ja/contact/contact1/form.html (SPIRAL iframe → top-level https://dowa-dhd-kikaku.spiral-site.com/) | 필드 f01 氏名 / f02 フリガナ / f03 메일(+f03:reenter) / f04 문의내용 / f05 회사명 / f06 부서 / f07 직책 / f08 전화(예시 0312345678, 숫자만 — 휴대폰 국내형·+82 거부, 대표번호 10자리로 통과) / f09~f012 주소(선택). 동의 체크박스 없음. reCAPTCHA v2 체크박스 → 사용자 처리. 「IR全般に関するお問い合わせ」 링크가 일반 문의폼(contact1)으로 연결 |
| NITTOKU (6145) | https://nittoku.co.jp/contact/ir-agreement/ → (同意する 링크) https://nittoku.co.jp/contact/ir/ | MW WP Form. 동의 페이지는 단순 링크라 /contact/ir/로 직접 진입 가능. 필드: company_name·company_ruby(会社名 입력 시 フリガナ 필수, 전각)·department·last/first_name·last/first_ruby(전각 カナ)·tel1~3·email·re_email·inquiry_body(제목 필드 없음 → 본문 첫 줄에 件名). 확인 /contact/ir-confirm/(hidden input에 원본값 — 자동번역 무관 대조) → 완료 /contact/ir-thanks/. Chrome 자동번역 상태의 동의 페이지에서 javascript_tool이 CDP 45초 타임아웃(렌더러 멈춤) 1회 → 새 탭+form_input으로 정상 |
| LINICAL (2183) | https://www.linical.com/ja/investors-contact | HubSpot 폼(top-level, iframe 아님). `form_input`만으로 전 필드 입력, 확인 화면 없음, invisible reCAPTCHA 통과. 완료 판정은 `.submitted-message` 문구(URL 불변). +82 형식 전화번호 통과. 필드 name은 `firstname`인데 화면 라벨은 姓 → 라벨 기준으로 입력(2026-12-23) |
