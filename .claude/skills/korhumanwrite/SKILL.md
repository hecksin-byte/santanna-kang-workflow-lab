---
name: korhumanwrite
description: "완성된 한국어 글(보고서, 논문, 기말 보고서, 이메일)에서 AI 문체 흔적을 찾아 항목마다 수정안과 함께 보여 주고, 사용자가 승인한 뒤에만 파일을 고칩니다. 규칙은 이 스킬의 references 폴더에 있는 한국어 글쓰기 문서 2개에서 가져옵니다. 사용자가 /korhumanwrite를 입력할 때만 씁니다."
when_to_use: Check a finished Korean text (report, paper, term paper, email) for AI-style tells, show each hit with a proposed fix, and edit the file only after the user approves. Rules come from the two Korean writing documents in this skill's references folder. Only when the user types /korhumanwrite.
disable-model-invocation: true
argument-hint: <file (.md/.txt/.tex/.hwp/.hwpx/.docx) or pasted text> [genre: 논문|보고서|기말|이메일|대화|에세이] [notes]
---

# Korean human writing

Korean sibling of `/termhumanwrite` and `/paperhumanwrite` (both are for English text). Built on 2026-12-06 from two rule documents that were checked against their sources. The user talks with you in Korean. Report in Korean.

## Rule sources (read before every run)

Both documents are in `references/` next to this file. Each lists its sources at the end.

- `references/한국어-AI티-안-나는-글쓰기.md`: sections 4 (patterns and fixes), 6 (genre table), 7 (do-not list), 8 (evidence strength). Read the whole of these sections; do not work from memory of them.
- `references/글쓰기-지침-AI-문체-10가지.md`: the ten rhetorical tells, each with "써도 되는 경우".
- If either file is missing, stop and tell the user. Do not rebuild the rules from memory.

User decisions that override any pattern list:
- Technical and academic terms (교재나 분야 사전에 정의가 있는 말) are never tells. Do not replace them.
- Everyday intensifiers ("놀라운", "압도적으로", "매우") are expressions, not item 10 "거창한 단어".

## Steps

1. **Scope.** Identify the file and genre. If the genre is not given and not obvious, ask one decision card. "보고서" uses the section-6 row "정책·용역 보고서". If the user names a section, work on that section only.
2. **Text.** Get plain UTF-8 text with line numbers:
   - `.md`, `.txt`: read directly (skip code, equations, tables, quotations, references). For `.md`, `scan_ko.py` skips sections headed 참고문헌/References or an AI-use disclosure (in testing, a disclosure sentence was the only frame hit).
   - `.tex`: pass the file itself to `scan_ko.py`. It blanks the preamble, display math, tables, figures, bibliography and comments and keeps line numbers. Do not scan the raw LaTeX another way: in testing (2026-12-06, consumer-economics term paper), counting the bibliography and table text lowered the comma rate from 69 to 58 per 10k.
   - `.hwp`: the sibling `termhumanwrite` skill's `tools/dump_text.py`, then `iconv -f UTF-16 -t UTF-8`. Pass Windows paths, run Python with `PYTHONUTF8=1 python -I`. The dump writes table cells in reading order with no table marker, one line per paragraph in a cell (a merged cell appears once), and leaves equations out (checked 2026-12-15): read a hit on a short cell line as table text.
   - `.hwpx`, `.docx`: read `.hwpx` by the same route as `.hwp` (Hangul opens both; checked 2026-12-14), and `.docx` with `pandoc -t plain --wrap=none`. By default pandoc breaks paragraphs at 72 columns, which can spread a paragraph's connectives over several lines so that the connective-cluster check (`C4`) misses them (it did in testing, 2026-12-15). A simple table comes out ruled with `-`; a table with a merged cell, or with a cell that holds two paragraphs, comes out as a grid of `+`, `|` and `=` (each case checked on its own). Cell text is indented or follows `|`, so in all three tested tables a sentence-initial connective inside a cell was not flagged: read table cells yourself. Equations come out as plain text. If the tool for the format is not installed, ask the user for a `.txt` or `.md` export. These two formats are report-only (see step 6).
