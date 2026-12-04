---
name: keynote-apple-deck
description: Create a single-file, 16:9 HTML presentation with Keynote-style typography and motion, or restyle an existing HTML deck. Use this add-on with the separately installed frontend-slides plugin for English, Chinese or mixed-language slides.
---

# Keynote-style HTML decks

Use the installed `frontend-slides` plugin for its 1920 × 1080 stage, controller, inline editor and PDF export. This instruction file adds the visual and motion rules. Keep the deck and its outputs in the project folder.

## Locate the engine

Set `FRONTEND_SLIDES_DIR` to the skill directory reported by the host if available. An empty or unset value searches the plugin cache under `CLAUDE_CONFIG_DIR` (default `$HOME/.claude`). This lookup prints one stylesheet path per complete installation. It skips paths containing control characters so a filename cannot appear as two results.

```sh
(
  if [ -n "${FRONTEND_SLIDES_DIR:-}" ]; then
    CDPATH= cd -- "$FRONTEND_SLIDES_DIR/." || exit 1
    set -- ./viewport-base.css -prune
  else
    CDPATH= cd -- "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins" || exit 1
    set -- . -path '*/frontend-slides/*' -name viewport-base.css
  fi

  matches=$(find "$@" -exec sh -c '
    for css do
      path=${PWD%/}/${css#./}
      case "$path" in
        *[[:cntrl:]]*) echo "Skipping a plugin path containing a control character" >&2; continue ;;
      esac
      for asset in viewport-base.css html-template.md scripts/export-pdf.sh; do
        file=${path%/*}/$asset
        if [ ! -f "$file" ] || [ ! -r "$file" ] || [ ! -s "$file" ]; then
          printf "Missing, empty or unreadable plugin asset: %s\n" "$file" >&2
          continue 2
        fi
      done
      printf "%s\n" "$path"
    done
  ' sh {} +) || exit 1
  if [ -z "$matches" ]; then
    echo "No complete frontend-slides installation found" >&2
    exit 1
  fi
  printf '%s\n' "$matches"
)
```

If several paths appear, match the directory to the active plugin version before using it. Read its `viewport-base.css`, `html-template.md` and `scripts/export-pdf.sh`. Follow that installation's template for the stage, controller and editor, and retain any notices required for assets embedded in the deck. Skip the plugin's style previews unless the user asks for other styles.

## Layout

- Give each slide one focal point and one idea. Let the speaker supply detail. Use more slides when text would scroll or overflow.
- Use a black or white full-bleed background. On black, use `#f5f5f7` for text and `#86868b` for secondary text. On white or `#f5f5f7`, use `#1d1d1f` and `#6e6e73`. If one keyword or number needs an accent, use `#0071e3` on light or `#2997ff` on dark.
- Use an 8 px spacing grid and 120 px side padding at stage size. Set the main statement slightly above the geometric center. Use real full-bleed photos when an image earns its space. A slide can consist entirely of type.
- Omit borders, shadows and decorative cards. When a group needs a container, use a 24 px corner radius with a fill of `rgba(255,255,255,0.06)` on dark or `#f5f5f7` on light.
- Omit emoji, badge rows, decorative icon grids and walls of cards. Avoid glow, neon, beams, particles, shimmer, bounce, overshoot, 3D tilt, magnetic buttons, custom cursors, gradient blobs, grain, glitches and aurora effects.

## Typography

Use locally installed fonts first. An optional Google Fonts link for Inter Tight and Noto Sans SC is acceptable if the deck still renders correctly with remote fonts blocked.

```css
:root {
  --font-display: -apple-system, "SF Pro Display", "Inter Tight", "PingFang SC", "Noto Sans SC", sans-serif;
  --font-body: -apple-system, "SF Pro Text", "Inter", "PingFang SC", "Noto Sans SC", sans-serif;
  --font-mono: "SF Mono", ui-monospace, "JetBrains Mono", monospace;
}
```

At 1920 × 1080, set the main statement at 144–176 px and weight 700, section titles at 96 px and weight 600, and body text at 40 px and weight 400. Use the secondary text color for captions at 26 px and footnotes at 22 px.

Use `-0.02em` to `-0.03em` tracking on Latin display text. Leave CJK letter spacing at its default. Use line heights of 1.05 for Latin headings, 1.2 for CJK headings and 1.5 for CJK body text. Balance headings with `text-wrap: balance` and use `text-wrap: pretty` for body text. Check CJK line breaks for stranded punctuation. Use Latin digits with `font-variant-numeric: tabular-nums` and a thin space (`&thinsp;`) between a CJK run and a Latin word or number.

## Slide types

