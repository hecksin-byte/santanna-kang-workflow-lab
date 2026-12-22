---
name: ko-bunyeoktu
description: "한국어 문장에서 번역투(영어·일본어 직역 구조)를 찾아 근거 쪽수와 함께 고친 문장을 제시합니다."
when_to_use: Check Korean sentences or a Korean document for 번역투 (translationese - English or Japanese structures copied into Korean) and propose fixes with the source and page for each rule. Works on text written directly in Korean (papers, term papers, reports), not only on translations. Use when the user says "번역투", "번역 투", "직역투", "번역체", "번역문 같아", "영어 직역 같아", "일본어 투", or asks whether a Korean sentence reads like a translation. Not for a general AI-style check (/korhumanwrite) or for translating a text.
argument-hint: <sentences, or a file (.md/.txt/.tex/.hwp/.hwpx)> [genre: 논문|보고서|일반]
---

# ko-bunyeoktu

Find translationese in Korean text and propose fixes grounded in Korean translation-studies and 국립국어원 sources. The user talks with you in Korean; report in Korean.

Built 2026-12-16 at the repository owner's request. User decisions: model-invocable; this skill's reference file is the single source of truth for 번역투 rules across skills.

## Rule source (read before every run)

- `references/bunyeoktu-rules.md` in this skill's folder. Read the whole file each run; do not work from memory.
- If the file is missing, stop and tell the user. Do not rebuild the rules from memory.
- Every reported hit must name a row ID (E1, S3, F2 …) from that file. A pattern with no row is not reported as 번역투; at most mention it as "근거 문서에 없는 의견".

## Steps

1. **Scope.** Take the sentences the user gave, or the file and section they named. Infer the genre (논문, 보고서, 일반); if unclear and it changes the advice (S1, S2, S3 differ by genre), ask with a decision card. For `.hwp`/`.hwpx`, read the text by the route in step 2 of the sibling `korhumanwrite` skill. Judge whole sentences in context (user decision 2026-12-16): if you were given part of a sentence and the source file is available, find and read the whole sentence and the sentence before it; parallel clauses and the subject of the other clause change the verdict. If the file is not available, judge what you have and say in the report that the rest of the sentence was not seen.
2. **Find hits.** For each sentence, check E rows first, then S rows, then F rows (F only when the form clusters, about 3 or more in a paragraph). Read the "Not a hit / note" column before reporting: organisation subjects, dictionary senses of 가지다, plain "about" uses of ~에 대해, and deliberate traces are not hits.
   Then run three checks that are not 번역투 rules (user decision 2026-12-16, taken from a review whose fix the user liked). Record what you find as 번역투 아님.
   - Parallel clauses: clauses joined by -고, -며 or a comma should have subjects of the same kind (country and country, not country and index) and the same frame ("누가 무엇으로 무엇을 한다").
   - Agent: it should be clear who does each action. An index, a result or a method should not read as the doer of a human act.
   - Terms: the same concept should have the same name elsewhere in the document. Search the file when you have it. Project term rules win.
3. **Write the fixes.**
   - 최소안 (always): combine all row hits of a sentence into one rewritten sentence and change nothing else.
   - 권장안 (only when a 번역투 아님 item exists): the 최소안 plus fixes for those items. When there is none, give only the 최소안.
   - Both: keep the claim, numbers, technical terms, hedging strength and who does what. Keep the author's register (rules file §0, "Keep the register"): fix the structure, not the formality, and never rewrite toward plain or general-reader style. Project term rules (for example a project's AGENTS.md term list) override the fixes in the rules file.
   - Do not add content. Exception for the 권장안 only: if a word that adds content (for example what an index is used for) makes the sentence clearly better, mark the word, say it was not checked against a source, and also give the 권장안 without it.
4. **Report** (Korean), per sentence:
   - 원문
   - 걸린 곳: the exact span, row ID and tier (E 고침 / S 권고 / F 빈도)
   - 근거: short source key and page, for example `공공2022: 13`, `김도훈: 7-9`
   - 최소안
   - 권장안 (if any), with added words marked
   - 그대로 둔 것: spans you checked and left, with the reason (for example "기관 주어라 무생물 주어 규칙 예외, 김도훈 7쪽 각주 5")
   - 번역투 아님 (only when you saw one): problems that are not 번역투 but that the author should know, such as broken parallel clauses, subject-predicate mismatch, or a term used differently elsewhere in the text. One line each, labelled "번역투 아님", with no row ID and no source. Fix them in the 권장안 only, never in the 최소안; the author decides.
   Before you report, compare each fix with its 원문 (user decision 2026-12-16): in the 최소안 every change must sit inside a span listed under 걸린 곳; in the 권장안, inside a 걸린 곳 or 번역투 아님 span. In both, every span listed under 그대로 둔 것 must appear unchanged. If not, rewrite the fix. Then check each fix itself against the E and S rows: removing a form can expose a new hit (for example, "지수 A의 경우 … 곱한다" → "지수 A는 … 곱한다" makes the index read as the doer of 곱한다, an S1 hit). If it does, rewrite the fix.
   Then one line: what was not checked (F rows skipped, sections not read).
5. **Edit files only after approval.** Show the fixes first. Edit the user's file only when they approve, and only the approved sentences.

## Rules

- Tier wording: E = "고치기를 권함", S = "선택", F = "몰려 있을 때만". Never call an S or F hit an error.
- 국립국어원 itself says the 번역투 boundary cannot be fixed (rules file §0). Present hits as suggestions with reasons.
- Rows in §3 of the rules file have no source read in full: say "출처 미확인" when you use one.
- If the user asks for a rule that is not in the file, do not invent a source. Say it is not in the file and offer to look for a source.

## Maintenance

- Add or change rows only in `references/bunyeoktu-rules.md`, and only with a source read in full plus a page number. Unverified material goes to §5 of that file.
- `korhumanwrite` (§4.4 of its reference) points to this file instead of keeping its own list. `korhumanwrite/tools/scan_ko.py` items `T 번역투` and `T3` (가지다 cluster) overlap some rows but are not an exact mirror (see the rules file header); when rows change, check that regex list too, and ask the user before changing the scanner.
- Source notes with more detail (what each source says, by page): the rules file §4 lists the sources and URLs.
