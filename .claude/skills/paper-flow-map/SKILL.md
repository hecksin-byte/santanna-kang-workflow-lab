---
name: paper-flow-map
description: "논문의 장·절 흐름과 실제로 돌린 코드를 한 페이지 아티팩트로 정리합니다."
when_to_use: In a session that writes a paper, research plan or term paper, or runs that paper's analysis code (R, Stata, Python), build or update the "paper flow map" artifact - one page with plain-language notes on each chapter and section and a record of the code actually run. Use when the user says "흐름 지도 만들어줘", "논문 흐름 정리해줘", "어떤 분석을 했는지 아티팩트로 보여줘", "흐름 지도 갱신해줘", or calls /paper-flow-map. Not for code work unrelated to a paper or for answering a single question.
---

# Paper flow map

Purpose: the user keeps track of the paper (what each chapter and section does, which analysis was run with which code), and a referee can check the code. Created by user decision on 2026-11-25.

Project copy: this folder ships with the repository (`.claude/skills/paper-flow-map/`). The repository owner's personal skill of the same name is the source of truth, and `scripts/sync-personal-skills.py` refreshes this copy from it. Codex does not publish, so a `flow-map.html` that Codex changed is published from a Claude session.

Tool folder: the folder that holds this SKILL.md (`.claude/skills/paper-flow-map/` in this repository; `$K` below)
- `assets/template.html`: page skeleton (fonts, colours, code and manuscript toggles, copy button).
- `assets/katex/`: KaTeX 0.19.0 (MIT): `katex.min.js` for rendering, `katex.min.css` and 20 woff2 fonts for publishing.
- `tools/build_runs.py`: writes the run-log section from the actual code files, and `files_map.json`.
- `tools/embed_ms.py`: fills manuscript blocks (paste-ready section text) from their .md files.
- `tools/render_math.mjs` (Node): pre-renders every formula with KaTeX and adds the KaTeX files to `files_map.json`.
- `tools/verify_excerpts.py`: checks excerpts against the source files and finds scripts missing from the page.
- `tools/check_page.py`: checks math leftovers, broken glyphs, unrendered formulas, empty manuscript blocks and links.
- `references/stage-record.md`: how to fill the stage record (section 2-1); only for papers under the Sant'Anna-Kang Workflow.

## 1. Find the existing map first
- One artifact per paper. Do not create a new one each session.
- Look in the paper's README, WORKSTATE and project CLAUDE.md for the map URL and source folder. If one exists, read the current version with Artifact `read` and continue from it.
- Source folder: follow the project rule if there is one (SantAnna repository: `quality_reports/flow-maps/<paper folder name>/`); otherwise `<paper folder>/.claude/flow-map/`. It holds `flow-map.html`, `runs_spec.json`, `files_map.json`.
- On first creation, write the URL and source folder as one line in the README (or WORKSTATE).

## 2. Take the chapter structure from the plan or manuscript
- Use the manuscript's table of contents; if there is no manuscript, the research plan's. Do not invent a structure.
- List every chapter, section and work stage, including ones not started; mark those `미진행`. Example: while only the introduction is being written, it is `진행 중` and every other chapter is `미진행`.
- Six states: 미진행 (c-none), 진행 중 (c-doing), 초안 (c-draft), 예비 (c-prelim, non-final results), 잠정 (c-tent, definition will change), 완료 (c-done).

## 3. Write the page
Copy `$K/assets/template.html` to the source folder as `flow-map.html` and fill the `{{...}}` slots, in this order:
1. Header: title, current stage, content date, manuscript and code paths, sources of the content.
2. Status table (section 2 above).
3. Analysis flow: data → processing → model → results, and which section each feeds. Link stage numbers to the run log (`#r<id>`).
   - **Stage record (section 2-1, `#stages`)**, only for a paper under the Sant'Anna-Kang Workflow (the SantAnna repository's `quality_reports/papers/<paper>/rq-memo.md` exists); otherwise delete the section and its nav link. For such a paper, read `$K/references/stage-record.md` before filling the section: it says when the section appears, which records to fill it from, and what must never be published.
4. Chapter and section notes: for each section, "이 절이 하는 일" (2-3 plain sentences), key content and numbers, remaining work. Sections tied to analysis get `관련 코드: <a href="#code-<id>">` links, which open that excerpt.
   - If a section has paste-ready manuscript text (e.g. `원고_2.2_붙여넣기용.md`), add `<details class="ms" data-md="ABSOLUTE PATH"></details><!--/ms-->` before its 관련 코드 line. `embed_ms.py` shows the text between the file's first two `---` lines verbatim, with a copy button.
   - If a 관련 코드 link points to support code (see `kind` in section 4), append `<span class="kind-tool">작업 보조</span>` after the link.
5. Run log: never written by hand; the tools in section 4 write it.
6. Decision log: date, decision, basis, who decided (사용자 결정 / Claude 제안).
7. Not verified: what was not run, numbers not checked against the source, estimates.
- Mark items changed in this session with `갱신 YYYY-MM-DD`.

