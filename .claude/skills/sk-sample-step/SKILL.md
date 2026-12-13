---
name: sk-sample-step
description: Stages 1-2 of the Sant'Anna-Kang Workflow. Reads raw data and builds the analysis sample one operation at a time (file read, merge, sample restriction, missing-value treatment, a subsample a specification needs). The user writes the intended sample, then the conditions each operation must meet, before any code is shown; approves each operation bundle; and summarises its verification table before the AI comments. Use for a new paper under the workflow whenever data are read, merged, filtered, recoded or cleaned ("자료 읽어줘", "병합해줘", "표본 만들어줘", "하위 표본 만들어줘", "clean this data", "merge X and Y"), including requests that start as "analyze this dataset". Writes the stage script, step-log entries and verification tables.
argument-hint: "[paper] [read <file> | operation in plain words]"
allowed-tools: ["Read", "Write", "Edit", "Glob", "Grep", "Bash"]
---

# Sample Step (stages 1-2)

One call handles **one** operation bundle, or one batch of an already approved rule — never more.
The order of who writes what is the point of this skill; do not reorder it to save time.
Procedure and principles: [`staged-analysis.md`](../../rules/staged-analysis.md); code rules:
[`python-code-conventions.md`](../../rules/python-code-conventions.md). Records:
`quality_reports/papers/<paper>/step-log.md`, format in
[`templates/verification-table.md`](../../../templates/verification-table.md) part B.

## Before anything

1. **Coverage** — the coverage test in [`staged-analysis.md`](../../rules/staged-analysis.md)
   (Scope), memo first. An accepted memo (`quality_reports/papers/<paper>/rq-memo.md` with its
   four fields filled and a dated first version row) → covered, continue. A draft memo → hand over
   to [`sk-rq-memo`](../sk-rq-memo/SKILL.md). Earlier work of this paper → in progress: say so and
   leave this skill. Neither → hand over to [`sk-rq-memo`](../sk-rq-memo/SKILL.md). Unclear → ask before
   running anything.
2. **Resume at the first missing or unresolved gate**, checking the actual fields of
   `step-log.md`:
   - read mode, in order (B-1 unless marked B-2): data-terms decision; the user's intended sample;
     listing shown, with the values outside the definition; the blank-line decision if the
     listing found blank lines; read bundle shown with its
     fingerprint (B-2); approval (B-2); run attempt and its outcome (B-2); disposition of every
     value outside the definition; trace choice; the user's summary (B-2);
   - operation mode, in order: operation sentence; the user's conditions; code bundle shown with
     its fingerprint; approval; run attempt and its outcome (in a batch, one per operation); the
     user's summary;
   - a run attempt without an outcome: check its exit evidence and its verification file (a file
     without the closing `완료` line is incomplete) and complete the record from that evidence; if
     that cannot settle it, record "indeterminate" and ask the user — never rerun on your own;
   - a failed or indeterminate run never moves on to the summary: resume at the recorded failure;
     a corrected run is a new bundle that needs approval; the earlier attempt stays.
3. **Presence.** If the user is away, only draft the next single bundle's code, leaving
   `validate=` and the condition assertions blank; do not show it until the user has written the
   conditions, and stop.
4. **Data terms.** Before the first read of a raw file, ask whether the data-use terms allow
   processing it in this session, showing rows and value examples (minimum and maximum included)
   on screen, and — for restricted data — writing counts, minima, maxima and estimates into
   tracked files. Record the answer
   in B-1. If processing is not allowed, stop. In the same entry the user also records who
   controls access to the data, what may be shared, and how an outside replicator could obtain or
   reconstruct it; Stage 7 checks this against the target journal's data and code policy.
5. Scripts go to `scripts/python/<paper>/NN_<name>.py` by default, each added to the paper's
   master script `scripts/python/<paper>/00_run_all.py` (a change to the master script is a bundle
   too); verification tables to `output/<paper>/verification/`; row-level files to
   `output/<paper>/local/` (git-ignored).

## Read mode (stage 1) — once per raw file

1. **The user writes the intended sample first:** unit of observation, years, included codes,
   identifiers, handling of rows with a missing key, the codebook's missing codes. Show nothing
   about the file's contents before this. Record it in B-1.
