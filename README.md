# Alkaid · 摇光

**English** | [简体中文](./README.zh-CN.md)

A local-first AI knowledge base for lawyers, small businesses and individuals. Drop case files, contracts, policies and meeting notes into a folder on your own computer, ask in your own words, and every answer points back to the file and the line it came from.

**Official website:** <https://fuyaoai.github.io/alkaid/> — Chinese at `/`, English at `/en/`.

![Alkaid Q&A: an answer with citations that point back to the source lines](./assets/qa.png)

## Download

| Platform | Build | Where |
|---|---|---|
| macOS (Apple Silicon: M1–M4) | v1.0.0 `.dmg` | [Releases](https://github.com/fuyaoai/alkaid/releases) |
| Windows 64-bit (Windows 10 / 11) | v0.20.31 portable `.zip` | [Releases](https://github.com/fuyaoai/alkaid/releases) |
| Linux | not available yet | — |

Free to download with a 60-day trial licence; no activation code, no account. Question answering needs an LLM — bring your own model API key (or run a local model).

## What it looks like

| Reading view: the original file, line numbers intact | Graph view: how your library connects |
|---|---|
| ![Reading view](./assets/library.png) | ![Graph view](./assets/graph.png) |

## How it works

1. **Drop files in.** PDF, Word, Excel, PowerPoint, scans and audio are converted into readable text.
2. **It structures them.** Originals, case cards, parties, timelines, topics and statute references grow out of the material, and cross-references become links.
3. **Ask anything.** Answers carry citations that jump to the source line. If the library has nothing on the topic, it says so instead of filling the gap.
4. **Correct it once.** Saying "no, that's not how we do it" writes the correction into the library, so the next answer follows it.

## Where your data goes

- Files, the search index and the knowledge library live in a plain folder on your device — Markdown plus attachments. No account, no sync, no telemetry.
- When a cloud model provider is used for a question, that question and the retrieved snippets are sent to the provider you configured. With a local model (or local AI hardware), nothing leaves the machine.
- Uninstalling the app does not delete the library folder. Obsidian can open it too.

## This repository

Source for the official website. Both pages are generated — do not edit `index.html` or `en/index.html` by hand.

| Path | Role |
|---|---|
| `src/template.html` | one shared template for both languages |
| `i18n/zh.json`, `i18n/en.json` | all copy, per language |
| `build.py` | renders template + i18n → `index.html` (zh) and `en/index.html` (en) |
| `index.html`, `en/index.html` | generated output — change the template or the JSON instead |
| `assets/` | screenshots used on the site |
| `tools/check.mjs` | browser probe for the rendered site |
| `.nojekyll` | lets GitHub Pages serve the folder as-is |

## Local preview

```bash
python3 build.py                       # render both languages
python3 -m http.server 8099            # then open http://127.0.0.1:8099/
```

## Checks

```bash
python3 build.py --check               # leftover placeholders, missing keys, wrong-language text
PLAYWRIGHT_MODULE=/path/to/playwright/index.js node tools/check.mjs
```

`tools/check.mjs` needs the preview server running. It imports Playwright from `$PLAYWRIGHT_MODULE` (or a normal `playwright` install), drives a local Chrome, and asserts zero console errors and zero 404s, the language switch, no horizontal scroll at four widths, the download dropdown, the FAQ accordion and the mobile menu.

## Status

- The app UI is Chinese-first; an English UI is in progress. The website ships in both languages.
- macOS on Apple Silicon is the primary build; the Windows 64-bit package is the portable build.

## License

No licence file yet: the site copy, template and screenshots are the author's own work. Third-party models and tools credited on the page belong to their respective owners.
