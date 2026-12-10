# Stage record (section 2-1, `#stages`)

Read this only for a paper under the Sant'Anna-Kang Workflow, that is, when the SantAnna repository's `quality_reports/papers/<paper>/rq-memo.md` exists. For any other paper, delete the section and its nav link and skip this file.

## When the section appears
- Use the memo skill's acceptance test: the memo is accepted only when its four fields are filled and the first row of its version table carries a date.
- If the memo exists but is not accepted, keep the section with the single line "연구질문 메모 작성 중" and leave out every memo field, the version table and the rest of the section.

## Sources (fill from the records, not from memory)
- The memo (`rq-memo.md`): intensity, current question and claim versions, the four fields, the version table with "지도교수 상의" marks.
- The step log (`step-log.md`): per operation the AI's sentence, the user's conditions, N before and after from the run record, the user's summary, whether the trace was checked — never which traced record stayed or dropped — and check-question results.
- The spec cards (`spec-cards/*.md`): status, the user's pre-run expectation of the active main specification (items 7–8, or the latest change section that became the main specification, with its own check questions and judgement), the user's summary, check questions, question/claim judgement.
  - A cardless estimate's summary comes from its B-3 entry in the step log.
  - Each summary is tied to its `Spec ID`.
  - A table without a card — in `light` a non-key table, in `full` a table that is not a main table — shows "확인 질문 대상 아님".
- This paper's rows of `quality_reports/spec-ledger.md` (`Spec ID` starting with `<paper>:`): sample, what changed and why, status, `Results seen`.

## Copying and disclosure
- Copy a user-written field verbatim and label it as the user's; never paraphrase it.
- Disclosure overrides verbatim copying: if a field holds a raw value or identifier, leave it out, write "원자료 값이 있어 이 페이지에서 생략함" and tell the user — use other wording only if the user supplies it.
- On restricted data, publish counts only if the data-use terms allow it.
- Check questions: show the applied answer and only the follow-through's pass/fail — never at which operation a traced record stayed or dropped.
- Never put raw rows, real identifier values, individual records' outcomes, or min/max values on the page.
