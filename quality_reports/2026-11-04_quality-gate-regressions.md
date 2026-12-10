# Quality gate regression repairs

Source revision: `51f18a9f520bf4a3cab3a9e3f626820f30d6fcfe` on `main`.
Scope: GitHub issues #1–#11. This is a proposed code repair; the issues remain open for review and merge disposition.

| Issue | Repair | Regression evidence |
|---|---|---|
| #1 | Case-insensitive scorer dispatch | `.r`, `.R`, `.tex`, `.TEX`, `.qmd`, `.QMD` dispatch; unsupported `.py` still exits 1 |
| #2 | Discover every `paper/**/main.tex`; assign sources to the nearest owning main document | Missing and stale nested PDF detected; a clean sibling/root paper is not flagged; single-paper behavior retained |
| #3 | Parse every key group of named biblatex multicites, including optional local and global notes | Nine command spellings detect both missing keys in a later group; ordinary natbib and user-macro controls retained |
| #4 | Blank standard literal regions before stripping comments for bibliography/citation lookup and main-document selection | Verbatim, Verbatim, lstlisting, minted, inline verb and starred verb ignored; real declarations/citations still checked; literal percent cannot swallow following code |
| #5 | Decode bibliography bytes using UTF-8, CP949, EUC-KR without replacement | Korean keys preserved under four encoding forms; undecodable bytes produce a clear error without a traceback |
| #6 | Accept whitespace around bibliography declarations and optional arguments | Spaced and multiline declarations resolve |
| #7 | Test the bibliography suffix without case sensitivity, preserving the supplied filename | `up.BIB` resolves without appending another extension |
| #8 | Include rename destinations in the pre-commit selection | An actual staged edited rename reaches the real scorer and blocks for two missing citations |
| #9 | Permit a drive-root path with no tail | Forward/backslash roots detected; escape, URL, time and LaTeX controls remain silent |
| #10 | Resolve a declared bare `Bibliography_base.bib` at the repository root when absent locally | Shared template bibliography resolves; unrelated ancestor `refs.bib` cannot satisfy a missing local declaration |
| #11 | Exclude a preceding percent sign from the drive-letter match | `sprintf("%s:/%s", ...)` silent; true drive paths still warn/deny as configured |

## Measurements

- The original source fails every one of the 11 issue test groups: 27 failing assertions/subtests and 2 decoding errors in the final fixture. The repaired source passes all 11 groups, including the embedded clean and failure controls.
- Existing artifacts: all 18 tracked `.tex`, `.R`, `.qmd` reports are identical between the original and repaired scorer, including their unverified-check fields. No scoring rubric or threshold changed.
- The original full backtest passes; after repair the full backtest passes with all 326 existing event assertions plus the 11 unittest groups. The unittest groups have their own count and run as a prerequisite to the hook battery's final event-assertion verdict.
- Python compile checks, shell syntax checks, and `git diff --check` pass.

Reproduce focused tests with `python3 scripts/quality-gate-regressions.py`; run all gates with `PYTHONUTF8=1 ./scripts/backtest.sh`. The fixtures write only to temporary directories. The rename fixture stubs only the independent backtest runner; it invokes the real pre-commit hook and scorer. The complete repository backtest is also run separately.

## Limits

- Validation ran on Linux/Python 3.12.14; Windows/Git Bash was not available. Drive spellings are tested as literal content and synthetic hook events, including strict mode.
- Rscript and Quarto are not installed. Their subprocess checks correctly report unverified; no R parse or Quarto render success is claimed.
- Citation handling remains a static parser: custom literal environments, macro-built filenames and brace-protected closing brackets inside optional citation notes are not expanded. The existing main-document inclusion limitations remain.
- This change does not modify research data, estimator code, manuscript results, or merge these repairs into `main`.
