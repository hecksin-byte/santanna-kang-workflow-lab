---
name: sk-question-check
description: Stage 5 of the Sant'Anna-Kang Workflow and its check questions. When the analysis data or a main results table is about to become final, asks the user two check questions (an applied question with the explanation hidden, and a trace from the raw data to one actual output record or table cell; answers graded against a key locked from the code beforehand; in light mode only on the analysis data); for a main table, also asks whether the research question or the claim changes and raises the memo's question or claim version only when it did. Also handles a memo revision the user asks for. Use when the user says the data or a table is final ("분석 자료 확정", "표 확정", "질문 점검", "이 결과로 질문이 바뀌나?", "연구질문 고칠래"), or when sk-sample-step or sk-spec-card reaches finalisation.
argument-hint: "[paper] [data | table id | memo]"
allowed-tools: ["Read", "Write", "Edit", "Glob", "Grep", "Bash"]
---

# Question Check (stage 5)

Confirm that the user can explain what was built before it counts as final, and bring the results
back to the research question. Procedure and principles:
[`staged-analysis.md`](../../rules/staged-analysis.md).

## Before anything

1. **Coverage** — the coverage test in [`staged-analysis.md`](../../rules/staged-analysis.md)
   (Scope), memo first. An accepted memo → covered, continue. A draft memo → hand over to
   [`sk-rq-memo`](../sk-rq-memo/SKILL.md). Earlier work of this paper → in progress: say so
   and leave this skill. Neither → hand over to [`sk-rq-memo`](../sk-rq-memo/SKILL.md). Unclear →
   ask.
2. **Something to finalise.** Data mode: the last operation in the step log ran successfully, has
   no unresolved stop or failure, and has the user's summary — if not, go back to
   [`sk-sample-step`](../sk-sample-step/SKILL.md). Table mode: the specification being finalised
   ran successfully (outcome normal, result row `kept`) and the user's summary is written — if not,
   go back to [`sk-spec-card`](../sk-spec-card/SKILL.md); if only the interpretation of a carded
   table's main specification (item 13) is missing, ask the user for item 13 here and continue
   once it is written — do not send the table back. On re-entry, resume at the first incomplete
   item of the record (table mode: card items 15, 16, 17 in that order). In table mode the record
   is that of the active main specification: card items 15–17, or — once a change section has
   become the main specification — that section's own finalisation fields; the earlier items stay
   as the earlier specification's record and are never reused.
3. **Which tables.** `full`: every main table gets check questions. `light`: one check per paper,
   on the analysis data; the key tables the user selected for spec cards go straight to "Question
   and claim" and record "확인 질문 대상 아님(light)" in item 15. A cardless table (its B-3 entry)
   gets "확인 질문 대상 아님" and no check.
4. Only while the user is present. Nothing here is prepared or answered while they are away.

## Check questions (data and table mode)

