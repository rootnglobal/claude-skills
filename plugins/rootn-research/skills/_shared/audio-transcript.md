# 오디오·영상 transcript 규칙 (common-rules §9 분리본)

> `_shared/common-rules.md` §9에서 원문 그대로 옮겼다. 오디오·영상 전사 때만 읽는다. 업로드·검증은 `_shared/collect-upload.md` §9·common-rules §4.

## 9. 오디오·영상 transcript
- **오디오·영상 transcript (팟캐스트·인터뷰·설명회 — Claude가 음성에서 만드는 전사본)**: 공개 팟캐스트·오디오는 아래 경로가 1순위다. YouTube 영상은 자막(Agent Reach, 연결된 Chrome의 스크립트 패널)·사용자 제공(Gemini Neon 등, jp-research-collector §4-6)이 안 될 때의 폴백으로 쓴다.
  - 찾기: Apple Podcasts 링크면 show id로 `https://itunes.apple.com/lookup?id=<id>` → `feedUrl` → RSS의 해당 에피소드 `enclosure`(mp3). RSS에 `podcast:transcript` 태그가 있으면 그것부터 쓴다. 에피소드 검색은 `https://itunes.apple.com/search?term=<q>&media=podcast&entity=podcastEpisode&limit=200`(키 불필요, releaseDate·trackTimeMillis·episodeUrl).
  - 받기: `curl -L`. 클라우드 세션에서 itunes·anchor.fm·cloudfront·megaphone·podtrac·libsyn·acast·art19·blubrry·huggingface 접속 확인(2026-12-15). YouTube는 클라우드에서 봇 차단('Sign in to confirm')이라 자막·오디오 모두 안 된다 → 데스크톱 Agent Reach 또는 사용자 제공. 원본 오디오는 용량 때문에 Drive에 올리지 않고 링크만 머리말에 남긴다.
  - 전사: `pip install --break-system-packages faster-whisper` → `WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=<코어수>)`, `transcribe(beam_size=1, vad_filter=True, language="en", initial_prompt=<출연자·핵심 고유명사>)`. 일본어 등은 다국어 small/medium + `language` 지정. 파일 경로를 넘겨 `TypeError: open() got an unexpected keyword argument 'metadata_errors'`(설치된 av 버전 충돌)가 나면 ffmpeg로 16kHz mono s16le 디코딩한 numpy float32 배열을 넘긴다. 2코어에서 75분 오디오가 약 11분(small.en) — 백그라운드로 돌리고 진행만 확인한다.
  - 정리본 형식(사용자 요청 2026-12-15 "요약이 아니라 빠짐없이, 잘 읽히게"): 머리말(제목 — 쇼·회차·주제, 공개일·녹음일·길이, 진행자·게스트 직함, 원본 링크 — 에피소드·오디오·쇼 노트, 정리 방식 1줄 "자동 받아쓰기 후 정리. 요약·생략 없음, 말버릇·되풀이·맞장구·광고만 제거. 화자는 맥락으로 구분. [?] 잘 안 들린 부분, [ ] 정리자 보충. 인용 전 숫자는 오디오 확인") → 목차(주제 섹션 보통 8~25개, 각 [타임스탬프]) → 본문(섹션 제목 = 사용자 언어로 쓴 주제 + [타임스탬프], 발화는 화자별 문단 `**성:** [mm:ss] 본문`, 1시간 넘으면 [h:mm:ss], 본문은 원어 그대로 — 번역은 요청 시만).
  - 정리 규칙: 내용·숫자·고유명사·여담은 모두 남긴다(요약 금지). 말버릇·같은 말 반복·하다 만 문장·의미 없는 맞장구만 지우고 표현은 바꾸지 않는다. 오인식은 맥락상 확실할 때만 고치고 불확실하면 [?]/[불명확]. 화자의 사실 오류는 고치지 않고 [sic]. 광고·후원·면책 고지는 "(광고 생략 mm:ss–mm:ss)" 한 줄. 정리 뒤 원문의 숫자·핵심 고유명사 목록을 python으로 정리본과 대조해 누락 0을 확인한다.
  - 산출: md를 Drive에 Google 문서로 올린다(`create_file`, contentMimeType `text/markdown`, 변환 허용 — 제목·굵게·목록 유지 확인). 새 버전은 §4(`_v2`, 직전 버전 휴지통).
  - ir-meeting-transcript의 Transync 원문 저장은 원문 보존 목적이라 이 형식을 적용하지 않는다(정리본이 필요하면 별도 파일로 추가).