2. **Listing (read-only diagnostic).** Run a read-only script kept in the session scratchpad, never
   in the repository; it changes no data and writes no output file. For a text file, read every
   column as text with no type inference, no missing-value conversion and no skipping of blank
   lines; for a typed file (`.dta`, parquet), report the stored dtypes and value labels. Print:
   the file's `git hash-object --no-filters` value (its baseline); for text files the encoding
   that decodes the file without error (try UTF-8 first; if it fails, the encoding the codebook or
   the user names), the physical line count and the number of wholly empty records (rows empty
   when read with `skip_blank_lines=False`; a line break inside a quoted field is not one);
   row count, columns, dtypes,
   duplicate-key count, per-column blank or missing counts, identifier length distribution (no
   identifier values), count and — if the data terms allow — examples of values that do not
   convert to numbers, frequency tables of the categorical columns that define the sample,
   summary statistics (minimum and maximum only if the data terms allow showing values). Show it
   beside the user's definition and name every code or year outside
   the definition, without explaining it. Record in B-1 "listing shown" with the date, the
   baseline value and those codes or years — or, if they may not enter a tracked file, only how
   many there are; the read bundle then writes the values to `output/<paper>/local/`.
3. **Read bundle.** Write the read script with format-specific options — for text files
   `encoding=` (the one the listing established), `dtype`,
   `na_values` (the codebook's codes, plus `""` if blanks mean missing), `keep_default_na=False`
   and `skip_blank_lines=` (if the listing found wholly empty records, the user first says whether
   they are records; record the answer in B-1) — and the code that writes the
   stage-1 verification table (line count and empty-record count; per-column values changed and
   newly made missing by reading; frequency tables of the sample-defining code columns). In a B-2
   entry for the read (`s1-NN_<name>`), record the fingerprint of what you show — the
   `git hash-object --no-filters -w` values of the script, of every project-local module it
   imports and of every configuration file it reads (one holding restricted values: without `-w`,
   copied to `output/<paper>/local/`), the exact command, and the raw file with its baseline value
   — then show the file path and the code. The user approves that record (they may open the file
   in their own editor).
4. **Run** with Bash (`PYTHONUTF8=1 python3 scripts/python/<paper>/NN_<name>.py`, never with
   `-O`) only if the recomputed fingerprint, command and raw-file value equal the approved record.
   Record the attempt (run number, verification path) before launching and the outcome right
   after: `normal` only with exit status 0 and a verification table ending in its `완료` line. Then
   show the verification table as far as the screen permission allows. No commentary.
5. **Stop** if a code or year outside the definition stays unexplained. Planned exclusions are not
   a stop; the user either explains the value or amends the definition. Record each value's
   disposition in B-1.
6. **Trace identifiers.** The user picks up to 3 identifiers — a typical one, one they expect to
   drop, one with an identifier but a missing value in another column — in their own editor or
   through a lookup they approve. Do not suggest candidates. Their values go only to
   `output/<paper>/local/trace_ids_<read step-id>.txt`, one file per raw file; B-1 says trace 1–3,
   names that file with its `git hash-object --no-filters` value, and records kinds with no case
   in the data.
7. **Summary.** The user writes 2–3 sentences in the step log. Only then may you comment.

## Operation mode (stage 2) — one operation per call

① **State the operation in one sentence:** input data, keys, join type, rows kept, columns
   changed, purpose. Append it to the step log as a new B-2 entry with a step id (`s2-NN_<name>`),
   marked `key` or `routine` by the rule's test (the user confirms the mark). Nothing else: no
   cardinality, no expected N, no match counts, no code. Then show the context screen of the rule
   ("Show the map before the user writes"): the flow to the final table with this step marked and
   the N of finished steps, the input's columns and what they mean, a few real input rows as the
   data terms allow, and for the first operation of each kind a filled example from a different
   kind of operation.

② **The user writes the conditions**, row-count change first. For a `key` merge: the cardinality
   (one-to-one, many-to-one, one-to-many, many-to-many) and what must hold after it. For any other
   `key` operation: what must hold after it — the exact N when knowable, otherwise the direction
   and which rows drop and why. For a `routine` operation: one line, the direction of N and which
   rows drop and why. Record their words verbatim. If a condition can be read two ways, ask which
   one before transcribing it; never pick a reading.
   - Batch: if the operations reuse an approved rule (inclusion criteria, join type, missing
     treatment) the same way, write "same rule as `<step-id>`" and the one-line difference first;
     the user writes one set of conditions, transcribed into every operation, and later one
     summary for the whole batch. Each operation that can change rows or values still gets its
     own step id, its own verification table and its own run record with N before and after (a
     sub-entry of the batch entry), so a loss shows which operation caused it.
   - If the user asks what to expect, do not answer; ask prompting questions ("Is the key unique
     in each file?", "Which rows have no partner, and why?"). Read-only diagnostics on one file are
     allowed; anything that previews the result (e.g. keys matching across two files) is not.

③ **Write the bundle**, then show it: the operation sentence, the user's conditions, and the code
   (file and lines). The code contains
   - the `python -O` guard at the top (code rules §2);
   - for a merge: the missing-key assertions of rule 1 (with its approved one-sided exception),
     `validate=` set to the user's cardinality, `how=`, `indicator=` with a step-specific name that
     is dropped after counting, and the count of rows the join type drops taken from the input
     (rule 2), and the assertion of rule 2 on the missing count of every added column; search the
     code for a column taken from another data frame and rewrite any hit as a merge before showing;
     if the user gave no cardinality, go back to ② — never infer `validate`;
   - assertions that transcribe the user's conditions word for word, marked `# 사용자 조건`, and
     nothing beyond them except rules 1, 2 and 10;
   - the code that writes the verification table (`<step-id>_run<k>.md`, written last and ending in
     its `완료` line, with the code and data fingerprints), the dropped rows (at most 5) and the
     trace rows to `output/<paper>/local/`.
   Before showing it, record its fingerprint in the B-2 entry: the `git hash-object --no-filters -w`
   values of the script, of every project-local module it imports and of every configuration file
   it reads (one holding restricted values: without `-w`, copied to `output/<paper>/local/`), the
   exact command, and each input data file with the step and run that wrote it and its
   `git hash-object --no-filters` value — which must equal that run's record (a raw file: its B-1
   baseline; the trace-ID file: its B-1 value), otherwise stop and ask.

④ **The user approves the bundle** — the shown record. Record the approval next to it.

⑤ **Run** with Bash — only while the user is present, never with `-O`, and only if the
   recomputed values of the code, the command and every input equal the approved record
   (otherwise it is a new bundle: back to ③). Record the attempt (run number, verification path)
   before launching; right after the run record the outcome (normal, assertion failed, error,
   missing output — `normal` only with exit status 0 and a complete verification table) and N
   before and after — before asking anything. Then show, without explanation, only the output the
   run produced, as far as the screen permission allows: the verification table, the total of
   dropped rows and at most 5 examples, the
   trace rows before and after (a dropped trace shows as `excluded`) — rows only if the data terms
   allow, and trace outcomes only on screen, never in the step log. After an assertion failure,
   show the failure; the user decides what comes next. On a rerun of the same step, first compare
   rows in and out and per-column missing counts with the step's last `normal` run; show any
   difference the new bundle's conditions did not state as a stop, and go no further until the
   user has explained it.

⑥ **The user writes a 2–3 sentence summary** from the verification table (`routine`: one line,
   `nothing unexpected` or what was unexpected); record it verbatim, and
   record `추적 확인` as checked or not applicable. If the table shows something the user's
   conditions did not cover (e.g. values changed in a column the operation did not declare), stop
   until the user has explained it. Only after the summary may you give your own reading.

After each bundle, update the paper's flow map (`paper-flow-map`): the user's summary, the
conditions, N before and after (on restricted data only as far as the data terms allow).

## Subsamples asked for at estimation

A subsample or new filter that a specification needs is an ordinary operation here, after the
data are final: ① to ⑥ as above, writing a new file with its own step id. The analysis data stay
final; the specification names the new step id
([`sk-spec-card`](../sk-spec-card/SKILL.md)).

## Finalising the analysis data

When the user says the analysis data are final, run
[`sk-question-check`](../sk-question-check/SKILL.md) in data mode. The data are final when both
check questions are answered and every factual item is correct; the final record names the
analysis data file and its `git hash-object --no-filters` value.

## Examples

### Example 1: A merge
**User says:** "농가 자료에 가격 자료 붙여줘."
**Actions:**
1. ① "Merge the price file onto the farm file by crop code and year, left join, keeping all farm
   rows, adding the price column, to compute revenue."
2. ② The user writes the cardinality and what must hold after the merge.
3. ③ Record the fingerprint, then show the bundle with `validate` set to the user's cardinality,
   a step-specific indicator and their condition as an assertion; ④ the user approves; ⑤ check
   the fingerprint, run, record, show the table; ⑥ the user writes the summary.
**Result:** One step-log entry, one verification table, one updated flow map.

### Example 2: "Analyze this dataset" on a covered paper
**User says:** "이 자료로 분석해줘."
**Actions:** Say that the data stages come first; start read mode at step 1.
**Result:** No analysis runs before the sample is built through its gates.

## Troubleshooting

**Symptom:** An assertion fails after the run.
**Cause:** The user's condition and the data disagree.
**Solution:** The failure is already in the step log. Show the failing assertion and the output the
run produced. The user explains the difference, changes the condition (a new entry), or changes
the operation (a new bundle).

**Symptom:** The user approves several operations at once.
**Cause:** Approval is per bundle unless the same approved rule is reused.
**Solution:** Run the first bundle only; list the others as the next calls.