3. **Scan.** Run `python -I tools/scan_ko.py <text.txt or file.tex>` (next to this file). Its hits are candidates, not findings.
4. **Judge every candidate in context**, in this order: content → rhetorical frames → structure and formatting → sentence texture. Drop a hit when the documents' "써도 되는 경우", the genre table (section 6) or a user decision covers it. Single legitimate uses stay; fix clusters. Also read the text for content-level tells the scanner cannot see (general statements that fit any paper, unsourced judgments, unchecked citations or numbers, both-sides conclusions, empty "과제" slots). Comma (`P`), translationese (`T`), sentence-initial connectives (`C`) and vague modifiers (`F`) also appear in human writing. Treat them as density signals: compare the per-10k rates on the scanner's last line with the human rates in section 8 (KatFish measurements) before calling them a problem. KatFish has no baseline for paper bodies: methods and procedure sections join steps with "-고," in long sentences, so their comma rate runs high (a research-design term paper scored 69 per 10k); there, judge each comma by whether it marks a split in meaning or a breath, not by the rate alone. A connective cluster (`C4`) counts only the `C` list: sentence-initial "또", "그런데", "그리고" were far more common in KatFish human essays than in LLM essays, so do not call them a cluster. Note the evidence strength (section 8) of the item behind each finding.
5. **Show, then ask.** Present a table in Korean: 위치(줄), 원문, 문제(문서의 항목), 고칠 문장, 근거 강도, 메모. Proposed fixes must keep every fact, number, proper noun, quotation and the original degree of certainty; never add facts, and do not spell out what the text only implies (for example, what a "메시지" says). Where a fix needs content the text does not have, mark it `[확인 필요]` instead of inventing it. An unsourced "견해", "평가" or "지적" is a question for the author, not a word to swap: mark it `[확인 필요]` and ask whose view it is (in testing, rewording "견해" as "해석" erased a possible outside source). Before showing the table, check every fix (tested 2026-12-15: 5 of 17 proposed fixes broke one of these):
   - A fix is a complete sentence that keeps the original claim. Put `[확인 필요: 무엇]` in a separate 메모 column, never inside the fix, and never end a sentence where content is missing. Do not write that the text gives, shows or suggests something it does not list.
   - Do not swap one word for a near-synonym (section 7, "금지어 목록으로 낱말만 바꾸지 않는다"); restructure the sentence, or keep the word and mark it.
   - Keep certainty: do not delete an adverb that carries it ("명확하게", "분명히") unless the fix puts the text's own evidence in its place, and keep "것으로 보인다" on a projection that is really uncertain.
   - Write each fix sentence to a scratch file and rerun `scan_ko.py` on it; also recheck it against the item you cited, including items the scanner cannot see (for example, reader-response endings such as "~해 보세요"). If the same hit or item remains, restructure or delete the sentence; changing only the verb of certainty ("확신한다" → "생각한다") leaves the frame in place.
   - In the row, name every change the fix makes, including a dropped connective. Give the grade as the section-8 row or scanner category it rests on; if section 8 does not list the item, write "등급 없음".
   Then ask with one decision card: apply all / apply selected (user lists numbers) / do not apply.
6. **Apply only what was approved.**
   - Back up the original first: `<file folder>/backup/<name>_before_korhumanwrite_<YYYYMMDD>.<ext>`.
   - `.md`, `.txt`, `.tex`: Edit tool, one edit per approved row.
   - `.hwp`: work on a scratchpad copy with `termhumanwrite/tools/check_edits.py` then `apply_edits.py`; check the page count on the copy; make sure the user has no `Hwp.exe` window open; then copy over the original. Follow the full order in `termhumanwrite/SKILL.md` section 5.
   - `.hwpx`, `.docx`: do not edit. Give the approved rows as a find/replace list for the user to apply.
7. **Verify after editing.** Read the changed lines back. Compare the counts of digits, years and quoted strings before and after; they must match, except for text inside rows the user approved for deletion. For each rewritten sentence, check that every item the original listed is still there (in testing, a merged ending once dropped one of three listed measures). Where a fix joins two predicates or moves a hedge, check each predicate's degree of certainty against the original; digit counts do not catch this (in testing, "근거가 되고, ~ 도움이 될 수 있다" was rewritten so that "수 있다" also covered the first, asserted clause). Rerun `scan_ko.py`; if a new hit sits inside a sentence you rewrote, your fix brought in a sibling pattern (in testing, "단순한 A가 아니라 B" became "A를 넘어 B"), so rewrite it again. Report the before/after summary line.
8. **Report in Korean under `## 결과`:** what changed (count by item), what was left on purpose and why, `[확인 필요]` items, the backup path, and what was not checked (parts skipped, formats not edited).

## Do not

- Do not make the text worse to look human (typos, broken sentences, padding).
- Do not change hedges into assertions or passives into actives wholesale.
- Do not remove every comma, connective or "것이다"; fix clusters only.
- Do not add opinions, first person or exclamations to papers and reports.
- Do not use the result to judge whether someone else's text was written by AI.
- Do not call external models; this skill is Claude-only unless the user asks.
