---
name: sk-rq-memo
description: Stage 0 of the Sant'Anna-Kang Workflow. The user writes a half-page research-question memo (question, importance, expected contribution, core of identification) before any analysis of a new paper; the AI critiques the memo only after the user has written it, and on request searches the literature at any point, reporting facts about it rather than framing the user's question. Use when the user starts a new paper ("새 논문 시작", "연구질문 메모 쓰자", "research question memo"), when an analysis request names a new paper that has no memo yet, or to report where a paper stands. Creates quality_reports/papers/<paper>/rq-memo.md from templates/research-question-memo.md. Version changes go through sk-question-check.
argument-hint: "[paper folder name]"
allowed-tools: ["Read", "Write", "Edit", "Glob", "Grep", "WebSearch"]
---

# Research-Question Memo (stage 0)

Start a new paper from the user's own half-page statement of the question, so that every later
stage can be checked against something the user wrote. Procedure and principles:
[`staged-analysis.md`](../../rules/staged-analysis.md).

## Instructions

Step 1: **Coverage and state.** `<paper>` is the paper's folder name; ask for it if the request
does not give it.
   - **Memo exists and is accepted** (the four fields are filled and the first row of its version
     table carries a date): report its intensity and question and claim versions, then hand over
     by record state — no `step-log.md` → [`sk-sample-step`](../sk-sample-step/SKILL.md) read
     mode; data not yet final → `sk-sample-step`, or
     [`sk-question-check`](../sk-question-check/SKILL.md) data mode if building is done; data
     final → [`sk-spec-card`](../sk-spec-card/SKILL.md), or `sk-question-check` table mode for a
     table about to be final. Stop here.
   - **Memo exists but is not accepted:** resume at its first unfinished step below (intensity,
     the four fields, critique, acceptance).
   - **No memo:** apply the coverage test of [`staged-analysis.md`](../../rules/staged-analysis.md)
     (Scope) — scripts or folders named after the paper (`scripts/**/<paper>*`), a manuscript
     (`paper/<paper>/`, or the single-paper layout `paper/main.tex` and `paper/sections/`), a flow
     map (`quality_reports/flow-maps/<paper>/`), its row in `CLAUDE.md`'s Current Project State.
     Earlier work means the paper is in progress: tell the user the workflow covers new papers
     only and create a memo only if they ask for it. A numbered script without a paper name, or a
     single-paper manuscript whose paper is not stated, means asking whose it is; the template's
     example scripts (listed in `scripts/R/README.md`) are not earlier work unless the user says
     they rewrote them. Only a clearly new paper continues to step 2.

Step 2: **Create the memo file.**
   - Copy [`templates/research-question-memo.md`](../../../templates/research-question-memo.md)
     to `quality_reports/papers/<paper>/rq-memo.md`. Fill in only the paper name.
   - Ask the user for the intensity: `light` (term paper) or `full` (journal paper). Write their
     choice in the header.
   - For `full`, the user also writes the header's target-journal line: the journal, the article
     type and a word and exhibit budget from the journal's limits
     ([`field-journal-requirements.md`](../../references/field-journal-requirements.md)). Do not
     suggest a journal or judge the fit; the user may revise the line at Stage 5.

Step 3: **The user writes the four fields.**
   - Question, importance, expected contribution, core of identification — in the user's own
     words, about half a page.
   - Do not draft, complete or reword these fields, and do not offer candidate questions or
     contributions before the user has written them.
   - If the user is stuck, ask prompting questions instead of giving answers: "Which population,
     and what do you want to know about it?", "What would you compare with what?", "Which paper is
     closest, and what does it not answer?"
   - On request, search the literature (WebSearch, `/lit-review`) and report who studied what,
     with sources — facts about the literature, not a framing of the user's question.

Step 4: **Critique after the user has written.**
   - Check each field against the question the user posed: are the population, the quantity of
     interest and the comparison or design named? Ask about a treatment only where the question
     has one. Is the contribution stated against named prior work?
   - Give the critique as questions and comments. The user revises the text; you do not rewrite
     it ([`writing-with-ai.md`](../../rules/writing-with-ai.md)).

Step 5: **Acceptance.**
   - When the user accepts the memo, ask whether they had already seen relevant results, and fill
     the first row of the version table: date, Q1 and C1, "처음 작성", their answer (before or
     after). Fill "마지막 수정" in the header, and "서론이 반영한 판" with `없음`. This dated row
     is what marks the memo accepted.
   - Update the paper's flow map (`paper-flow-map`): intensity and memo versions.
   - The next stage is reading the data: [`sk-sample-step`](../sk-sample-step/SKILL.md).

While the user is away, only the literature search of step 3 may run; the memo waits for them.

## Examples

### Example 1: A new term paper
**User says:** "새 텀페이퍼 시작할게. 폴더 이름은 my-paper."
**Actions:**
1. No memo, no scripts, manuscript or flow map under that name: a new paper.
2. Copy the template, ask for the intensity; the user picks `light`.
3. The user writes the four fields; you then critique them as questions; the user accepts.
**Result:** `quality_reports/papers/my-paper/rq-memo.md`, version Q1, C1, with a dated first row.

### Example 2: An analysis request on a paper without a memo
**User says:** "my-paper 자료로 회귀 돌려줘."
**Actions:**
1. No memo and no earlier work: a new paper.
2. Say that the workflow starts with the memo, and run steps 2–5 before any analysis.
**Result:** No code runs until the memo is accepted and the data stages have passed their gates.

## Troubleshooting

**Symptom:** The user asks you to write the memo for them.
**Cause:** The memo is the user's own statement; later stages check understanding against it.
**Solution:** Explain this in one sentence and offer the prompting questions of step 3.

**Symptom:** The user wants to change the question in the middle of the analysis.
**Cause:** A version change has criteria and a ledger record.
**Solution:** Run [`sk-question-check`](../sk-question-check/SKILL.md) (it handles a memo revision
without a table too).
