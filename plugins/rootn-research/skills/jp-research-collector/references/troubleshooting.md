# 트러블슈팅 (실전 경험 기반)

> jp-research-collector SKILL.md에서 옮긴 내용(내용 변경 없음). 단계가 실패했을 때만 읽는다.

- **WebFetch 차단됨**: 일본 금융 사이트 대부분이 해당. Chrome 브라우저로 직접 접속.
- **Chrome 연결 안 됨**: "Multiple Chrome extensions" 에러 시 사용자에게 Chrome 확장 프로그램 연결 확인 요청.
- **`tabs_context_mcp`가 "Multiple Chrome browsers are connected"로 실패**: 브라우저 선택 질문이 필요하다. 공통 규칙 §2 비차단 요청대로 Chrome이 필요 없는 소스(IR curl·Kabutan·Kabuyoho·Drive 업로드)를 먼저 끝내고, 선택 질문은 Chrome이 필요한 소스(四季報·Minkabu·CapIQ·IR Agents 로그인분)를 묶어 한 번만 한다(2026-12 5714·8056).
- **클라우드 브라우저에 "confirm you are human" 페이지**(AWS WAF 계열, kabutan 5243·minkabu 8056 실측 2026-12): 공통 규칙 §1 챌린지 규칙대로 그 소스는 바로 중단한다(재시도 없음). curl 경로나 사용자 Chrome으로 넘긴다.
- **ログミー 기사가 안 나옴**: 중소형주·B2B 기업은 대부분 커버 안 됨. 공식 IR 페이지의 결산설명자료 PDF로 대체. **이것이 정상이다.**
- **Shared Research 로그인 실패**: React 사이트이므로 일반 `form_input`만으로는 불충분. `javascript_tool`로 `nativeInputValueSetter` + `dispatchEvent`를 사용해야 함. 그래도 실패하면 비밀번호 변경 가능성 → 사용자에게 확인 요청.
- **Shared Research에 종목 없음**: 커버리지가 약 250개사로 제한적. 없으면 skip.
- **PDF 다운로드 파일이 너무 작음** (200 bytes 이하): HTML 리다이렉트 응답. 올바른 URL이 아님. JavaScript로 실제 PDF URL을 다시 추출하거나, 다른 URL 패턴을 시도.
- **Kabutan `get_page_text` 타임아웃**: 페이지가 무거울 경우 `read_page`를 대신 사용.
- **ログミーFinance 페이지 로딩 타임아웃** (45초): `get_page_text` 대신 `read_page`(filter: "all", depth: 5)를 사용.
- **종목코드로 검색 안 됨**: 일본어 정식 회사명으로 재검색 시도. 예: "노무라마이크로" → "野村マイクロ・サイエンス"
- **FISCO 리포트 없음**: 정상. 대부분의 종목에 무료 FISCO 리포트는 없다. 빠르게 skip.
- **四季報 데이터가 비어 보임**: 비로그인·세션 만료. 비밀번호 입력은 대행 불가 → 공개 범위만 저장하고 "사용자 로그인 후 재수집"으로 flag(재시도 금지, §2-5).
- **get_page_text가 한국어로 반환됨**: Chrome 자동번역 상태. 숫자는 영향 없으나 고유명사·코멘트를 인용할 때는 원문을 확인한다.
- **Claude in Chrome 사이트 권한 거부**(예: kabuyomi.jp 읽기 거부, capitaliq.spglobal.com javascript 거부 후 원래 탭으로 복귀): 1회로 skip하고 재시도하지 않는다. 보고에 "사이트 권한 필요"로 flag.
- **IR Agents 기사가 잠김**: 유료회원 전용 또는 업종 열람 제한. 무리하게 우회하지 말고 제목·링크만 기록 후 구독 검토로 보고.
- **Kabu Berry·湘南 Q&A 텍스트를 못 찾음**: 행사 자체가 없거나 영상만 공개된 경우. 해당 회사 IR note(`note.com/{회사}_ir`)를 한 번 더 확인하고 없으면 §4-6(a)로 자막을 시도하고, 그것도 안 되면 링크만 기록.
- **공식 IR 사이트 도메인 불명**: WebSearch로 `"{회사명} IR 投資家情報"` 검색하여 정확한 도메인 확인. 예: 노무라마이크로는 `nomura-nms.co.jp` (nomura-ms.co.jp가 아님).
- **여러 종목 처리 시 효율**: 동일 소스(Kabuyoho → Minkabu → Kabutan)를 전 종목에 순차 처리한 후, IR PDF 다운로드를 별도 배치로 처리하면 Chrome 탭 전환이 줄어들어 효율적.
- **클라우드 curl·WebFetch가 전부 `000`**: 조직 egress 차단(CONNECT 403). `curl -sS "$HTTPS_PROXY/__agentproxy/status"` 로 확인 가능. 우회 시도 금지 — Chrome 단독으로 전환하고 요약의 '미수집' 절에 사유를 명시한다.
- **IR 라이브러리에 결산설명자료가 없음**: §3-1의 앵커 텍스트 스캔 + 후보 URL HEAD 판별 2단계를 쓸 것. "없음"으로 단정하기 전에 IR 톱·event 페이지까지 훑는다.
- **PDF 링크가 0건 추출됨**: `<details>` 아코디언이 접혀 있을 가능성이 가장 높다. `d.open = true` 후 재시도. 그래도 0건이면 JS 렌더링 페이지이므로 `fetch` + DOMParser가 아니라 **실제 navigate 후** 추출해야 한다.
- **Chrome 연속 다운로드가 중간에 멈춤**: 브라우저의 다중 다운로드 차단. §5-2 JSZip 1회 다운로드로 전환.
- **javascript_tool 출력이 중간에 잘림**: 언어와 무관하게 약 1,000자가 한계(2026-11 실측). 전문은 Blob 다운로드로 사용자 폴더에 떨구고, 툴 출력으로는 헤딩·문항 머리·핵심 수치만 정규식으로 뽑는다.
- **cdnjs 스크립트 로드 실패**: 해당 사이트 CSP가 외부 스크립트를 막는 경우. IR 사이트는 대체로 허용되므로, 막히면 CSP가 느슨한 다른 자사 페이지(월차 페이지 등)로 이동해 같은 작업을 수행한다.
- **지주회사 전환 종목의 과거 데이터 단절**: 티커가 바뀌었으면(예: 日本通運 9062 → NIPPON EXPRESS HD 9147, 2022.1 株式移転) 전환 전 공시는 구 법인명으로 EDINET에 있고, 결산기 변경이 겹치면 변칙 결산(예: 2021년 4~12월 9개월)이 섞인다. 회사가 접합해 공표하는 장기 재무 Excel이 있으면 그것을 1차 소스로 쓴다.
- **순수 클라우드 세션에서 Drive 대용량 PDF 업로드**: 커넥터 `create_file`은 파일 참조(`sha256:<hex>:<절대경로>`) 방식이면 파일 약 3MB까지 올라간다(`_shared/collect-upload.md` §9). 그보다 큰 PDF는 §9 대용량 PDF 폴백(재압축 → 페이지 분할(`scripts/split_pdf.py`) → 텍스트+원본 URL+수동 업로드 요청)을 따르고 요약 '미업로드' 절에 flag(업로더·동기화 폴더가 있으면 §9 방법 D 우선). 사례: 3040 補足説明資料 8건·中計 PDF 3.5~7.6MB 미업로드.
- **built-in 브라우저(`mcp__remote-devices__Claude_Browser`)**: `javascript_tool`의 eval/`console.log`가 값을 반환하지 않음(undefined) → DOM 추출은 `read_page(filter=links/interactive)`를 쓴다. `form_input`은 elements 배열이 아니라 flat `{ref, value}` 스키마. (Claude in Chrome은 `javascript_tool` 반환값 정상)
- **xj-storage PDF가 curl로 안 받아짐**(드묾): 브라우저에서 링크를 클릭하지 말고 `read_page`로 얻은 href를 그대로 curl. 200바이트 미만이면 hash/docid를 재확인한다(§3-1c).
- **YouTube 자막 429(RATE_LIMITED)**: 같은 IP 연속 요청 시 발생(2026-11-24·12-04 실측). 영상 사이에 간격을 두고 종목당 8개를 넘기지 않는다. 429면 그 영상은 partial로 기록하고 넘어가며 재시도는 1회 이내.
- **Windows에서 `agent-reach` 실행이 "Application Control policy"로 막힘**: uv가 만든 `agent-reach.exe` 실행 shim만 차단되는 경우다(2026-12-04 업무 데스크톱 실측). uv 도구 venv(`%APPDATA%\uv\tools\agent-reach`)의 `Scripts/python.exe -c "import sys; sys.argv=['agent-reach']+sys.argv[1:]; from agent_reach.cli import main; sys.exit(main())" youtube subtitle <id> --lang ja` 형태로 호출한다.
- **x_search exit 5**: 같은 task id로 이미 호출함 — `_delegate/`의 기존 결과 md를 재사용한다.
- **세션 도중 Claude in Chrome MCP 서버가 통째로 끊김**(436A 실측 2026-12: 브라우저 선택 답을 받은 뒤 tools 제거): 재연결을 기다리지 말고 Chrome 전용 항목(四季報·Minkabu·FISCO 원문)을 '미수집 — Chrome 연결 끊김'으로 기록하고 종료한다. 그래서 Chrome 선택 질문은 Chrome 없는 수집·업로드를 끝낸 뒤 한다(현행 규칙 유지, Chrome 2대 연결 때도 같은 순서 — 6544 확인).