## 4. Run log and code
1. Write `runs_spec.json`; the format is in the docstring of `build_runs.py`.
   - `root`: code base folder. `scan`: globs that find the analysis scripts (e.g. `["scripts/*.py", "scripts/*.R"]`; list every R folder).
   - Per entry: `did`, `why` (one line), `io`, `run` (command, argument format read from the code), `sec`, `excerpt` (key function names or `[first, last, label]`), optional `extra` (results, formulas).
   - `kind: "tool"` marks support code that is not economic analysis: copying or syncing files, building manuscript text or hwpx/docx, formatting, page tooling. The entry gets a "작업 보조 코드 · 분석 아님" badge. Code that builds or records data the analysis uses (transcription records, sample construction) stays analysis code, without `kind`.
   - Take `why` from header comments, the plan or user decisions. A reason summarised without such a source goes under "not verified".
   - Always excerpt the core computation (estimation, tests, standard errors, simulation). Do not substitute a plotting or I/O function.
2. Run, in this order:
   ```
   python -I "$K/tools/build_runs.py" <source folder>/runs_spec.json <source folder>/flow-map.html
   python -I "$K/tools/embed_ms.py" <source folder>/flow-map.html
   node "$K/tools/render_math.mjs" <source folder>/flow-map.html <source folder>/files_map.json
   python -I "$K/tools/verify_excerpts.py" <source folder>/runs_spec.json <source folder>/flow-map.html
   python -I "$K/tools/check_page.py" <source folder>/flow-map.html
   ```
   Both checks must exit 0. Fix any mismatch, gap or leftover and run again. Every step can be rerun on a finished page.
3. Principles
   - **Leave nothing out.** Every script the scan finds needs an entry (`verify_excerpts.py` checks).
   - **Only code actually used.** The tool cuts excerpts verbatim from the files. No pseudocode, no "..." inside code.
   - Do not change code that already produced results just for the map.
   - The tools stop on non-UTF-8 files, because the full-code view would break. Tell the user and decide together.

## 5. Publish
- On first publication and whenever code changed, read every code file to be published, and every manuscript .md body embedded in the page. If code holds keys, passwords or personal data, do not publish; tell the user. Record things like absolute paths under "not verified".
- Publish sources must be under the working directory or the scratchpad. Copy `$K/assets/katex/katex.min.css` and `$K/assets/katex/fonts/*.woff2` to `<scratchpad>/pub/katex/` and publish the `katex/...` entries of `files_map.json` from there (`root` = `<scratchpad>/pub`, `from` relative). Pass `code/...` entries as `files_map.json` gives them; contentType exactly as written (`text/plain`, `text/css`, `font/woff2`).
- First publication: `icon: "map"`. After that, republish to the same URL. A republish only needs the page and the files that changed.
- Keep the artifact private. The research is unpublished; the user decides on sharing.
- After publishing, look at the page once: formulas, one opened manuscript block, at least one "전체 코드" (to the last line). If the browser cannot capture, tell the user and compare the server files and SHA-256 with Artifact `list` (scope files).

## 6. When to update
- After writing or substantially revising a section, after an analysis run produces results, and before ending the session.
- Under the Sant'Anna-Kang Workflow, also when a stage closes: an operation's summary, a specification's result row, a question check, a memo version change.
- Edit the page with Edit; if code changed, rerun from `build_runs.py`, then republish to the same URL.
- If the user says "흐름 지도 빼고", skip the map in that session.

## Page language: ASD-STE100 Korean at 80%
- Page text is Korean and follows the 12 rules in the global `decision-cards.md`: one idea per sentence, short sentences (about 20-25 eojeol or fewer), active voice, verbs over nominalisations.
- Same term for the same thing. No chains of more than three nouns. Conditions first.
- Numbers, units and dates as digits. Give the English term once for jargon. Style "~합니다".
- The map is an internal document. It does not replace manuscript text.

## Formulas
- Write every formula as TeX in a marker; `render_math.mjs` replaces the inside with KaTeX HTML on each run:
  - block: `<div class="eq" data-tex="TeX">fallback</div><!--/eq-->`
  - inline: `<span class="m" data-tex="TeX">fallback</span><!--/m-->`
  - `data-tex` is HTML-escaped (`&quot;`, `&lt;`, `&amp;`). Korean words go in `\text{...}`. Use `\textstyle\sum` for inline-size sums.
- Do not use raw `<sub>`/`<sup>` or `$` for math in prose. `check_page.py` fails on them, on unrendered markers and on LaTeX leftovers (global `math-formulas.md`).
- Write TeX with the Write or Edit tool or a .py file, never in a Bash heredoc (backslashes collapse; global `windows-shell-traps.md`).
- Look at the formulas on screen after publishing.

## New analysis code (no AI slop)
When this session writes or changes analysis code, write it like human-written R, Stata or Python: short and readable for a referee.
- Use established packages. If you must implement something yourself, add a script that compares it with a standard package.
- No unused functions, single-use abstractions or unrequested options. No handling of impossible cases.
- Comments follow the project's code rules. Without them, comments say why, not what. (SantAnna repository, new papers: a Korean comment per block saying what and why, `python-code-conventions.md`.)
- One numbered script per stage, relative paths, the random seed set once at the top, printed output limited to summaries.
- Follow the project's language-specific code rules if there are any.

## Report
- At the end, report separately what was verified (excerpt matches, 0 missing, formula and page checks, what was looked at on screen) and what was not.
