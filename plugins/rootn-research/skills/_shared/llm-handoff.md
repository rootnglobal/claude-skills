# 다른 LLM 전달물 (공통 규칙 §15)

> `_shared/common-rules.md`에서 분리한 절. 다른 LLM에 넘길 내용을 만들 때만 읽는다. §4·§12는 common-rules의 절이다.

## 15. 다른 LLM에 넘길 내용은 Drive 파일로, 채팅에는 링크로
- ChatGPT·Gemini·Grok 등 다른 LLM이 읽거나 실행할 내용(지시문, 예약 작업에 붙일 문구, 입력 자료 목록, 검토 요청, 결정 공유)은 채팅 본문이 아니라 Drive 파일로 남긴다. 위치: ChatGPT는 `Investment Research/_handoff/to_gpt/`, 그 밖의 LLM은 `_handoff/to_<대상>/`(없으면 만든다). 상대가 Claude에게 넘기는 것은 `_handoff/inbox/`.
- 이유: 사용자가 ChatGPT에 주 1회 `to_gpt/`를 읽게 하므로 Drive에 있어야 전달이 빠지지 않고, 나중에 무엇을 넘겼는지 찾을 수 있다.
- 파일: ASCII 이름 `<주제>_<YYYYMMDD>.md`. 첫 줄에 대상(어느 작업·프로젝트)과 할 일 한 줄, 이어서 그대로 붙여 넣을 문구와 배경. 업로드 후 §4로 검증한다.
- 사용자가 지금 바로 붙여 넣어야 하는 경우에도 채팅에는 그 파일의 Drive 링크와 한 줄 요약만 주고 본문을 다시 적지 않는다. 상대 LLM이 Drive를 읽을 수 있으면 "이 파일 읽고 적용해" + 링크를 붙여 넣도록 안내한다.
- Claude Code·Codex 지시문은 지금처럼 Drive `Skill/` 폴더 txt와 한 줄 실행 문구(§12, desktop-code-run-guide)로 한다.
