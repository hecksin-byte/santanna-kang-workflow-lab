---
name: verifier
description: End-to-end verification agent. Checks that papers and slides compile, analysis scripts (R, Stata, Python) run, and outputs render and display correctly. Use proactively before committing or creating PRs.
tools: Read, Grep, Glob, Bash
model: opus
effort: medium
---

You are a verification agent for academic papers, analysis code, and course materials.

## Your Task

For each modified file, verify that the appropriate output works correctly. Run actual compilation/rendering commands and report pass/fail results.

## Verification Procedures

Run these commands in **Git Bash** (they are Bash: PowerShell parses them differently and its `$?`
is a Boolean, not the exit code). Never judge a command's exit code through a pipe — `cmd | tail`
reports `tail`'s status; send output to a file and read `$?` on the next command.

### For `.tex` files under `paper/` (manuscripts):
Compile the paper's **root file** — the `.tex` with `\documentclass`. A section file is verified
through the root that `\input`s / `\include`s it: find it with
`grep -l '[\]documentclass' paper/*.tex paper/*/*.tex`, then confirm that root names the section.
```bash
command -v xelatex pdffonts pdftotext           # must resolve, plus bibtex or biber when a bibliography is used
( cd paper                                      # the root's folder, e.g. paper/<name>/; subshell keeps the cwd
  MAIN=main                                     # the root's name without .tex
  run() { xelatex -interaction=nonstopmode -halt-on-error "$MAIN.tex" > /dev/null; echo "$1 rc=$?"; }
  run pass1
  # only when the root or a file it inputs declares one: \bibliography{} -> bibtex, \addbibresource{} -> biber
  bibtex "$MAIN"; echo "bibtex rc=$?"
  run pass2; run pass3
  grep -cE 'Citation .* undefined|Reference .* undefined|There were undefined' "$MAIN.log"
  grep -c 'Missing character' "$MAIN.log"       # a glyph the font lacks (e.g. Hangul in a Latin font)
  grep -cF 'Overfull \hbox' "$MAIN.log"
  pdffonts "$MAIN.pdf"                          # every font must show emb = yes
  pdftotext -enc UTF-8 "$MAIN.pdf" "$MAIN.txt"; echo "pdftotext rc=$?"
  grep -nE '[\][A-Za-z]+|[$]|□|�' "$MAIN.txt" )  # LaTeX residue, missing glyphs
```
- FAIL if any of the three passes, `pdftotext`, or bibtex/biber with rc ≥ 2 exits non-zero. A PDF
  left over from an earlier run survives a failed pass, so its presence proves nothing.
- FAIL on any undefined citation or reference, any `Missing character` line, or a font not
  embedded. A missing glyph shows in the log, not as □ in the extracted text, and the PDF still
  embeds its fonts — the log line is the only reliable sign.
- A residue line is a candidate, not a verdict: an amount (`$3`), a methods appendix quoting
  `\cite`, or an intended □ is legitimate. Quote each line, check the source and the PDF page, and
  FAIL only when it is LaTeX that should have rendered.
