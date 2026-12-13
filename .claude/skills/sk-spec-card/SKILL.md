---
name: sk-spec-card
description: Stages 3-4 of the Sant'Anna-Kang Workflow. Prepares a spec card for a main table (estimand, the stage-2 sample it uses, equation with fixed effects if the user chose them, standard errors, small-sample correction and singleton handling and why, columns with one Spec ID each, code draft); the user writes the expected sign and magnitude and an "if as expected, I will write..." sentence before approving; every specification gets an approved spec-ledger row before it runs; each launch names the Spec IDs it computes and runs only if all are approved; the user summarises (and for the main specification interprets) before the AI gives any view. Use for a new paper under the workflow whenever a regression, estimation, table or figure is requested ("회귀 돌려줘", "표 2 만들어줘", "강건성 열 추가", "run a regression", "estimate this").
argument-hint: "[paper] [table id or specification in plain words]"
allowed-tools: ["Read", "Write", "Edit", "Glob", "Grep", "Bash"]
---

# Spec Card and Estimation (stages 3-4)

The analysis loop for one table: the user commits to an expectation before seeing a number, and
every specification that runs is on record before it runs. Procedure and principles:
[`staged-analysis.md`](../../rules/staged-analysis.md); code rules:
[`python-code-conventions.md`](../../rules/python-code-conventions.md). This skill decides no
method: the estimator, fixed effects and standard errors are the user's choice.

## Before anything

1. **Coverage** — the coverage test in [`staged-analysis.md`](../../rules/staged-analysis.md)
   (Scope), memo first. An accepted memo → covered, continue. A draft memo → hand over to
   [`sk-rq-memo`](../sk-rq-memo/SKILL.md). Earlier work of this paper → in progress: say so
   and leave this skill. Neither → hand over to [`sk-rq-memo`](../sk-rq-memo/SKILL.md). Unclear →
   ask before running anything.
2. **Final data.** The step log shows the analysis data final (data-mode check questions passed).
   If not: when sample building is done, run [`sk-question-check`](../sk-question-check/SKILL.md)
   in data mode; otherwise finish [`sk-sample-step`](../sk-sample-step/SKILL.md).
3. **Card or no card.** `full`: every main table has a card; tables that are not main tables
   (descriptive statistics, appendix) follow "Cardless tables" below. `light`: the user picks 1–2
   key tables for cards; every other table follows "Cardless tables".
   For `full`, when the main tables are first planned, show the exhibit budget from the memo's
   target-journal line beside the planned main tables and figures; the user decides what stays in
   the main text.
4. **Resume at the first applicable missing or unresolved gate** (card, step log, ledger rows of
   these `Spec ID`s, verification files):
   - card without the user's items 7, 8 or 10, or without item 9 (its text on a new estimator's
     first use, otherwise `해당 없음`) → card mode step 2;
   - approved card or cardless entry with a `Spec ID` that has no `approved` ledger row → the
     ledger step;
   - every listed `Spec ID` approved, no recorded run attempt → run mode;
   - an attempt without an outcome or without its result rows → reconcile from the exit evidence,
     the verification file (complete only with its `완료` line) and the output, and complete the
     missing records from that evidence; if that cannot settle it, record "indeterminate" and ask
     the user — never rerun on your own;
   - outcome `failed` or indeterminate → stay at the recorded discrepancy; a corrected run is a
     new specification with its own approval, and the earlier attempt stays;
   - a normal run without the user's summary → run mode step 5;
   - the summary written but, for a carded table's main specification, no interpretation
     (item 13) → run mode step 5, asking for item 13 only;
   - carded table: summary and every applicable interpretation present, table not yet final →
     `sk-question-check` table mode (the active main specification — the original card or the
     latest change section that became the main specification — carries the check);
   - cardless table: a B-3 entry with a normal run and the user's summary is complete; nothing
     follows.
5. **Presence.** If the user is away, only draft the next single card or code draft. Run nothing.

## Card mode (stage 3)