1. **Statement.** One sentence at the largest type size.
2. **Number.** One large number that counts up, a one-line label and an optional secondary line.
3. **Title and support.** A title at top left and one to three short lines, revealed one per keypress.
4. **Timeline.** A horizontal hairline with up to eight nodes. Use Magic Move to focus on one node on the next slide.
5. **Comparison.** Two columns with a hairline divider and up to three lines on each side.
6. **Photo and caption.** One full-bleed photo with a slow push-in and a caption at bottom left.
7. **Footnoted fact.** Give every concrete figure, rule, deadline or required action a source line at bottom left. Use the document, clause and actual check date, for example `Source: <document> §<clause> · checked YYYY-MM-DD`. Write the label in the deck's language.
8. **Closing.** A final statement or a single line with contact information supplied for the presentation. Omit closing clip art.

## Navigation and motion

Limit animation to dissolves, shared-element moves (Magic Move), builds, slow photo push-ins and number count-ups. When `prefers-reduced-motion: reduce` matches, cut instantly, including showing the final number and a still image.

- Crossfade for 500–600 ms with `ease-in-out`. Keep both slides visible during the fade and hide the outgoing slide when it ends.
- Use `cubic-bezier(0.22, 1, 0.36, 1)` for builds. Fade in with up to 16 px of translation over 400–500 ms. Stagger at most four items, 60–80 ms apart. Scale a full-bleed photo from 1.00 to 1.04 over 8–12 s.
- Put the same unique `data-magic` value on corresponding elements in adjacent slides. For a shared-element move, measure the outgoing and incoming rectangles while both slides have layout. Apply the inverse transform to the incoming element, then animate to its final position over 600–700 ms using the build easing. Animate only transform and opacity. Scale text to interpolate its size.

Pass the stage's rendered width divided by its design width as `stageScale`. The stage must scale uniformly. Mark a separate, untransformed block wrapper for each moving object. Put any rotation, build or photo effect inside that wrapper. The two rectangles are measured in viewport pixels, while translation uses stage pixels.

```js
const activeMoves = new WeakMap();

function magicMove(fromSlide, toSlide, stageScale) {
  const targets = toSlide.querySelectorAll('[data-magic]');
  const sources = fromSlide.querySelectorAll('[data-magic]');
  for (const target of targets) activeMoves.get(target)?.cancel();
  if (!Number.isFinite(stageScale) || stageScale <= 0 ||
      matchMedia('(prefers-reduced-motion: reduce)').matches) {
    for (const source of sources) activeMoves.get(source)?.cancel();
    return;
  }
  const byId = new Map(Array.from(sources, source => [source.dataset.magic, source]));
  for (const element of targets) {
    const source = byId.get(element.dataset.magic);
    if (!source) continue;
    const first = source.getBoundingClientRect();
    const last = element.getBoundingClientRect();
    if (!first.width || !last.width || !first.height || !last.height) continue;
    const dx = (first.left - last.left) / stageScale;
    const dy = (first.top - last.top) / stageScale;
    const start = `translate(${dx}px, ${dy}px) scale(${first.width / last.width}, ${first.height / last.height})`;
    const move = element.animate([
      { transformOrigin: 'top left', transform: start },
      { transformOrigin: 'top left', transform: 'none' }
    ], { duration: 650, easing: 'cubic-bezier(0.22, 1, 0.36, 1)' });
    activeMoves.set(element, move);
  }
}
```

Space or Right reveals the next `.build` before advancing a slide. Backspace or Left reverses builds before going back. Preserve F for fullscreen, Home and End for the first and last slides, and a slide number followed by Enter to jump. Keep E for inline editing. Store notes in an `<aside class="notes">` per slide. N opens a plain notes window that follows the active slide. Put a small secondary-color counter outside the stage. Hide it in fullscreen unless the URL includes `?counter=1`.

## Check the deck before delivery

1. Render every slide with Playwright and Chromium at 1920 × 1080. Inspect every screenshot for overlap, overflow, the focal point, CJK line breaks and required source lines. Check navigation, reduced motion and presenter controls in the browser.
2. Review CSS and JavaScript for unintended motion. Inspect each match for `glow|particle|shimmer|tilt|bounce|blur\(`. Review the slides for emoji and decorative effects.
3. Block Google Fonts stylesheet and font requests in Playwright and render again. Check text fit and glyph coverage. Use a compatible local browser or pass its path to Playwright as `executablePath`.
4. Use the installed plugin's export script to produce the PDF. Present at least two rendered PNG previews inline when the host supports it, then provide the HTML and PDF. Use plain language in the deck and leave out flattery.
