# Small agent skills

[English](README.md) · [简体中文](README.zh-CN.md) · Deutsch

Ich habe hier zwei voneinander unabhängige Skills. Jeder ist eine einzelne Markdown-Datei. Die Installationsbefehle unten führe ich im Wurzelverzeichnis einer frischen Kopie aus. Die Kopierbefehle fragen nach, bevor sie eine vorhandene Anweisungsdatei ersetzen.

## Desktop-Archiv

Ich nutze diesen Skill unter macOS, um ein Archiv für einen Ordner zu planen. Er prüft mit `find` und `file` die oberste Ebene, einschließlich versteckter Einträge. Ich kann `DESKTOP_DIR` auf einen absoluten Verzeichnispfad setzen. Ist die Variable nicht gesetzt, beginnt der Skill bei `$HOME/Desktop`.

```sh
mkdir -p "$HOME/.agents/skills/desktop-archive-organizer"
cp -i desktop-archive-organizer/SKILL.md "$HOME/.agents/skills/desktop-archive-organizer/"
```

In einer neuen Codex-Session nenne ich den Skill und den Ordner und bitte um eine vorgeschlagene Verschiebeliste. Ich prüfe, wohin jeder Eintrag kommen würde, bevor ich um die Verschiebungen bitte. Das Verschieben einer Datei kann Links auf ihren alten Ort kaputt machen.

## HTML-Folien

Ich nutze diesen Claude Code Skill für HTML-Folien im Breitbildformat, auch für Decks, in denen Chinesisch und Englisch gemischt sind. Er braucht eine separate Installation des Plugins `frontend-slides`. Ich verwende die Vorlage, das Stylesheet und den PDF-Exporter dieses Plugins.

```sh
mkdir -p "$HOME/.claude/skills/keynote-apple-deck"
cp -i keynote-apple-deck/SKILL.md "$HOME/.claude/skills/keynote-apple-deck/"
```

Für eine Deck-Anfrage gebe ich Claude Code den Namen des Skills und meine Gliederung. Wenn ich den Ort des Plugins selbst angebe, setze ich `FRONTEND_SLIDES_DIR` auf das Verzeichnis, das `viewport-base.css`, `html-template.md` und `scripts/export-pdf.sh` enthält. Der Skill sieht Playwright und Chromium vor, um die gerenderten Folien zu prüfen, und den Exporter des Plugins, um ein PDF zu erzeugen.

## Offline-Prüfungen

Im Wurzelverzeichnis des Repositorys unter macOS führe ich die Shell-Beispiele und die Installationsprüfungen mit Python 3 aus und prüfe dann das Beispiel für die Folienanimation mit Node.js. Beide Testsuiten nutzen lokale Fixtures.

```sh
python3 -B tests/smoke.py
node tests/magic-move.cjs
```