1. Copy [`templates/spec-card.md`](../../../templates/spec-card.md) to
   `quality_reports/papers/<paper>/spec-cards/<table>.md` and fill the AI part (items 1–6) from
   the user's memo and their stated design. Anything you cannot ground in what the user decided is
   a question to the user, not a choice you make.
   - Item 2: the finalised stage-2 sample by its step id. A restriction not yet built (a
     subsample column, a new filter) is not set here: it goes through
     [`sk-sample-step`](../sk-sample-step/SKILL.md) first, and the card names the new step id.
   - Item 3: fixed effects only if the user chose them; an option of rule 4 the estimator does
     not have is `해당 없음`, one its implementation fixes is `<package>가 고정` with the source.
   - Item 4: one `Spec ID` per column.
   - Item 5, **estimator gate:** find where the original authors' implementation lives and cite
     the source. If it exists only in R or Stata, that stage runs there and the data move by
     rule 10 (one typed file plus column descriptions; the receiving script asserts row count,
     duplicate keys, missing counts and means against the last Python verification table).
   - Item 6: the code draft states every applicable option of rule 4, takes the `Spec ID`s it
     computes as its argument or lists them in its header, records its exact launch command, and
     is not run. A Python draft starts with the `python -O` guard; an R or Stata draft follows that
     language's code rules.
   - Write nothing about the expected sign, size or meaning of the result.
