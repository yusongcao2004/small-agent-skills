# Small agent skills

[English](README.md) · 简体中文 · [Deutsch](README.de.md)

我在这里放了两个互相独立的 skill。每个都是一个 Markdown 文件。下面的安装命令我是在一份全新副本的根目录下运行的。复制命令在替换已有的说明文件之前会先询问。

## 桌面归档

我在 macOS 上用这个 skill 为一个文件夹规划归档。它用 `find` 和 `file` 检查顶层内容，包括隐藏条目。我可以把 `DESKTOP_DIR` 设为一个绝对目录路径。不设置这个变量时，skill 从 `$HOME/Desktop` 开始。

```sh
mkdir -p "$HOME/.agents/skills/desktop-archive-organizer"
cp -i desktop-archive-organizer/SKILL.md "$HOME/.agents/skills/desktop-archive-organizer/"
```

在一个新的 Codex 会话里，我说出 skill 名称和文件夹，让它给出建议的移动清单。在要求执行移动之前，我会逐项查看每个条目会被移到哪里。移动文件可能会让指向它旧位置的链接失效。

## HTML 幻灯片

我用这个 Claude Code skill 制作宽屏 HTML 幻灯片，包括中英文混排的演示稿。它需要另外安装 `frontend-slides` 插件。我用的是那个插件的模板、样式表和 PDF 导出器。

```sh
mkdir -p "$HOME/.claude/skills/keynote-apple-deck"
cp -i keynote-apple-deck/SKILL.md "$HOME/.claude/skills/keynote-apple-deck/"
```

要做演示稿时，我把 skill 名称和我的大纲交给 Claude Code。如果插件位置由我自己提供，我会把 `FRONTEND_SLIDES_DIR` 设为包含 `viewport-base.css`、`html-template.md` 和 `scripts/export-pdf.sh` 的目录。这个 skill 要求用 Playwright 和 Chromium 检查渲染出来的幻灯片，并用插件的导出器生成 PDF。

## 离线检查

我在 macOS 上从仓库根目录用 Python 3 运行 shell 示例和安装检查，然后用 Node.js 检查幻灯片动画示例。两套测试都使用本地 fixture。

```sh
python3 -B tests/smoke.py
node tests/magic-move.cjs
```