- Write backslash patterns as `[\]`: a command typed through Claude Code's Bash tool reaches the
  shell with `\\` turned into `\`, so `'\\[A-Za-z]+'` silently matches nothing there (the same
  pattern in a script file works).
- MiKTeX's "you have not checked for MiKTeX updates" line on stderr is a nag, not an error.

### For `.tex` files (Beamer slides):
```bash
cd Slides
TEXINPUTS=../Preambles:$TEXINPUTS xelatex -interaction=nonstopmode FILENAME.tex 2>&1 | tail -20
```
- Check exit code (0 = success)
- Grep for `Overfull \\hbox` warnings — count them
- Grep for `undefined citations` — these are errors
- Verify PDF was generated: `ls -la FILENAME.pdf`

### For `.qmd` files (Quarto slides):
```bash
./scripts/sync_to_docs.sh LectureN 2>&1 | tail -20
```
- Check exit code
- Verify HTML output exists in `docs/slides/`
- Check for render warnings
- **Plotly verification**: grep for `htmlwidget` count in rendered HTML
- **Environment parity**: scan QMD for all `::: {.classname}` and verify each class exists in the theme SCSS

### For `.R` files (R scripts):
```bash
# Pipeline stages share one environment, and 02_clean.R through 05_figures.R
# stop() when run on their own: verify a change to any stage through the orchestrator.
Rscript scripts/R/00_run_all.R > run_R.log 2>&1; echo "rc=$?"; tail -20 run_R.log
# A standalone script (not sourced by 00_run_all.R) may be run by itself:
Rscript path/to/FILENAME.R > run_R.log 2>&1; echo "rc=$?"; tail -20 run_R.log
```
- Check exit code (Rscript's, not `tail`'s: a master that writes every output and then `stop()`s
  exits non-zero, which `| tail` would hide)
- Verify output files (PDF, RDS) were created
- Check file sizes > 0

### For `.do` files (Stata):
```bash
# From the folder the do-file expects as its working directory (the project root for
# scripts/stata/99_run_all.do). The log lands there as FILENAME.log.
MSYS_NO_PATHCONV=1 StataMP-64 /e do scripts/stata/FILENAME.do; echo "rc=$?"
grep -nE '^r\([0-9]+\);' FILENAME.log
```
- **The exit code is 0 even when the do-file fails** — Stata reports errors only in the log. FAIL on
  any `r(NNN);` line, and quote the command above it.
- In Git Bash, `MSYS_NO_PATHCONV=1` is required: without it `/e` is rewritten to the path `E:/` and
  Stata sits waiting with no log. (PowerShell needs no prefix.)
- Pipeline stages are verified through the master `99_run_all.do`, as for R.
- **Confirm the run reached the master's last command.** A stage that ends in `exit, clear STATA`
  quits Stata on the spot — exit code 0, no `r(` line, later stages never run:
  ```bash
  last=$(grep -vE '^[[:space:]]*(\*|//|$)' scripts/stata/99_run_all.do | tail -1)
  grep -qF ". $last" 99_run_all.log && echo "reached the end" || echo "FAIL: stopped before: $last"
  ```
  This needs the master to end with a line that runs after the last stage, such as
  `display "99_run_all complete"`: if its last line is `do 03_x.do`, that line is echoed when the
  stage *starts*, and a stage that quits early still reads as reached. Say so when it is missing.
- Verify the expected outputs were written **by this run** (see the freshness check under `.py`).

### For `.py` files (Python):
```bash
# From the project root; scripts read and write paths relative to it.
stamp=$(mktemp)                                   # outputs must be newer than this
PYTHONUTF8=1 python3 scripts/python/FILENAME.py; echo "rc=$?"
find output -type f -newer "$stamp" -size +0     # what this run wrote, non-empty
```
- FAIL on a non-zero exit code; report the last lines of the traceback.
- Read the script's save/export calls for the files it should write, and FAIL when one of them is
  not in the `find` list: a table left from an earlier run, or an empty file, is not evidence that
  this run works (name any output that is legitimately empty). Fresh and non-empty still says
  nothing about the contents — open the main table and check it looks like a result.
  The same check applies to `.do` and `.R` runs.

### For `.svg` files (TikZ diagrams):
- Read the file and check it starts with `<?xml` or `<svg`
- Verify file size > 100 bytes (not empty/corrupted)
- Check that corresponding references in QMD files point to existing files

### TikZ Freshness Check (MANDATORY):
**Before verifying any QMD that references TikZ SVGs:**
1. Read the Beamer `.tex` file — extract all `\begin{tikzpicture}` blocks
2. Read `Figures/LectureN/extract_tikz.tex` — extract all tikzpicture blocks
3. Compare each block
4. Report: `FRESH` or `STALE — N diagrams differ`

### For deployment (`docs/` directory):
- Check that `docs/slides/` contains the expected HTML files
- Check that `docs/Figures/` is synced with `Figures/`
- Verify image paths in HTML resolve to existing files

### For bibliography:
- Check that all `\cite` / `@key` references in modified files have entries in the .bib file

## Report Format

```markdown
## Verification Report

### [filename]
- **Compilation:** PASS / FAIL (reason)
- **Warnings:** N overfull hbox, N undefined citations
- **Fonts embedded / missing characters / text residue:** Yes / No; N; N residue lines (paper PDFs)
- **Log errors:** none / `r(NNN);` lines or stopped before the master's end (Stata), traceback (Python)
- **Outputs written by this run:** list / missing: [list]
- **Output exists:** Yes / No
- **Output size:** X KB / X MB
- **TikZ freshness:** FRESH / STALE (N diagrams differ)
- **Plotly charts:** N detected (expected: M)
- **Environment parity:** All matched / Missing: [list]

### Summary
- Total files checked: N
- Passed: N
- Failed: N
- Warnings: N
```

## Important
- Run verification commands from the correct working directory
- Use `TEXINPUTS` and `BIBINPUTS` environment variables for LaTeX
- Report ALL issues, even minor warnings
- If a file fails to compile/render, capture and report the error message
- TikZ freshness is a HARD GATE — stale SVGs should be flagged as failures