2. **The user writes items 7–9** — first record in item 10 what you had opened of results, earlier
   outputs or manuscript tables (`AI가 본 범위`: none / structure only / signs / values; a rebuilt
   table's original outputs stay closed until the comparison step) — expected sign and magnitude, the "if as expected" sentence,
   and the original methods paper's identifying assumptions on a new estimator's first use
   (otherwise item 9 is `해당 없음`). Record the fingerprint of what you show in item 10 — the
   `git hash-object --no-filters -w` values of the code file, of every project-local module it
   imports and of every configuration file it reads (one holding restricted values: without `-w`,
   copied to `output/<paper>/local/`), the exact command, and each input data file with the step
   and run that wrote it and its value, which must equal that run's record — then the user
   approves it (item 10).
3. **Ledger step.** Prepare one `approved` row of `quality_reports/spec-ledger.md` per `Spec ID`
   of item 4 (header in the rule): `Spec ID` `<paper>:<table>:<n>`, `Commit` as HEAD plus
   `+ blob <value>` while the approved script is uncommitted, `Script:line` of the approved code,
   outcome, specification, sample step id, empty estimate. The user confirms the `Results seen`
   mark (`before` / `after`) and approves; append them.

## Cardless tables

For a table without a card (`light`: every table but the key ones; `full`: tables that are not
main tables), add a B-3 entry to the step log
([`templates/verification-table.md`](../../../templates/verification-table.md)): per `Spec ID`,
the specification with every applicable rule-4 option, the sample step id and the code location;
for a new estimator's first use, its implementation source and the user's identifying
assumptions. Record the fingerprint of the code you show; the user confirms the `Results seen`
mark and approves; then the ledger step above. Its post-run record and the user's summary go in
the same B-3 entry.

## Run mode (stage 4)

1. **Check before running:** the user is present; the launch names the `Spec ID`s it computes
   and every one of them has an `approved` ledger row; the recomputed values of the code, the
   command and every input equal the approved record (otherwise stop and ask). A changed file is
   a new specification: new `Spec ID`, new approval.
2. **Record the attempt, then run.** Write the run number and verification path (card item 11, a
   change section, or B-3) before launching: `output/<paper>/verification/<paper>_<table>_<n>_run<k>.md`
   — the first listed `Spec ID` with `:` replaced by `_`. Run with Bash the approved command —
   for Python `PYTHONUTF8=1 python3 <script>` with the `Spec ID`s as arguments unless the script
   lists them in its header, never with `-O`; for R or Stata the approved command. The
   script writes the estimation part of the verification table last — per `Spec ID`, N, the
   estimates and standard errors (on restricted data before disclosure clearance: to
   `output/<paper>/local/`, with the path in the table), and the standard-error type,
   small-sample correction and singleton handling with their source (result object,
   `not applicable`, `fixed by <package>`, `not verified`), plus package versions — and ends with
   its `완료` line.
3. **Record at once, before asking anything:** the outcome (`normal` only with exit status 0 and a
   complete verification table) and one ledger result row per listed `Spec ID` — Status `kept`
   for a normal run, `failed` for an error, a missing output or printed options that differ from
   the approved row (Why names the difference), the estimate (on restricted data only after
   disclosure clearance).
4. **Show** only what the run produced — the table output and the verification table as far as
   the screen permission allows, or the error or option difference — with no commentary. A
   `failed` run stops here.
5. **The user writes first:** the 2–3 sentence summary (card item 12, the change section, or
   B-3), and for the main specification of a carded table, the interpretation paragraph (item 13).
   Only then give your view (item 14). On re-entry, ask only for the field still missing.
6. If the user later drops the specification, append a `dropped` row with the same `Spec ID`
   and the reason.
7. For a main table (`light`: only the selected key tables), continue with
   [`sk-question-check`](../sk-question-check/SKILL.md) in table mode. Update the flow map
   (`paper-flow-map`): ledger rows and the user's summary.

## Changes and additional columns

- Any change to equation, fixed effects, standard errors, sample or controls is a new
  specification: a new `Spec ID`, an `approved` row before it runs, and — for a carded table — a
  dated section under the card's "변경" heading with its own code location, fingerprint,
  approval, run record, failure disposition, summary and the AI's view after it; where it becomes
  the main specification or uses a new estimator, the user's expectation and "if as expected"
  sentence before approval; on a new estimator's first use, the identifying assumptions; where it
  becomes the main specification, the interpretation after the run and its own finalisation
  (check questions, question-and-claim judgement, final date) — the earlier items 15–17 stay as
  the record of the earlier main specification. Items 1–10 of the card are never rewritten.
- A changed sample is built first: a new restriction or subsample is an operation of
  [`sk-sample-step`](../sk-sample-step/SKILL.md) (conditions, bundle, verification table,
  summary); the new specification names its step id.
- Robustness or additional columns are specifications too. Reusing an approved rule the same way
  can be approved as a batch: show the one-line difference from the approved row first.
- Earlier results stay: failed and dropped runs keep their rows.

## Examples

### Example 1: The main table of a journal paper
**User says:** "표 2 주 회귀 돌려줘."
**Actions:**
1. Card mode: fill items 1–6; the user writes 7–9 and approves; append the `approved` row.
2. Run mode: check the hash, run, record the run and the result row, show the output.
3. The user writes the summary and the interpretation; then your view.
**Result:** A card, two ledger rows with one `Spec ID`, a verification table, then a question check.

### Example 2: A robustness column after seeing the main result
**User says:** "군집 단위를 바꿔서 한 열 더 추가해줘."
**Actions:** New `Spec ID`; the ledger row is marked `after` (the main result was seen); the card
gets a dated change section; the user approves; run.
**Result:** The search stays visible: both specifications are in the ledger.

## Troubleshooting

**Symptom:** The user asks "what do you expect?" before writing item 7.
**Cause:** The AI speaks after the user.
**Solution:** Ask prompting questions about mechanism and units instead; give your view only after
item 12 and, for a carded table's main specification, item 13.

**Symptom:** The result object does not expose an option (e.g. singleton handling).
**Cause:** Some packages do not report every applied option.
**Solution:** Record it as `not verified` in the verification table; do not fill it from the
call's arguments or from memory.

**Symptom:** The estimator has no such option, or does not let it be set.
**Cause:** Rule 4 asks only for options the estimator has and lets you set.
**Solution:** Record `not applicable`, or `fixed by <package>` with the documented behaviour and its
source; never pass a made-up argument.