1. **Write two questions.** Do not show their answers or hints.
   - *Applied question*, explanation hidden: a small new case that needs the logic of the step or
     table (e.g. what the merge would do with a farm that has two records in one year; what the
     coefficient would mean for a farm one unit larger). Its factual part must be checkable against
     the actual output or code.
   - *Follow-through question:* pick one record (one of the user's traced ids, named trace 1–3) or
     one table cell, and ask the user to follow it from the raw data to the output, **one step per
     item** (rows left after each operation, then the formula of the final value). Row numbers are
     those of the table shown in the question; give the raw file's location only after the check.
     The user writes the formula; the code computes the number.
   - **Separate misreadings.** Before asking, code two or three plausible misreadings of the step
     (plus the user's own earlier wrong answers, if any) and confirm each gives an answer different
     from the key; if one does not, change the case or pick another record or cell. When the
     traced ids separate none of them, pick a cell where they disagree and say it is not a trace.
2. **Lock the answer key.** Compute the expected answers from the approved code or its outputs —
   run the applied question's small case through the approved code (that run needs the user's
   approval, like any run), read the follow-through from the step outputs — never from your own working.
   Write them to `output/<paper>/local/` and record the file's `git hash-object --no-filters`
   value in the record (step 5) before the user answers. Do not print the key values.
3. **The user answers** — in their own editor, or with lookups they approve. Keep each answer
   file in `output/<paper>/local/`.
4. **Check the factual items** against the locked key, after recomputing its value (a changed
   value stops the check). Read files; run nothing new without approval.
   - A wrong factual item blocks the next step: say which item is wrong and where the output or
     the operation sentence settles it, without giving the right answer; the user answers again
     until it is correct. Record before each re-answer what you pointed to: `none`,
     `the deciding phrase`, or `the method`.
   - Other parts of the answers the user corrects in their own words.
5. **Record.** Data mode: in the last B-2 entry of the step log. Table mode: item 15 of the spec
   card. Keep the applied answer, the key file's value, and only the
   follow-through's pass/fail, number of attempts and the hint recorded before each re-answer. Never write raw row values, real
   identifiers, or at which operation a traced record stayed or dropped there or in the flow map;
   the traced rows stay in `output/<paper>/local/`.
6. **Data mode: final.** When both questions are answered and every factual item is correct,
   record the date as final in the B-2 entry, with the analysis data file and its
   `git hash-object --no-filters` value; continue with [`sk-spec-card`](../sk-spec-card/SKILL.md). Table mode
   is not final yet: go on to "Question and claim".

## Question and claim (table mode, and memo revisions)

1. **Ask:** "Does this table change the question or the contribution?" The user answers first.
   For a memo revision the user asks for without a table, start here with their proposed change.
2. **Apply the criteria** of the memo:
   - *Question version* (Q) goes up when the population, treatment, outcome or parameter changes,
     when the design cannot identify the original target, or when another target becomes the main
     result. An unexpected sign alone does not raise it.
   - *Claim version* (C) goes up when sign, magnitude, precision, emphasis or place in the
     literature changes.
   - Otherwise record "no change" with the date (card item 16).
3. **Raising a version.** Move the memo's "현재 판" section to the top of "지난 판"; the user writes
   the new current version; add a row to the memo's version table (results seen before or after,
   as the user confirms).
   - Q changed: append a ledger row (`Outcome` `RQ memo`, Status `recorded`, `Spec ID`
     `<paper>:RQ:Q<n>` for the new version, its `Results seen` mark) and name that `Spec ID` in
     the memo's version table; mark "지도교수 상의" on the flow map — not a stop — and the user
     rewrites the introduction from scratch.
4. **Introduction schedule.** `full`: after the first main result, the user starts the
   introduction, and revises it at each later main table. `light`: one check of the introduction
   at the end. Whenever the user writes or revises it, record in the memo header the question and
   claim versions it reflects (`서론이 반영한 판`). At the end, in both modes, an introduction that
   reflects an older question or claim version than the memo's current one is revised by the user
   before the final check. The introduction, contribution and interpretation are the user's
   text; offer structure and critique (`econ-write`), not drafts.
5. **Table mode: final.** Only after the judgement (card item 16) and any version records are
   complete, write the final date (card item 17).
6. Update the flow map (`paper-flow-map`): memo versions and the check-question results.

## Examples

### Example 1: Finalising the analysis data
**User says:** "분석 자료 확정하자."
**Actions:**
1. The last operation has a run record and a summary. Applied question about one operation's
   logic; follow-through question on trace 2.
2. The user's follow-through misses what one operation did to the record; point to that
   operation's verification table and the local trace file; the user answers again correctly.
**Result:** The step log records the applied answer, "follow-through: pass at second answer", the
final date and the analysis data file's fingerprint; next is `sk-spec-card`.

### Example 2: A main table that weakens the claim
**User says:** "표 2 확정. 계수가 예상보다 훨씬 작네."
**Actions:** Check questions first; then the user judges the question unchanged and the claim
changed (magnitude); raise C1 to C2; in `full` mode the user revises the introduction.
**Result:** Memo at Q1, C2 with a version-table row; card items 15–17 filled; flow map updated.

## Troubleshooting

**Symptom:** The user asks for the right answer after a wrong factual item.
**Cause:** The check measures the user's own understanding.
**Solution:** Point to the output file and line that settles it; let the user read it and answer.

**Symptom:** "표 확정" arrives before the user has written the summary.
**Cause:** Finalising needs the user's own reading of the result first.
**Solution:** Go back to `sk-spec-card` run mode step 5.
