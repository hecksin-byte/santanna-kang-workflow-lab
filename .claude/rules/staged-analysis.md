---
paths:
  - "scripts/**"
  - "quality_reports/papers/**"
  - "paper/**"
---

# Staged Analysis (Sant'Anna-Kang Workflow)

**The user must be able to explain every step of a paper's analysis to their advisor.** The AI may
produce; scripts and other models help verify; understanding is shown only by what the user
writes — predictions, sample definitions, summaries, interpretations. This rule sets the order of
that work. It decides no method: which estimator, diagnostic or tuning to use is the user's call
([`meta-governance.md`](meta-governance.md)).

## Scope

- **Covered papers:** new papers (owner decision 2026-11-27). A new paper — no memo, no earlier
  analysis scripts, manuscript or flow map — starts with `sk-rq-memo` before any analysis. Once
  `quality_reports/papers/<paper>/rq-memo.md` (`<paper>` = the paper's folder name) is accepted —
  its four fields filled and the first row of its version table dated — the records locate the
  current gate; a memo file that exists but is not yet accepted is a draft, and work resumes in
  `sk-rq-memo`. A paper already in progress keeps its current process and language. If a request
  leaves it unclear whether the paper is new or in progress, ask before running anything.
- **Coverage test** (every stage skill applies it): (1) the memo, checked first — accepted →
  covered; a draft → covered, resume in `sk-rq-memo` (a covered paper's own flow map or project
  row does not make it in progress); (2) otherwise
  look for earlier work of *this* paper: scripts or folders named after it
  (`scripts/**/<paper>*`), a manuscript (`paper/<paper>/`, or the single-paper layout
  `paper/main.tex` and `paper/sections/`), a flow map (`quality_reports/flow-maps/<paper>/`), or
  its row in `CLAUDE.md`'s Current Project State table — any of these → in progress; (3) a
  numbered script without a paper name, or a single-paper manuscript whose paper is not stated →
  ask whose it is. The template's example scripts (the files listed in `scripts/R/README.md`) are
  not earlier work unless the user says they rewrote them for this paper. Having raw data or notes
  does not make a paper in progress.
- **Covered work:** reading data, building the sample, estimation, and the tables and figures of a
  covered paper — wherever the request starts (a plain "run a regression", a spec card, a
  manuscript edit), not only when a file under `scripts/` is opened.
- **Not covered:** `explorations/` (see Exploration), the template's own tooling
  (`scripts/check-*.py`, `scripts/backtest.sh`, …) and code unrelated to a paper.
- **Intensity** is set in the memo header: `light` (term paper) or `full` (journal paper); see the
  table at the end.
- Code rules: [`python-code-conventions.md`](python-code-conventions.md). Where another rule or
  skill conflicts with this one on a covered paper, this rule wins.

## Two principles

1. **The user writes first; the AI speaks after.** Until the user has written their expectation,
   summary or interpretation, do not show your expected N, the cardinality of a merge (one-to-one,
   many-to-one), match results, your reasons for a result or your interpretation — not in prose,
   a plan, a code draft or a comment. You may state an operation's *purpose* in advance.
2. **Run only what the user approved.** Two exceptions, both only while the user is present: the
   read-only diagnostics listed below, and exploration inside `explorations/`.

- **Proxy answers pass no gate.** A field the AI writes in the user's place (marked `[대리]`)
  never counts as a gate passed. Proxy writing is allowed only in a practice run under
  `explorations/`, and that run's report says it tested the mechanics, not the user's
  understanding (practice run 2026-11-29: the AI asked and answered its own check questions).
- **Record what the AI saw.** Before the user writes an expectation (spec card item 7), record
  what the AI itself had opened of results, earlier outputs or manuscript tables: `none`,
  `structure only`, `signs`, or `values`. When the paper rebuilds an existing table, its original
  outputs and manuscript tables stay closed until the comparison step; if the table's layout is
  needed, the user gives an empty frame.

## Stages and gates

A gate is what the user does before you move on. Each stage has a skill that walks it and finds
where a paper stands from its records, so work resumes at the recorded gate.

| Stage | Skill | You prepare | Gate: the user | Stop when |
|---|---|---|---|---|
| 0 Research-question memo | [`sk-rq-memo`](../skills/sk-rq-memo/SKILL.md) | literature search; critique of the memo | writes the half-page memo (question, importance, expected contribution, core of identification) and picks the intensity; for `full`, writes the target journal, article type and word and exhibit budget | — |
| 1 Read data | [`sk-sample-step`](../skills/sk-sample-step/SKILL.md), read mode | text-typed listing of the raw file beside the user's definition; read code with explicit dtypes and missing codes; after the run, per-column count of values changed or made missing by reading | answers the data-terms questions; writes the intended sample first (unit, years, included codes, identifiers, missing keys, codebook missing codes); approves the read code; picks up to 3 identifiers to trace; writes a 2–3 sentence summary | a code or year outside the definition stays unexplained (planned exclusions are not a stop) |
| 2 Build sample, one operation at a time | [`sk-sample-step`](../skills/sk-sample-step/SKILL.md), operation mode | ① the operation in one sentence (inputs, keys, join type, rows kept, columns changed, purpose); ③ after ②, assertions transcribing the user's conditions plus the code, as one bundle; ⑤ after ④, the run, the verification table, the dropped rows (at most 5, with the total) — no explanation | ② writes cardinality and invariants; ④ approves the bundle; ⑥ writes a 2–3 sentence summary (a `routine` operation: one line at ② and at ⑥, see below) | `validate` differs from the user's cardinality (before running); an assertion fails; a difference stays unexplained |
| 3 Spec card, per main table | [`sk-spec-card`](../skills/sk-spec-card/SKILL.md), card mode | estimand, sample (a finalised stage-2 sample, named by its step id), equation (with fixed effects only if the user chose them) and standard errors and why, table columns with one `Spec ID` each, code draft | writes expected sign and magnitude and "if as expected, I will write …"; for a new estimator's first use, the original methods paper's identifying assumptions; approves the card | — |
| 4 Estimation | [`sk-spec-card`](../skills/sk-spec-card/SKILL.md), run mode | runs approved specifications only, each launch naming the `Spec ID`s it computes; prints the options actually applied and package versions | writes a 2–3 sentence summary first; for a carded table's main specification, also the interpretation paragraph | printed options differ from the approved spec; a spec change is not yet in the ledger |
| 5 Question check, per main table | [`sk-question-check`](../skills/sk-question-check/SKILL.md) | "does the question or the contribution change?"; two check questions (`light`: on the analysis data only) | answers; bumps a memo version only if something changed | a factual check item is wrong |
| 6 Writing | `econ-write` (structure and critique only for the core paragraphs); after `econ-review`, [`/paperhumanwrite`](../skills/paperhumanwrite/SKILL.md), then `/proofread` | structure and critique of the introduction, contribution and interpretation; drafts of other paragraphs; the voice and AI-style pass (supporting prose edited, claim sentences suggested only) and the AI-use log | writes the introduction on the schedule of the intensity table, the contribution and the interpretation; writes or accepts each claim-sentence suggestion | — |
| 7 Final check | [`/audit-reproducibility`](../skills/audit-reproducibility/SKILL.md) | a full rerun through the master script (see Full rerun); every computed number in the text against the output files; `full`: independent replication; the manuscript's description of each main specification against its card and the printed options (`/audit-reproducibility` Phase 4d); the journal's format limits (`scripts/check-submission-format.py`); the Stage 1 data-access record (B-1) against the target journal's data and code policy ([`field-journal-requirements.md`](../references/field-journal-requirements.md)) | fixes or explains each mismatch; revises the introduction if the memo's question or claim version is newer than the one it reflects | a computed number with no source in `output/`; an unexplained difference |

`econ-write` and `econ-review` at any stage follow [`econ-skills.md`](econ-skills.md): the author-first guard, a closest-paper check
after the Stage 0 memo and at Stage 5 (after the user's answers), the named venue, and the draft checked against these records.

## Context first, and weight by stakes

- **Show the map before the user writes.** Before the user writes the conditions of an operation
  (stage 2 ②), show on one screen: the flow from the raw data to
  the final table with the current step marked and the N of finished steps; the input's columns
  with what each means; a few real input rows (as far as the data-use terms allow); and, for the
  first operation of each kind, a filled example from an operation of a *different* kind (an
  example of the same kind gives the answer away). Ask for the change in row count first.
  (Owner test 2026-12-01: without this the owner asked three times what to write, and 2 of 7
  conditions held.)
- **One meaning per condition.** If a condition the user wrote can be read two ways, ask which
  one before transcribing it into an assertion. Never pick a reading.
- **Key and routine operations.** When the operations are listed, mark each one `key` or
  `routine`; the user confirms the marks. Always `key`: a merge; an operation that changes the
  unit of observation (aggregation, reshape); a recode or missing-value treatment of a column a
  carded table uses; any operation the user marks key. Otherwise `routine` (stacking files of one
  format, a restriction by a rule the user already wrote in the stage-1 intended sample, renaming
  or formatting). A `key` operation gets the full gate (② cardinality and invariants, ⑥ a 2–3
  sentence summary). A `routine` operation gets one line at ② (the direction of N and which rows
  drop and why) and one line at ⑥ (`nothing unexpected`, or what was unexpected). Both keep the
  code-rule assertions, the verification table, the run record and the rerun comparison. A
  `routine` operation whose verification table shows something the user's line did not cover
  stops like any other.

## Check questions and the introduction loop

- **Check questions** ([`sk-question-check`](../skills/sk-question-check/SKILL.md)) come when the
  analysis data are finalised (end of stage 2) and, in `full` mode, when each main table is
  finalised; in `light` mode there is one check per paper, on the analysis data. Two questions:
  an applied question with the explanation hidden, and a trace from the raw data to one actual
  output record or table cell. A wrong factual item (checkable against the output) blocks the
  next step until it is corrected; other answers the user corrects. The step log, spec card and
  flow map record the applied answer and only which check it was (data, or the table id) and
  pass/fail — never at which operation a traced record stayed or dropped.
- **Answer key from code, locked first.** The expected answer comes from the approved code or its
  outputs (the applied question's small case run through the approved code), never from the AI's
  own working. Store it in `output/<paper>/local/` and record its `git hash-object --no-filters`
  value in the step log or card before the user answers; recompute it before each grading. The
  user's answers are kept there too. Before each re-answer, record what the AI pointed to:
  `none`, `the deciding phrase`, or `the method`.
- **Questions that separate misreadings.** Before asking, check in code that two or three
  plausible misreadings of the step give answers different from the key, and add the user's own
  earlier wrong answers to that list; if one does not, change the case. Pick the traced record or
  cell from those where the misreadings disagree. (Owner test 2026-12-01: the AI's list missed the
  misreading the owner actually made.)
- **Short follow-through.** Ask the trace one step at a time, using only the row numbers of the
  table shown in the question; give the raw file's location only after the check. The user
  writes the formula; the code computes the number.
- **Memo versions.** The *question* version goes up when the population, treatment, outcome or
  parameter changes, when the design cannot identify the original target, or when another target
  becomes the main result; then the user rewrites the introduction from scratch, a ledger row
  records it with its `Results seen` mark, and the flow map marks "discuss with advisor" (not a
  stop). The *claim* version goes up when sign, magnitude, precision, emphasis or place in the
  literature changes. An unexpected sign alone does not change the question version.
- **Introduction.** `full`: the user starts it at the first main result and revises it at every
  main table, then checks it against the body at the end. `light`: one check at the end. Each
  time the user writes or revises it, the memo header records the question and claim versions it
  reflects (`서론이 반영한 판`). At the final check, in both modes, an introduction that reflects
  an older question or claim version than the memo's current one is revised by the user first.

## Approval

- **One operation is one bundle.** A merge is key check + merge + reconciliation. A sample
  restriction, a missing-value treatment and a file read are each one bundle. Line count is not
  the measure. Renaming variables and formatting tables are batched into one step.
- **Samples are built only in stage 2.** A specification names the finalised stage-2 sample it
  uses by the step id that produced it. A restriction first needed at estimation — a subsample
  column, a new filter — is a stage-2 operation through `sk-sample-step` (conditions, bundle,
  verification table, summary) before the specification that uses it is approved. The analysis
  data stay final; the subsample is a new file with its own step id.
- **Invariants, not guesses.** The user writes the exact N when it is knowable (a many-to-one left
  merge keeps N), otherwise the direction and which rows drop and why. Transcribe their conditions
  into assertions word for word and add nothing — except the missing-key assertions and
  `validate` that the code rules require, and the hand-off assertions of the code rules.
- **Batch approval.** A rule the user already approved (inclusion criteria, join type, missing
  treatment, standard errors), reused the same way, is approved as a batch: show the difference
  from the approved rule in one line; the user writes the batch's conditions once, and they are
  transcribed into every operation of the batch. First use or any change is approved on its own.
  Inside a batch, every operation that can change rows or values keeps its own step id, its own
  verification table and its own N before/after in the step log, so a loss can be traced to the
  operation that caused it. One user summary per batch.
- **The approved code is the code that runs.** When you show a bundle, record what is shown: the
  `git hash-object --no-filters -w` values of the script, of every project-local module it
  imports and of every configuration file it reads; the exact command line; and each input data
  file with the step and run that wrote it and its `git hash-object --no-filters` value.
  `--no-filters` hashes the bytes on disk (line-ending conversion would otherwise give two
  different files one value). `-w` also stores each code file in the repository's object store,
  so the shown version can be recovered (`git cat-file -p <value>`) before it is committed; a
  configuration file that holds restricted values is hashed without `-w` and copied to
  `output/<paper>/local/` instead. The user's approval refers to that record. Right before launch,
  recompute every value: run only if the code, the command and the inputs all equal the approved
  record; any change is a new bundle. Commit approved code at the next commit the user asks for —
  until then the stored objects are its only copy, and git prunes unreferenced objects after
  about two weeks.
- **Inputs are checked too.** When a bundle is shown, each input's value must equal the one
  recorded by the step and run that wrote it — for a raw file, the baseline recorded at its
  listing in B-1; for the trace-ID file, the value recorded in B-1 when the user chose the IDs —
  otherwise stop and ask. Every verification table records the value of each data file the run
  reads and writes.
- **Every run is on record.** Before launching, record the attempt (run number, output paths);
  right after it, the outcome — before asking the user anything. A run is `normal` only if the
  process exited with status 0 and every file it must write exists and is complete; otherwise it
  is `failed` (assertion failure, error, option mismatch, missing output). A later session
  reconciles an attempt without an outcome only from evidence: a verification table that ends in
  its `완료` line (written as the script's last statement, after every other output) and every
  other file the run must write. When any of that is missing it records "indeterminate" and asks
  the user, and it never reruns on its own. A
  failed or indeterminate run never advances to the user's summary or to finalisation; its
  correction is a new bundle with its own approval, and the earlier attempt stays in the record.
- **Inside an approved bundle**, [`orchestrator-research.md`](orchestrator-research.md)'s loop
  shrinks to: run, check it ran, print the verification table. No scoring, no comment on the
  result before the user's summary. Never run a second bundle on the first one's approval.

## Verification table

The script writes it from executed output, one file per run, never replacing an earlier one:

- a data operation: `output/<paper>/verification/<step-id>_run<k>.md` (`<step-id>` such as
  `s2-03_merge-prices`; in a batch, one file per operation);
- an estimation run: `output/<paper>/verification/<paper>_<table>_<n>_run<k>.md`, the `Spec ID`
  with `:` replaced by `_` (Windows file names cannot hold `:`); a run that computes several
  `Spec ID`s takes the file name of the first and lists all of them inside.

A rerun writes the next `<k>`, and the step log, spec card or B-3 entry lists every path. The
script writes the table as its last statement, after every other output, and ends it with the
line `완료: <timestamp>`; a table without that line is incomplete. What the session shows of a
table follows the screen permission of the data-use terms (B-1): a value allowed only in the
tracked file is not shown. Never fill it from comments or memory. The user's conditions and summary go in
the step log, not into it. Template:
[`templates/verification-table.md`](../../templates/verification-table.md).

- **Every table:** the script's and modules' `git hash-object --no-filters` values as recorded at approval, and
  the `git hash-object --no-filters` value of each data file read and written.
- **Data operation:** rows in and out; duplicate keys; rows matched on both sides and on one side
  only, each with its denominator — rows a join drops (e.g. right-only rows of a left merge) are
  counted from the input itself, not from the merged result; per-column missing counts and dtypes
  before and after; mean, min and max of the main numeric columns before and after — a minimum or
  maximum is one observation's value, so it enters the tracked table only if the stage-1
  data-terms decision (B-1) allows it, and otherwise goes to `output/<paper>/local/` with the path
  in the table; count of values changed in columns the operation did not declare it would change;
  for a merge, the missing count of each added column beside the count expected from the inputs
  (rule 2 of the code rules).
- **Sample restriction:** first the rows where a column used in the condition is missing, and
  whether they stayed or dropped; then the true and false counts among the rest. A rerun is
  compared with the previous run (next bullet), because a restriction that drops rows with missing
  values passes its own assertions however many of them appear.
- **Rerun of a data operation** (a new `_run<k>` of the same step id): before it is shown, compare
  its rows in and out and its per-column missing counts before and after (for a restriction, also
  the rows whose condition column is missing) with the step's last `normal` run. A difference the
  user did not state in advance in the new bundle's conditions stops the step for the user, as in
  a full rerun. (Practice run 2026-11-29: 100 extra missing values passed every assertion.)
- **Changed values** are counted on surviving rows matched one-to-one by a key that identifies one
  observation (e.g. farm × year), never by a non-unique merge key. Without such a key write
  `cannot count`. A cell missing both before and after is not a change.
- **Estimation:** the `Spec ID`s the run computed; per `Spec ID`, N, the estimates and their
  standard errors, and the standard-error type, small-sample correction and singleton handling as
  actually applied, each with its source: the result object, `not applicable` (the estimator has
  no such option), `fixed by <package>` with the documented behaviour and its source, or
  `not verified` (the object does not expose it through a documented method); package versions.
  On restricted data before disclosure clearance, the estimates go to
  `output/<paper>/local/<paper>_<table>_<n>_run<k>_estimates.md` and the table names that path.
  The formatted table the manuscript reads may be regenerated; each run's estimates stay in its
  own file.
- **Stage 1** adds, for a text file, the physical line count and the number of wholly empty
  records (rows that are empty when read with `skip_blank_lines=False`; a line break inside a
  quoted field is not one); per column the values changed and newly made missing by reading; and
  frequency tables of the code columns that define the sample (crop code, year, unit, …).

## Row-level content: trace rows and dropped rows

After the read code runs, the user picks up to 3 identifiers — a typical one, one they expect to
drop, one with an identifier but a missing value elsewhere — in their own editor or through a
lookup they approve. Do not suggest candidates. If the data hold no case of a kind, say so. After
every operation, show those rows before and after next to the verification table; a dropped id
shows as `excluded`.

Trace rows, dropped-row examples, the rows a check question follows and the chosen identifier
values themselves are row-level raw content. The script stores them only in
`output/<paper>/local/` (git-ignored) — the chosen identifiers of each raw file in
`trace_ids_<step-id>.txt`, named by that file's read step, whose `git hash-object --no-filters`
value B-1 records when the user chooses them. The step log refers to the traced ids
as trace 1–3, records only whether the traces were checked, and never holds an actual identifier,
a row value or which traced record stayed or dropped. Show them in the working session only if
the data-use terms allow it — check those terms before stage 1, since this session is itself
processed on external servers. Never put row-level content in a tracked file, the flow map, or a
request to another company's model.

On restricted data, counts and aggregates (N, means, minima and maxima, estimates) enter a tracked
file, the flow map or a request to another model only as far as the data-use terms allow; the
rest stays in `output/<paper>/local/` and the tracked record names the path.

## Read-only diagnostics (the complete list)

Run without approval, only while the user is present, and only these:

- a listing of the raw file read with every column as text, no missing-value conversion and no
  skipping of blank lines, with the encoding that decodes it, the physical line count and the
  number of wholly empty records (for typed formats such as `.dta` or parquet: the stored dtypes
  and value labels), and the file's `git hash-object --no-filters` value as its baseline;
- row count, column list, dtypes, duplicate-key count, identifier length distribution, per-column
  missing counts, count of values that do not convert to numbers (examples only if the stage-1
  data-terms decision allows showing values), frequency tables of the categorical columns that
  define the sample, summary statistics of numeric columns (minimum and maximum on screen only if
  that decision allows showing values).

Never: value frequency tables of identifier columns; anything that previews an operation's result
(e.g. how many keys match across two files); anything that writes a file or changes data.
Everything else needs approval.

## Spec ledger

`quality_reports/spec-ledger.md`, append-only (the repo-hygiene gate rejects edits to committed
rows). Header — the nine columns of [`/data-analysis`](../skills/data-analysis/SKILL.md) plus two:

```
| Date | Commit | Script:line | Outcome | Specification | Sample | Status | Why | Estimate | Spec ID | Results seen |
```

- `Spec ID` is `<paper>:<table>:<n>` (e.g. `my-paper:T2:3`), one per table column; `Results seen` is
  `before` or `after`.
- Before a specification runs, append its row with Status `approved` and an empty Estimate.
  `Commit` is HEAD at approval, followed by `+ blob <value>` when the approved script is not yet
  committed (the value recorded when the bundle was shown); `Script:line` is the approved code
  draft. You prepare the row, the user confirms the `Results seen` mark and approves it. A table
  without a spec card runs only from such an approved row (equation, fixed effects if chosen,
  standard errors, sample step id).
- **One launch, its listed specifications.** Each launch names the `Spec ID`s it computes (the
  script's argument or header list); every one of them needs its own `approved` row before the
  launch, and gets its own result row after it. A script that would compute a column without an
  approved row does not run.
- Right after the run, before asking the user anything, append one result row per `Spec ID`:
  Status `kept` for a normal run, `failed` for an error, a missing output or printed options that
  differ from the approved row. It records facts and needs no new approval. If the user later
  drops the specification, append a `dropped` row. Earlier results are never deleted.
- On restricted data the result row's Estimate stays empty until disclosure clearance (the
  estimate is kept in `output/<paper>/local/`). After clearance, append a row with the same
  `Spec ID`, Status `cleared`, the estimate, and in Why the run being cleared (run number and
  verification path) and the clearance record. The checker rejects a `cleared` row with no earlier
  `kept` row.
- A changed specification gets a new `Spec ID` and its own `approved` row before it runs. An
  `approved` row is never added for a `Spec ID` that already has a result row:
  `scripts/check-repo-hygiene.py` rejects it, rejects a result row (`kept`, `failed`, `dropped`,
  `cleared`) with an empty `Spec ID` or with no earlier `approved` row for its `Spec ID`, and
  rejects a `cleared` row with no earlier `kept` row.
- A question-version change of the memo also gets a row: `Outcome` `RQ memo`, Status
  `recorded`, `Spec ID` `<paper>:RQ:Q<n>` (the new question version, e.g. `my-paper:RQ:Q2`), and its
  `Results seen` mark; the memo's version table names that `Spec ID`.
- If the ledger already exists with the nine-column header, leave its rows as they are and append
  a new table section with the eleven-column header; new rows go there.

## Records

| Record | Location | Rule |
|---|---|---|
| Research-question memo | `quality_reports/papers/<paper>/rq-memo.md` | current version on top; earlier versions kept below, never deleted |
| Spec cards | `quality_reports/papers/<paper>/spec-cards/<table>.md` | items 1–10 are never overwritten after approval; a change is appended as a dated section with its new `Spec ID`, its own approval, code fingerprint, run record and post-run fields |
| Step log | `quality_reports/papers/<paper>/step-log.md` | one entry per operation, or per batch with one sub-entry per operation: the operation sentence, the user's cardinality and invariants, approval, code fingerprint, run record with N before/after, the user's summary, whether the traces were checked (format: [`templates/verification-table.md`](../../templates/verification-table.md), part B); entries are added at the end, an empty field of an open entry is filled when its gate is reached (e.g. B-1's trace line after the read), and a filled field is never changed — a correction is a new entry |
| Spec ledger | `quality_reports/spec-ledger.md` | above |
| Verification tables | `output/<paper>/verification/` | written by the scripts |
| Row-level content | `output/<paper>/local/` | git-ignored; stored on this machine only |

## Exploration

`explorations/` has no gates, but runs only while the user is present, and its outputs stay
there. The analysis pipeline never reads or copies `explorations/`. To use an exploration's
finding in the paper, redo it as new operations through stages 2–4 and mark the ledger row
`after`. An exploration on a paper's data writes row-level content (rows, identifiers, extracts of
the raw data) only to `explorations/<name>/local/`, which git ignores; the data-use terms and the
rule on another company's model apply there as everywhere.

## Full rerun

Each paper's Python pipeline has a master script, `scripts/python/<paper>/00_run_all.py`: a
straight-line list of the stage scripts in order, written and approved like any script. A full
rerun (stage 7, or after an upstream change the user asks to propagate) is one bundle approved
as a batch of unchanged code: its approval lists every script it runs with the values recorded
when they were last approved, and any script that changed since is approved on its own first.
The rerun computes only the `Spec ID`s whose latest ledger row is `kept` or `cleared` — the list
is part of the approval; a `dropped` or `failed` `Spec ID` is not rerun, and bringing one back is
a new specification with a new `Spec ID` and its own approval. Every stage writes a new `_run<k>`
verification table, each specification gets its result row as in run mode, and the step log gets
one entry listing the paths. A difference from the last kept
run in rows, N or estimates that the user did not state in advance stops the rerun for the user.
Every script stops under `-O` (§2 of the code rules), so the master script runs each stage with
the same interpreter and environment as a single run (`PYTHONUTF8=1`, no `-O`).

## While the user is away

The user is away when the turn was not started by their own message (a scheduled task, another
session, an automated event) or when they said they would be away. Then only prepare: literature
search, data download, and the spec card or code draft of the **next single step**. No execution
(diagnostics included), exploration, interpretation or prose. A stage-2 code draft made while away
leaves `validate=` and the condition assertions blank; it is shown only after the user has written
the cardinality and invariants, which then fill them.

## Independent replication (`full` only)

Another model rebuilds 2–3 main tables with the same estimand, sample and standard errors (options
stated); its language follows the estimator. Build its request fresh rather than sending the card:
items 1–5 of the spec card (the last approved specification), item 9 if filled, the sample
definition, variable descriptions, per-step N and aggregates — each only as far as the data terms
allow. Never send the code draft or any original code or path, the user's expectations, anything
written after the run, or the change history. Run its code on this machine on the real data; record
its first result before comparing with the original code. Results from other estimators are
reported separately as sensitivity analysis.

## Intensity

Both modes use user summaries, invariants, verification tables, trace rows, the memo, the spec
ledger, core paragraphs written by the user and the final number check. They differ here:

| Element | `light` (term paper) | `full` (journal paper) |
|---|---|---|
| Spec card and expected sentence | 1–2 key tables | every main table |
| Tables without a card (step-log B-3 entry) | every other table | tables that are not main tables (descriptive statistics, appendix) |
| Check questions | analysis data only (one check per paper); key tables get the question-and-claim step without check questions | analysis data + every main table |
| Introduction | one check at the end, against the memo's current question and claim versions | from the first main result, revised per main table; at the end, checked against the body and the memo's current versions |
| Independent replication | no | 2–3 main tables |

## Progress record

The paper's flow map (the user's `paper-flow-map` skill) shows per stage: the user's summary,
invariants and N before/after, ledger rows, the memo's question and claim versions, and
check-question results. No raw rows. Update it when a stage closes.
