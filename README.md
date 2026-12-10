# Small agent skills

English · [简体中文](README.zh-CN.md) · [Deutsch](README.de.md)

I keep two independent skills here. Each is a single Markdown file. I run the installation commands below from the root of a fresh copy. The copy commands ask before replacing an existing instruction file.

## Desktop archive

I use this skill on macOS to plan an archive for a folder. It uses `find` and `file` to inspect the top level, including hidden entries. I can set `DESKTOP_DIR` to an absolute directory path. With that variable unset, the skill starts at `$HOME/Desktop`.

```sh
mkdir -p "$HOME/.agents/skills/desktop-archive-organizer"
cp -i desktop-archive-organizer/SKILL.md "$HOME/.agents/skills/desktop-archive-organizer/"
```

In a new Codex session, I name the skill and the folder and ask for a proposed move list. I review where each item would go before asking for the moves. Moving a file can break links to its old location.

## HTML slides

I use this Claude Code skill for widescreen HTML slides, including decks that mix Chinese and English. It needs a separate installation of the `frontend-slides` plugin. I use that plugin's template, stylesheet and PDF exporter.

```sh
mkdir -p "$HOME/.claude/skills/keynote-apple-deck"
cp -i keynote-apple-deck/SKILL.md "$HOME/.claude/skills/keynote-apple-deck/"
```

For a deck request, I give Claude Code the skill name and my outline. If I supply the plugin location myself, I set `FRONTEND_SLIDES_DIR` to the directory containing `viewport-base.css`, `html-template.md` and `scripts/export-pdf.sh`. The skill calls for Playwright and Chromium to check rendered slides, and the plugin's exporter to produce a PDF.

## Offline checks

From the repository root on macOS, I run the shell examples and installation checks with Python 3, then check the slide animation example with Node.js. Both suites use local fixtures.

```sh
python3 -B tests/smoke.py
node tests/magic-move.cjs
```
