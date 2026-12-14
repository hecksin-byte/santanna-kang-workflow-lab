---
paths:
  - "paper/**"
  - "quality_reports/papers/**"
  - "quality_reports/response-to-referees*"
---

# econ-write and econ-review on a lab paper

Owner decision 2026-12-14, from a three-model review (CCCX run `ddeca010c69044f19d613015b4859dd9`;
every item below was scored at least 8 out of 10 by all three reviewers).

`econ-write` and `econ-review` are third-party skills that each member installs (README, "Third-party
skills to install yourself"). The lab does not edit or ship them. This rule sets how the workflow
uses them. The parts of the two skills it names were checked on 2026-12-14 against
`econ-writing-skill` commit `f2bf7a2` (2026-07-20) and `econ-paper-review-skill` v0.3.3, commit
`f606772` (2026-11-07). A locally edited copy may hold more; the rule names only parts found in
those commits. If the installed skill is a newer revision, recheck the parts named here before
relying on them; if one is missing, say so and ask the owner; do not substitute a similar one.
On a new paper it adds to [`staged-analysis.md`](staged-analysis.md), which wins where the
two differ. On a paper in progress, section 2 of [`writing-with-ai.md`](writing-with-ai.md) already
asks the same of external-facing prose.

## 1. The author writes first, at every stage

Applies whenever either skill runs on a lab paper's material: the Stage 0 memo, Stage 5, Stage 6
and the R&R.

- **Author-owned parts:** the introduction, the abstract, the contribution paragraph, the
  interpretation of results, and claim sentences in the title and the conclusion.
- Before and after the author's text exists, `econ-write` gives structure, questions and critique
  for these parts, and line-level suggestions on the author's own sentences, marked as
  suggestions. It never produces a replacement draft of an author-owned part. Where an outline
  needs a claim, it writes `[AUTHOR]`, with no placeholder magnitude or contribution wording.
- `econ-review`'s "fairest concrete reframing", and any fix-plan edit to an author-owned part,
  goes back to the author as a question.
- A method-specific check that either skill lists (for example the per-design sections of
  `econ-write`'s `identification-strategies.md`) is shown as that skill's suggestion, with its
  source line. It is never a lab requirement; the lab requires none of them
  ([`meta-governance.md`](meta-governance.md)).
- An analysis change that either skill suggests runs only as a Stage 3 spec card or a Stage 2
  operation, approved by the author.
- Every AI writing assist goes into the AI-use log that `/paperhumanwrite` keeps and
  `/submission-disclosures` reads.

## 2. Name the venue

When `econ-review` runs on a draft, the request names the target journal and asks for journal fit
in words, for example: "Please assess journal fit for AJAE. Using the verified literature
comparison, identify the passage that tells AJAE readers what they learn. If a field editor has a
substantive reason to question that contribution, give the strongest supported reason and one
question for the author." A requested venue analysis loads the skill's literature protocol in quick
mode too (its workflow table, row "Claims and frontier"). Use quick mode while drafting and full
mode before submission and for each R&R.

Journal facts (limits, blinding, data and code, AI disclosure) are in
[`field-journal-requirements.md`](../references/field-journal-requirements.md). A journal enters
[`journal-profiles.md`](../references/journal-profiles.md) only after the owner approves a draft
built from official pages (CLAUDE.md); AJAE was added after the owner approved its draft on
2026-12-14, and other journals are drafted when a lab paper targets them.

## 3. Check the draft against the records

On a new paper, once the author's draft exists, give `econ-review` a digest of the approved
records: the memo's current question and claim versions (`rq-memo.md`), the Stage 2 sample
definition (`step-log.md`), the spec cards with their amendment dates, the spec-ledger rows, and the
Stage 5 answers (spec-card items 15–17). Include only what the data-use terms allow
([`confidential-data.md`](confidential-data.md)). Ask it to check that each headline claim's
population, sample, estimand and strength match those records, and that any deviation is
disclosed as one.

## 4. Closest papers, without a verdict

- **After the Stage 0 memo** (once the author has written it): offer one `econ-review` quick run
  with novelty and the closest papers explicitly in scope, which loads its literature protocol. It
  returns verified closest papers, their overlap with the memo, and questions. No verdict, no
  reframing, no contribution sentence.
- **At Stage 5**, only after the author has written the Stage 5 answers: the same run asks what
  the realised evidence adds beyond those papers. Verified papers, overlap and questions only: no
  result interpretation, no verdict, no reframing, no contribution sentence.

## 5. Parts of the skills the lab does not use

- `econ-write`'s numeric scores (REVIEW and AUDIT modes, `review-checklist.md`'s score out of 100
  and its top-5 journal-fit list) are not a lab gate. Its Field Expert questions stay useful.
- `econ-write`'s "Avoiding AI-Generated Writing Patterns" pass: `/paperhumanwrite` owns voice.
- `econ-write`'s AEA and Econometric Society disclosure text is not the target journal's rule:
  `/submission-disclosures` uses the publisher's verified rule.
- `econ-write`'s 150-word abstract ceiling: the target journal's verified limit wins (100 words at
  ERAE, JAAE and AEPP; see the requirements file).
- No lab file adopts, requires or recommends a method prescription from either skill; section 1
  sets how one is shown.

## Where the other decisions live

- R&R ledger: [`/respond-to-referees`](../skills/respond-to-referees/SKILL.md) (the author's
  position on each point first; new analyses through new spec cards; numbers checked against
  `output/`).
- Data-access record: [`sk-sample-step`](../skills/sk-sample-step/SKILL.md) step 4, checked at
  Stage 7.
- Publisher AI disclosure: [`/submission-disclosures`](../skills/submission-disclosures/SKILL.md).
