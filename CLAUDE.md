# CLAUDE.MD -- Academic Project Development with Claude Code

**Project:** Empirical research workspace (several empirical papers in agricultural and resource economics)
**Institution:** Korea University, Department of Agricultural and Resource Economics (고려대학교 농업자원경제학과)
**Branch:** main (`setup/claude-md` was merged on 2026-10-30; make settings changes on that branch, then merge)
**Work types:** LaTeX papers, R, Stata, Python. Slides (Beamer, Quarto) are not used — the template's slide folders, skills and rules are kept only so that upstream merges stay clean.

---

## Relation to the global rules (applies before everything else in this file)

- The user's global instructions (`~/.claude/CLAUDE.md`, `~/.claude/rules/`) apply to this project too.
  Where they conflict with this template's rules, skills or agent definitions, follow the global instructions.
- Only these count as an explicit request to use agents:
  1. A skill the user invoked directly as `/skill-name` → within the agents and scope that skill defines.
  2. A plan the user approved that names the agents to use (name, number, model) → within that scope.
- If a skill Claude chose on its own needs agents, propose the agent step in one line and wait.
- "Use proactively" in agent definitions does not apply in this project.
- Work records are split (user decision 2026-10-30, guide 5.1). The automatic session log (`log-reminder.py`) covers only the list of changed files. Reasons for decisions, finished work and open problems go in `.claude/WORKSTATE-<task>.md` and the relevant report; the three manual logs of [`session-logging.md`](.claude/rules/session-logging.md) are not written separately (`explorations/<name>/SESSION_LOG.md` stays, as the record of that exploration). The weekly review reads the WORKSTATE files too.
- GitHub issues start with defects found after the 2026-10-30 merge (user decision). Defects from the adoption period are in the adoption report and the LEDGER and are not moved to issues.

## Skills that overlap with global skills

| Task | Default | Other template skills |
|---|---|---|
| Pre-submission check, simulated journal review | `/review-paper --peer <journal>` | only when the user calls one as `/name` |
| Deep diagnosis (identification logic, contribution against the literature) | global `econ-review` | `/seven-pass-review` only when the user calls it |
| Writing and revising papers | global `econ-write` | — |
| Final voice and AI-style pass before submission (journal paper) | `/paperhumanwrite` — after `econ-review`, before `/proofread` and stage 7 | `/humanize` (detect-only) only when the user calls it |
| Final content and AI-style pass (course term paper) | `/termhumanwrite` — the user's request sets the scope | — |
| Language of the paper and abstract | global `econ-paper-prefs` | — |

**Journal profiles are written when needed.** If the profile for `--peer <journal>` is missing from [`journal-profiles.md`](.claude/references/journal-profiles.md), the skill stops before it starts. Then check that journal's official pages (aims & scope, submission guidelines, review process) — not memory — and draft a profile in the [`journal-profile-template.md`](templates/journal-profile-template.md) format (source URL and date checked; mark items not on the official pages as assumptions). Add it after the user approves, then rerun.
Target journals are SSCI journals in agricultural, resource and environmental economics and in general economics (Korean domestic journals excluded). Agents read the whole profiles file, so split it into one file per journal once it holds more than 20 profiles.

## Paper flow map (user decision 2026-11-25)

When writing or revising a manuscript (`paper/`), or running that paper's analysis code (`scripts/`), keep one Claude artifact page per paper (republished at the same URL) with plain notes on each chapter and section and a record of the analyses run. Follow the `paper-flow-map` skill: the owner's personal skill, of which a copy ships in `.claude/skills/paper-flow-map/` (the personal version wins where both exist, and `scripts/sync-personal-skills.py` refreshes the copy). `econ-write` and `econ-review` are third-party skills installed as personal skills, not shipped here (README, "Third-party skills to install yourself"). In this repository the source lives in `quality_reports/flow-maps/<paper folder name>/`, and the URL index is [`quality_reports/flow-maps/README.md`](quality_reports/flow-maps/README.md).

