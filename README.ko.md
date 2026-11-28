<div align="center">

# 🗞️ Card News Maker

**주제만 말하면 팩트를 확인한 인스타그램 카드뉴스를 만들어 주는 Claude 스킬**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Skill](https://img.shields.io/badge/Claude-Skill-D97757)](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![Languages](https://img.shields.io/badge/cards-EN%20%7C%20KO-success)](#사용법)

[English](README.md) | 한국어

![Card News Maker 미리보기](docs/preview.png)

</div>

> "반도체로 카드뉴스 만들어줘"
> → 최근 소식 검색 → 출처 확인 → 카드 문구 작성 → 팩트체크 → PNG 렌더링 → 지정한 폴더에 저장

## 목차
- [특징](#특징)
- [샘플](#샘플)
- [빠른 시작](#빠른-시작)
- [설치](#설치)
- [사용법](#사용법)
- [동작 방식](#동작-방식)
- [결과물](#결과물)
- [렌더러만 따로 쓰기](#렌더러만-따로-쓰기)
- [자주 묻는 질문](#자주-묻는-질문)
- [기여하기](#기여하기)
- [라이선스](#라이선스)

## 특징

- 🎯 **주제 자유 지정**: AI, 반도체, 전기차, 게임, 정책 등 어떤 주제든 돼요.
- ✅ **팩트만**: 공식 출처(뉴스룸, 보도자료, 공시, 정부 발표)나 서로 다른 언론 2곳 이상에서 확인한 소식만 카드에 넣어요. 유출, 루머, 전망은 따로 정리하고 카드에는 넣지 않아요.
- 🃏 **소식 1개 = 카드 1장**: 핵심 숫자, 제목, 본문 3문장, 핵심 정리 표, 출처가 들어가요.
- 🔍 **팩트체크 표**: 문장마다 근거 링크를 `factcheck.md`에 남겨요. 원하면 별도 에이전트가 한 번 더 검증해요.
- 📐 **글 넘침 검사**: 글이 카드 밖으로 넘치면 줄여서 다시 그려요.
- 🎨 **내 브랜드로**: 포인트 색, 브랜드 이름, 핸들을 바꿀 수 있어요. 색은 HEX 하나만 주면 나머지 색이 자동으로 맞춰져요.
- 🌏 **한국어·영어**: 같은 사실로 한 언어만 만들거나 두 언어 모두 만들어요. 한국어는 [im-not-ai](https://github.com/epoko77-ai/im-not-ai) 규칙으로 다듬을 수 있어요.
- 📁 **원하는 곳에 저장**: 로컬 폴더(기본 `./card-news/`)에 저장하고, 구글 드라이브 도구가 연결돼 있으면 드라이브 폴더에도 저장해요.

## 샘플

한 세트는 표지, 소식마다 카드 1장, 마무리 카드로 구성돼요.

| 표지 | 소식 | 마무리 |
|:---:|:---:|:---:|
| <img src="docs/samples/ko_cover.png" width="260"> | <img src="docs/samples/ko_story.png" width="260"> | <img src="docs/samples/ko_closing.png" width="260"> |

**영어 세트** (같은 사실, `"lang": "en"`)

| 표지 | 소식 | 마무리 |
|:---:|:---:|:---:|
| <img src="docs/samples/en_cover.png" width="260"> | <img src="docs/samples/en_story.png" width="260"> | <img src="docs/samples/en_closing.png" width="260"> |

**포인트 색**: HEX 하나로 전체 색이 바뀌어요 (`"accent": "#12B886"`)

| `#12B886` | `#E8590C` | `#7048E8` |
|:---:|:---:|:---:|
| <img src="docs/samples/accent_green.png" width="260"> | <img src="docs/samples/accent_orange.png" width="260"> | <img src="docs/samples/accent_purple.png" width="260"> |

## 빠른 시작

**Claude Code**: 저장소를 받을 필요 없이 명령 두 줄이면 돼요.

```
/plugin marketplace add spro1/card-news-skill
/plugin install card-news-maker@card-news-skill
```

**Claude 앱 (claude.ai / 데스크톱)**: [`card-news-maker.zip`](https://github.com/spro1/card-news-skill/releases/latest/download/card-news-maker.zip)을 받아 **설정 → 기능 → 스킬**에서 업로드해요.

그다음 이렇게 요청해요.

```
반도체로 카드뉴스 만들어줘
```

처음 실행할 때 Playwright와 아이콘은 Claude가 알아서 설치해요.

## 설치

### 필요한 것

| | 버전 | 용도 |
|---|---|---|
| Python | 3.9+ | 렌더러 |
| [Playwright](https://playwright.dev/python/) + Chromium | 최신 | HTML → PNG |
| Node.js / npm | 18+ | 아이콘 설치 |
| [lucide-static](https://www.npmjs.com/package/lucide-static) | 0.460.0 | 아이콘 (ISC) |
| Noto Sans CJK KR | — | 한글 표시 (한국어 카드에만 필요) |

한글 글꼴 설치:
- macOS: `brew install --cask font-noto-sans-cjk-kr`
- Ubuntu/Debian: `sudo apt install fonts-noto-cjk`

### Claude Code

**플러그인으로 설치 (추천)**: 이 저장소를 플러그인 마켓플레이스로 추가하고 스킬을 설치해요.

```
/plugin marketplace add spro1/card-news-skill
/plugin install card-news-maker@card-news-skill
```

Claude Code 2.1.275 이상이면 한 줄로도 돼요.

```
/plugin install card-news-maker --marketplace spro1/card-news-skill
```

터미널에서는 `claude plugin marketplace add spro1/card-news-skill`, `claude plugin install card-news-maker@card-news-skill`로 같은 작업을 해요. 나중에 업데이트하려면 `/plugin marketplace update card-news-skill`을 실행해요.

**직접 복사**: 스킬을 개인 스킬 폴더에 복사해요. 팀과 같이 쓰려면 프로젝트 안의 `.claude/skills/`에 넣으면 돼요.

```bash
git clone https://github.com/spro1/card-news-skill.git
cp -r card-news-skill/skills/card-news-maker ~/.claude/skills/
```

어느 방법이든 Playwright와 아이콘은 첫 실행 때 Claude가 설치해요([필요한 것](#필요한-것) 참고). 한글 폰트만 직접 설치하면 돼요.

### Claude 앱 (claude.ai / 데스크톱)

1. 최신 릴리스에서 [`card-news-maker.zip`](https://github.com/spro1/card-news-skill/releases/latest/download/card-news-maker.zip)을 내려받아요.
2. **설정 → 기능 → 스킬**에서 zip을 업로드해요.
3. 아무 대화에서나 카드뉴스를 요청해요. 코드 실행 기능이 켜져 있어야 해요.

## 사용법

원하는 걸 그냥 말하면 돼요. 말하지 않은 값은 기본값을 써요.

```text
반도체로 카드뉴스 만들어줘
AI 카드뉴스, 한국 소식 2개 이상, 한국어랑 영어 둘 다, 저장은 ~/Desktop/cards
전기차 이번 주 소식 카드뉴스. 브랜드 "EV 브리핑", 핸들 @ev.brief, 색 #12B886
Make card news about gaming, last 3 days
```

### 설정값

| 설정 | 기본값 | 예시 |
|---|---|---|
| 주제 | *(필수)* | `반도체` |
| 기간 | 최근 24시간 | `이번 주`, `최근 3일` |
| 항목 수 | 5개 목표, 최대 8개 (확인된 것만) | `3개` |
| 언어 | 요청한 언어 | `한국어랑 영어 둘 다` |
| 꼭 넣을 조건 | — | `한국 소식 2개 이상` |
| 브랜드 | 주제 이름 | `EV 브리핑` |
| 핸들 | 비움 | `@ev.brief` |
| 포인트 색 | `#007AFF` | `#12B886` |
| 저장 폴더 | `./card-news/` | `~/Desktop/cards` 또는 구글 드라이브 폴더 링크 |

## 동작 방식

```
 주제
   │
   ▼
 1. 검색 ───── 기간 안의 소식
   │
   ▼
 2. 확인 ───── 공식 출처 또는 언론 2곳 이상, 날짜 확인
   │            (유출·루머·전망 → "미확인 소식" 목록)
   ▼
 3. 작성 ───── 제목 · 핵심 숫자 · 본문 3문장 · 핵심 정리 · 출처
   │
   ▼
 4. 윤문 ───── 한국어만, 선택 (im-not-ai 규칙, 변경률 확인)
   │
   ▼
 5. 팩트체크 ─ 문장마다 출처 대조 (선택: 별도 에이전트 검증)
   │
   ▼
 6. 렌더링 ─── render_cards.py → 1080×1350 PNG, 넘침 검사 후 재렌더링
   │
   ▼
 7. 저장 ───── PNG + caption.txt + factcheck.md → 지정한 폴더
```

Claude가 따르는 전체 절차는 [`skills/card-news-maker/SKILL.md`](skills/card-news-maker/SKILL.md)에 있어요.

## 결과물

```
card-news/
└── 2026-11-28_반도체/
    ├── ko/
    │   ├── card_01.png        # 표지
    │   ├── card_02.png … card_NN.png
    │   └── …                  # 마무리 카드
    ├── caption.txt            # 출처와 해시태그가 들어간 캡션
    └── factcheck.md           # 문장 ↔ 출처 표
```

카드는 1080×1350(인스타그램 4:5 세로)이에요.

| 카드 | 내용 |
|---|---|
| 표지 | 브랜드, 날짜, 제목, 소식 목록 |
| 소식 | 분류, 핵심 숫자와 아이콘, 제목, 본문 3문장, 핵심 정리 표, 출처, 핸들 |
| 마무리 | 소식 목록과 짧은 태그, 팔로우 안내 (다크 테마) |

## 렌더러만 따로 쓰기

렌더러는 파이썬 파일 하나라서 Claude 없이도 쓸 수 있어요.

```bash
cd skills/card-news-maker && npm install lucide-static@0.460.0 && cd -
python3 skills/card-news-maker/scripts/render_cards.py examples/sample_ko.json out/
```

입력 형식은 [`examples/`](examples/)와 [README(영문)](README.md#use-the-renderer-on-its-own)를 보세요. 글이 카드에 다 들어가지 않으면 `OVERFLOW card_NN <px>`를 출력해요. 아이콘은 실행 인자 → `$LUCIDE_ICONS` → 스킬 옆 `node_modules` → 현재 폴더 `node_modules` 순서로 찾고, 못 찾으면 아이콘 없이 그려요.

## 자주 묻는 질문

**인스타그램에 자동으로 올리나요?**
아니요. 게시나 메시지 발송, 공유 설정 변경은 하지 않아요. 카드를 확인한 뒤 직접 올리세요.

**내용을 믿어도 되나요?**
확인된 소식만 쓰고 문장별 근거를 `factcheck.md`에 남기지만, AI도 실수할 수 있어요. **올리기 전에 꼭 직접 확인하세요.**

**기사 사진을 쓰나요?**
아니요. 저작권 문제를 피하려고 글과 [Lucide](https://lucide.dev) 아이콘만 써요.

**매일 아침 자동으로 돌릴 수 있나요?**
네. 예약 작업(또는 Claude Code + cron/CI)에 스킬 이름과 설정값을 적어 두면 돼요. 같은 소식이 반복되지 않게 저장 폴더에 `history.txt`를 남겨요.

**한글이 네모로 나와요.**
Noto Sans CJK KR 글꼴을 설치하세요([필요한 것](#필요한-것) 참고).

## 기여하기

이슈와 PR 모두 환영해요. 새 레이아웃, 다른 언어, 아이콘 매핑 개선, 다른 크기(스토리 9:16, 정사각형 1:1) 등.

1. 저장소를 포크하고 브랜치를 만드세요.
2. 렌더러를 테스트하세요: `python3 skills/card-news-maker/scripts/render_cards.py examples/sample_ko.json out/`
3. 카드 스크린샷을 첨부해 PR을 올려 주세요.

## 라이선스

[MIT](LICENSE)

함께 쓰는 구성 요소:
- [Lucide](https://lucide.dev) 아이콘: ISC
- [Playwright](https://playwright.dev): Apache-2.0
- [im-not-ai](https://github.com/epoko77-ai/im-not-ai): MIT (선택, 실행할 때 내려받음)

> `examples/`의 예시 데이터는 2026-11-28 기준 공개 뉴스를 요약한 것으로, 시연용이에요.
