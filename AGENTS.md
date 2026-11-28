# AGENTS.md: how to change this project safely

A local learning site about backend engineering. Zero dependencies (Python stdlib + vanilla JS), no build step. **Content is data; the shell knows nothing about topics.**

## Layout

```text
serve.py                      dev server:  python serve.py   (http://127.0.0.1:8000)
site/
  index.html                  shell (don't add topic-specific code here)
  assets/app.js               routing, nav, theme, language, quiz + progress handlers
  assets/markdown.js          Markdown renderer + extensions (@include, @diagram, callouts, quiz)
  assets/highlight.js         syntax highlighter (python, csharp, json, bash)
  assets/i18n.js              UI strings per language (en, he)
  assets/style.css            all styling; theme tokens at the top (dark default, light optional)
  content/manifest.json       THE registry: sections -> topics (+ title_he / summary_he)
  content/<section>/<topic>.md        English page
  content/<section>/<topic>.he.md     Hebrew page (optional; falls back to English)
  diagrams/<name>.svg         inline SVGs themed with CSS classes (d-box, d-accent, d-text, ...)
examples/
  <topic>/main.py (+ modules) runnable code with asserts; py_* folders hold several scripts
  archcheck.py                import-rule checker used by architecture examples
  run_all.py                  runs every example; MUST pass before you finish
```

## Recipes

**Add a topic:** create `site/content/<section>/<topic>.md`, add an entry to `manifest.json` (with `title_he`/`summary_he` if you can), optionally `<topic>.he.md`. Nothing else changes.

**Add a section:** add an object to `sections` in `manifest.json`, with an `icon` (emoji) and a `color` (hex) that style its sidebar group and home cards. Put `"featured": true` on a topic to highlight it as "Read first" (use it for each section's orientation page).

**Add runnable code:** `examples/<topic>/main.py` ending in asserts and a `print("<topic> OK")`; embed with a line `@include examples/<topic>/main.py`. Run `python examples/run_all.py`.

**Add a language:** add a block in `assets/i18n.js` (set `dir`), add `title_xx` keys in the manifest, add `*.xx.md` pages. Missing pages fall back to English automatically. Use CSS logical properties (`inline-start`, `margin-inline-*`) never `left/right`; code blocks stay LTR.

**Add a diagram:** write `site/diagrams/<name>.svg` using the CSS classes from `style.css` (never hard-coded colors, so both themes work), use language-neutral labels, then `@diagram <name> | caption` in a page. Give each SVG's `<marker>` ids a unique prefix.

**Add a callout/quiz:** see the header comment in `assets/markdown.js` for the exact syntax. Quiz: `Q:` question, `-` wrong option, `+` correct option, `?` explanation, blank line between questions.

## Page style (the point is understanding, not volume)

1. Start with `> [!idea]` (one-sentence essence) and `> [!analogy]` (everyday comparison).
2. Show it: diagram and/or runnable code, with the key behavior asserted.
3. State trade-offs honestly: when to use it, when not to.
4. End with a ```quiz of 3 questions that test *understanding*, with explanations.

## Rules that keep it easy to change

- Examples are self-contained per folder; don't share code between architecture examples.
- Architecture examples must prove their dependency rule with `archcheck.assert_dependency_rule`.
- Prefer a `Protocol` seam over a concrete import wherever a thing may change (storage, payments, transport).
- Rule of three before extracting a shared abstraction.
- Don't add npm/pip dependencies or a bundler. If you need one, justify it in the README first.
- When translating, keep `@include`/`@diagram` lines, code blocks and quiz syntax exactly; translate only prose.
- Pages saved on Windows may have CRLF endings; the renderer normalizes them.