## Sant'Anna-Kang Workflow (owner decision 2026-11-27)

New papers follow a staged workflow so that the user can explain every analysis step to their advisor. On any request about a paper's analysis, check coverage first, the memo before anything else: a memo (`quality_reports/papers/<paper>/rq-memo.md`), accepted or still a draft → covered; no memo but earlier work of this paper (its scripts, its manuscript — `paper/main.tex` in the single-paper layout counts —, its flow map, or its row in Current Project State) → in progress, keep its current process and language; no memo and no earlier work → new, start with `sk-rq-memo`; unclear — e.g. a numbered script or manuscript whose paper is not stated → ask before running anything. The full test is in the rule's Scope. The template's own tooling under `scripts/` and its example scripts (`scripts/R/README.md`) are not paper analysis; having raw data does not make a paper in progress.

For a new paper, from the first request on — a plain "run a regression" included:

- **The user writes first.** Do not show an expected N, a merge's cardinality, match results, reasons for a result or an interpretation — in prose, a plan, code or a comment — before the user has written theirs. The purpose of an operation may be stated in advance.
- **Run only approved bundles.** The exceptions, only while the user is present: the read-only diagnostics listed in the rule, and work inside `explorations/`. While the user is away (a turn not started by their own message, or they said they would be away), only prepare the next single step — no execution, diagnostics, exploration, interpretation or prose.
- Resume at the next recorded gate: an unfinished memo → `sk-rq-memo`; then `sk-sample-step` → `sk-question-check` (data) → `sk-spec-card` → `sk-question-check` (each eligible table). The procedure is [`staged-analysis.md`](.claude/rules/staged-analysis.md); the code rules are [`python-code-conventions.md`](.claude/rules/python-code-conventions.md). Template skills that run an analysis end to end (`/data-analysis`) hand over to these, and the rule wins over other rules and skills on a new paper.
- The introduction, contribution and interpretation are the user's; `econ-write` gives structure and critique for them.

---

## Shared workflow maintenance

Claude and Codex read the same project policy, rules, skills, agent bodies, hook scripts and paper records. Edit shared behavior here or in the canonical `.claude/` sources, following the personal-skill precedence above. See [CODEX.md](CODEX.md) for client mappings. When changing role metadata or hook registrations, run `python scripts/sync-codex.py --apply` and include the generated registrations. Verify with `python scripts/sync-codex.py --check`. Keep client-only settings separate.

## Scope Discipline

Scope follows the global rules. Records the rules themselves require (plans, archive READMEs, ledger rows) are part of the task, not additions.

---

## Core Principles

