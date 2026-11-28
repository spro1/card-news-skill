<div align="center">

# 🗞️ Card News Maker

**A Claude skill that turns any topic into a fact-checked Instagram card-news set.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Skill](https://img.shields.io/badge/Claude-Skill-D97757)](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB.svg)](https://www.python.org/)
[![Languages](https://img.shields.io/badge/cards-EN%20%7C%20KO-success)](#settings)

English | [한국어](README.ko.md)

![Card News Maker preview](docs/preview_en.png)

</div>

> "Make card news about semiconductors"
> → search recent news → verify sources → write cards → fact-check → render PNGs → save to your folder

## Contents
- [Features](#features)
- [Samples](#samples)
- [Quick start](#quick-start)
- [Installation](#installation)
- [Usage](#usage)
- [How it works](#how-it-works)
- [Output](#output)
- [Use the renderer on its own](#use-the-renderer-on-its-own)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

## Features

- 🎯 **Any topic** — AI, semiconductors, EVs, gaming, policy… you name it.
- ✅ **Facts only** — a story makes it onto a card only if it was confirmed by a primary source (newsroom, press release, filing, government notice) or by two independent outlets. Leaks, rumors and forecasts are listed separately, never on the cards.
- 🃏 **One story per card** — headline number, title, a 3-sentence summary, a key-facts table, and sources.
- 🔍 **Fact-check sheet** — every sentence is mapped to its source URL in `factcheck.md`. Optionally verified by a second, independent agent.
- 📐 **Overflow guard** — the renderer flags any card whose text doesn't fit, and the skill shortens and re-renders it.
- 🎨 **Your brand** — accent color, brand label and handle are settings; the whole palette is derived from one HEX.
- 🌏 **Korean & English** — make one set or both from the same facts. Korean text can be polished with [im-not-ai](https://github.com/epoko77-ai/im-not-ai).
- 📁 **Saves where you want** — any local folder (default `./card-news/`), or a Google Drive folder when a Drive tool is connected.

## Samples

Every set is a cover, one card per story, and a closing card.

| Cover | Story | Closing |
|:---:|:---:|:---:|
| <img src="docs/samples/en_cover.png" width="260"> | <img src="docs/samples/en_story.png" width="260"> | <img src="docs/samples/en_closing.png" width="260"> |

**Korean set** (same facts, `"lang": "ko"`)

| Cover | Story | Closing |
|:---:|:---:|:---:|
| <img src="docs/samples/ko_cover.png" width="260"> | <img src="docs/samples/ko_story.png" width="260"> | <img src="docs/samples/ko_closing.png" width="260"> |

**Accent colors** — one HEX sets the whole palette (`"accent": "#12B886"`)

| `#12B886` | `#E8590C` | `#7048E8` |
|:---:|:---:|:---:|
| <img src="docs/samples/accent_green.png" width="260"> | <img src="docs/samples/accent_orange.png" width="260"> | <img src="docs/samples/accent_purple.png" width="260"> |

## Quick start

**Claude Code** — two commands, no cloning:

```
/plugin marketplace add spro1/card-news-skill
/plugin install card-news-maker@card-news-skill
```

**Claude apps (claude.ai / desktop)** — download [`card-news-maker.zip`](https://github.com/spro1/card-news-skill/releases/latest/download/card-news-maker.zip) and upload it under **Settings → Capabilities → Skills**.

Then ask:

```
Make card news about semiconductors
```

On the first run Claude installs Playwright and the icon set by itself.

## Installation

### Requirements

| | Version | Why |
|---|---|---|
| Python | 3.9+ | renderer |
| [Playwright](https://playwright.dev/python/) + Chromium | latest | HTML → PNG |
| Node.js / npm | 18+ | installs the icon set |
| [lucide-static](https://www.npmjs.com/package/lucide-static) | 0.460.0 | icons (ISC) |
| Noto Sans CJK KR | — | Korean text (only needed for Korean cards) |

Install the Korean font:
- macOS: `brew install --cask font-noto-sans-cjk-kr`
- Ubuntu/Debian: `sudo apt install fonts-noto-cjk`

### Claude Code

**Plugin (recommended).** Add this repository as a plugin marketplace and install the skill:

```
/plugin marketplace add spro1/card-news-skill
/plugin install card-news-maker@card-news-skill
```

On Claude Code 2.1.275 or later you can do it in one step:

```
/plugin install card-news-maker --marketplace spro1/card-news-skill
```

From a terminal, the same commands are `claude plugin marketplace add spro1/card-news-skill` and `claude plugin install card-news-maker@card-news-skill`. Update later with `/plugin marketplace update card-news-skill`.

**Manual copy.** Copy the skill into your personal skills folder (or `.claude/skills/` inside a project to share it with your team):

```bash
git clone https://github.com/spro1/card-news-skill.git
cp -r card-news-skill/skills/card-news-maker ~/.claude/skills/
```

Either way, Claude installs Playwright and the icon set on the first run (see [Requirements](#requirements)). You only need to install the Korean font yourself.

### Claude apps (claude.ai / desktop)

1. Download [`card-news-maker.zip`](https://github.com/spro1/card-news-skill/releases/latest/download/card-news-maker.zip) from the latest release.
2. Open **Settings → Capabilities → Skills** and upload the zip.
3. Ask for card news in any chat. Code execution must be turned on.

## Usage

Just describe what you want. Anything you leave out falls back to a default.

```text
Make card news about semiconductors
AI card news, at least 2 Korea-related stories, Korean and English, save to ~/Desktop/cards
EV news from this week as card news. Brand "EV Brief", handle @ev.brief, color #12B886
카드뉴스 만들어줘: 게임 업계 소식, 최근 3일
```

### Settings

| Setting | Default | Example |
|---|---|---|
| Topic | *(required)* | `semiconductors` |
| Period | last 24 hours | `this week`, `last 3 days` |
| Stories | aim for 5, max 8 (verified only) | `3 stories` |
| Language | your language | `Korean and English` |
| Must include | — | `at least 2 Korea-related stories` |
| Brand | topic name | `EV Brief` |
| Handle | empty | `@ev.brief` |
| Accent color | `#007AFF` | `#12B886` |
| Output folder | `./card-news/` | `~/Desktop/cards` or a Google Drive folder link |

## How it works

```
 Topic
   │
   ▼
 1. Search ─── news within the period
   │
   ▼
 2. Verify ─── primary source or 2 independent outlets, date checked
   │            (leaks / rumors / forecasts → "Unconfirmed" list)
   ▼
 3. Write ──── title · headline number · 3-sentence body · facts · sources
   │
   ▼
 4. Polish ─── Korean only, optional (im-not-ai rules, change-rate check)
   │
   ▼
 5. Fact-check  every sentence ↔ source URL (optional second agent)
   │
   ▼
 6. Render ─── render_cards.py → 1080×1350 PNG, overflow check & retry
   │
   ▼
 7. Save ───── PNGs + caption.txt + factcheck.md → your folder
```

The full procedure Claude follows is in [`skills/card-news-maker/SKILL.md`](skills/card-news-maker/SKILL.md).

## Output

```
card-news/
└── 2026-11-28_semiconductors/
    ├── en/
    │   ├── card_01.png        # cover
    │   ├── card_02.png … card_NN.png
    │   └── …                  # closing card
    ├── caption.txt            # ready-to-paste caption with sources + hashtags
    └── factcheck.md           # sentence → source table
```

Cards are 1080×1350 (Instagram 4:5 portrait):

| Card | Contents |
|---|---|
| Cover | brand, date, title, list of stories |
| Story | category, headline number + icon, title, 3-sentence body, facts table, sources, handle |
| Closing | story list with short tags, call to follow (dark theme) |

## Use the renderer on its own

The renderer is a single Python file and works without Claude:

```bash
cd skills/card-news-maker && npm install lucide-static@0.460.0 && cd -
python3 skills/card-news-maker/scripts/render_cards.py examples/sample_en.json out/
```

Input format (see [`examples/`](examples/)):

```json
{
  "lang": "en",
  "brand": "My Card News",
  "handle": "@your_handle",
  "meta": "Nov 28 (Sat)",
  "accent": "#007AFF",
  "cover": { "title": "Today in\nIT & AI" },
  "items": [
    {
      "name": "OpenAI fixes GPT-6.2 usage billing",
      "category": "AI · Services",
      "icon": "wallet",
      "stat": "40% faster",
      "stat_label": "Astra limits reached",
      "body": "Three sentences on what happened and why it matters.",
      "facts": [["Launched", "Nov 17, 2026"], ["Sol", "Limits hit 25% faster"]],
      "sources": ["The Next Web", "Decrypt"],
      "short": "Limits"
    }
  ],
  "next": "See you tomorrow morning."
}
```

If a card's text doesn't fit, the renderer prints `OVERFLOW card_NN <px>`. Icons are looked up in this order: CLI argument → `$LUCIDE_ICONS` → `node_modules` next to the skill → `./node_modules`. If none is found, cards render without icons.

## FAQ

**Does it post to Instagram?**
No. It never posts, messages or changes sharing settings. You review the cards and upload them yourself.

**Can I trust the content?**
The skill only uses verified stories and writes a sentence-by-source `factcheck.md`, but AI can still make mistakes. **Always review before posting.**

**Does it use news photos?**
No. To avoid copyright issues, cards use only text and [Lucide](https://lucide.dev) icons.

**Can I run it every morning?**
Yes. Put the skill name and your settings in a scheduled task (or cron/CI with Claude Code). The skill keeps a `history.txt` in the output folder to avoid repeating stories.

**The Korean text shows as boxes.**
Install Noto Sans CJK KR (see [Requirements](#requirements)).

## Contributing

Issues and pull requests are welcome — new layouts, more languages, better icon mapping, other output sizes (stories 9:16, square 1:1).

1. Fork the repo and create a branch.
2. Test the renderer: `python3 skills/card-news-maker/scripts/render_cards.py examples/sample_en.json out/`
3. Open a pull request with a screenshot of the cards.

## License

[MIT](LICENSE)

Third-party components:
- [Lucide](https://lucide.dev) icons — ISC
- [Playwright](https://playwright.dev) — Apache-2.0
- [im-not-ai](https://github.com/epoko77-ai/im-not-ai) — MIT (optional, fetched at run time)

> The sample data in `examples/` summarizes public news as of 2026-11-28 and is provided for demonstration only.