- **Plan first** -- enter plan mode before non-trivial tasks; save plans to `quality_reports/plans/`
- **Verify after** -- when a task changes a `.tex`, `.R`, `.do`, or `.py` file, compile or run it and confirm the output before reporting done (new papers' analysis code: only after the user approves its bundle — `staged-analysis.md`)
- **Results come from code** -- tables and figures are written to `output/` by the scripts and pulled into the paper with `\input{}` / `\includegraphics{}`; numbers are not retyped by hand
- **Quality gates** -- nothing scored ships below 80/100. Only `.tex`, `.R` and `.qmd` have a rubric; `.do` and `.py` are not scored (the scorer exits 1 on them), so running them is their check (new papers' analysis: run only the approved bundle — `staged-analysis.md`)
- **[LEARN] tags** -- when corrected, note `[LEARN:category] wrong → right`; a lesson reaches [MEMORY.md](MEMORY.md) only through `/promote-memory` (see [`progress-reports.md`](.claude/rules/progress-reports.md))

**Where the discipline is written** (read on demand):

- Verify: [`verification-ladder.md`](.claude/references/verification-ladder.md) (the seven rungs) · [`external-oracle-process.md`](.claude/references/external-oracle-process.md) · [`provenance-and-ground-truth.md`](.claude/references/provenance-and-ground-truth.md) · [`review-fencing.md`](.claude/rules/review-fencing.md) · [`release-engineering.md`](.claude/references/release-engineering.md)
- Write: [`writing-with-ai.md`](.claude/rules/writing-with-ai.md) · Theory: [`theory-proving.md`](.claude/references/theory-proving.md) · Laws: [`research-agent-laws.md`](.claude/references/research-agent-laws.md) — 21 laws, each paid for by a real incident
- Remember: [`progress-reports.md`](.claude/rules/progress-reports.md) · [`issue-ledger.md`](.claude/rules/issue-ledger.md) · [`repo-hygiene.md`](.claude/rules/repo-hygiene.md) — scratch must not become main
- Nothing clears work until it has a row in [`quality_reports/qualification/LEDGER.md`](quality_reports/qualification/LEDGER.md) — run [`/vaccinate`](.claude/skills/vaccinate/SKILL.md) to add one.

---

## Folder Structure

```
SantAnna-Economic-Research/
├── CLAUDE.md  .claude/                 # this file; rules, skills, agents, hooks
├── Bibliography_base.bib               # shared bibliography (papers cite ../Bibliography_base)
├── paper/                              # manuscripts: paper/main.tex, paper/sections/ (create with the first paper)
├── data/raw/                           # raw inputs — read-only, never written by code; restricted data stays out of git
├── scripts/{R,stata,python}/           # numbered stages 01_* … plus 00_run_all.R / 99_run_all.do
├── output/                             # generated tables, figures, logs (created by the code)
├── quality_reports/  explorations/     # plans, logs, decision records; research sandbox (see rules)
├── templates/  master_supporting_docs/ # report templates; reference papers
└── Slides/ Quarto/ Preambles/ Figures/ docs/   # template's slide tooling — unused here
```

---

## Commands

Windows (Git Bash) machine: MiKTeX, R, Stata and gh are on the user PATH. Korean papers use `kotex`; math uses `unicode-math` + Latin Modern Math.

```bash
# Paper (XeLaTeX 3-pass + bibtex), run inside paper/
cd paper && xelatex -interaction=nonstopmode main.tex
bibtex main
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex

# Analysis
Rscript scripts/R/00_run_all.R
MSYS_NO_PATHCONV=1 StataMP-64 /e do scripts/stata/99_run_all.do   # batch; Git Bash would turn /e into E:/ (PowerShell: drop the prefix)
# Stata exits 0 even on error: the .log lands in the working directory, grep it for ^r([0-9]+);
PYTHONUTF8=1 python3 scripts/python/01_load.py

# Quality score (rubrics exist for .qmd, .R and Beamer .tex; a paper .tex gets the Beamer rubric,
# whose checks for a paper reduce to LaTeX syntax, undefined citations and >120-char equation lines)
python3 scripts/quality_score.py scripts/R/01_load.R

# Backtest: is the repo internally consistent and currently true?
# Run this after ANY change. Also runs in pre-commit and CI. Needs PYTHONUTF8=1 on a cp949 console.
PYTHONUTF8=1 ./scripts/backtest.sh
```

---

## Quality Thresholds (advisory)

80 to commit, 90 for a PR, 95 aspirational. The pre-commit hook (`.githooks/pre-commit`) and `/commit` run the backtest gate suite plus the ≥80 gate on staged `.tex`/`.R`/`.qmd` files; bypass sparingly with `SKIP_QUALITY_GATE=1` or `--no-verify`.

---

## Skills Quick Reference

Full index: [README.md](README.md#skills-claudeskills). Paper review follows the routing table at the top.
Most used here: `/review-paper --peer` `/audit-reproducibility` `/data-analysis` `/verify-claims` `/proofread` `/humanize` `/stata-replication` (needs the `stata-mcp` server, not installed here; the batch command above works without it) `/commit` `/issues`.

---

## Current Project State

| Paper | Folder | Target journal | Status |
| --- | --- | --- | --- |
| *(add a row when a paper starts)* | | | |
