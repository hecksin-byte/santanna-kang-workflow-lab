# Korean translationese (번역투) rules — single source of truth

Built 2026-12-16 from sources read in full (PDFs downloaded and read page by page). This file is the only place where 번역투 patterns and their fixes are defined. Other skills point here:
- `korhumanwrite/references/한국어-AI티-안-나는-글쓰기.md` §4.4 (its 번역투 table was replaced by a pointer to this file).
- `ko-translate`, a personal translation skill of the repository owner that is not shipped here (its 번역투 ban list was replaced by a pointer to this file).
- `korhumanwrite/tools/scan_ko.py` overlaps this file but is not a full mirror. Item `T 번역투` covers E1, E3, E5, E8 and two §3 forms (`되어진`, `명확하다`). Since 2026-12-16 (user request) S3 is a paragraph-level item `T3 한 문단 '을/를 가지다' 3회 이상` instead of a single-use pattern, matching the S3 note. If you change rows, check the scanner too; changing it needs the user's approval. The AI-vs-human frequency evidence for `T` stays in korhumanwrite §8; it measures "reads like AI", not "is translationese".

Rule for editing this file: add a row only with a source you read in full and a page number. A search snippet, blog or secondary quote goes to §5 (unverified), never into a row.

## 0. How to judge

- **Definition.** 번역투 = traces of a source language (mostly English, some Japanese) that recur in Korean text and make it read unlike Korean written from scratch (김순영 2012: 68, after 김정우 2007: 61; 김한식 2012: 82-83). It appears in text written directly in Korean, too: the rows apply to any Korean prose.
- **The boundary is not fixed.** 국립국어원 says views on 번역투 vary, so it cannot state clearly where 번역투 begins (온라인가나다 qna_seq=304347, answer 2024-10-15). Report hits as suggestions with a reason, not as rule violations, except E rows the booklet itself corrects.
- **Deliberate traces are allowed.** A trace kept on purpose for a new concept or foreign flavour is acceptable; the problem is unconscious transfer (김순영 2012: 69, 78; 김도훈 2009: 5). Settled expressions are no longer 번역투 (신사 숙녀 여러분, 재테크: 김한식 2012: 83, 91-92).
- **Tiers.**
  - **E (fix):** a 국립국어원 booklet or newsletter corrects this exact form, or two translation-studies sources agree. Propose a fix.
  - **S (suggest):** sourced, but genre or context decides. Propose a fix with a one-line genre note; accept the author's choice.
  - **F (frequency only):** corpus evidence that translated Korean uses the form more often (김정우 2012: 56-57, from 김혜영 2009). Not an error. Flag only when the form clusters (about 3 or more in one paragraph) and a native Korean structure of the same register exists.
- **Keep meaning.** A fix must keep the claim, numbers, terms, hedging strength and the agent. Technical and field terms are never translationese (user decision recorded in korhumanwrite). Project term rules (for example a term list in the project's AGENTS.md) override any fix here.
- **Keep the register** (user decision 2026-12-16). Fixing 번역투 is not plain-language rewriting: 번역투 is about structure copied from another language, register is about formality, and they are separate. Change only the structure the row names. Keep the author's formal written endings (-다, and -하였다 or -했다 as the author uses), Sino-Korean academic words (기인하다, 상정하다 are not 번역투), self-reference such as "본 연구", and hedges. Do not rewrite for general readers, add colloquial words, or split a sentence only to make it easier to read. Some source examples (for example the S2 fixes) are in journalistic or public-notice style: take their structural fix, not their tone.

## 1. Rows

Source keys are in §4. Page numbers are printed pages.

### E rows

| ID | Pattern | Example → fix | Not a hit / note | Source |
|---|---|---|---|---|
| E1 | Agent passive ~에 의해 ~되다 / ~에 의하여 | "조선은 태조 이성계에 의해 건국되었다" → "태조 이성계가 건국했다"; "시민에 의하여 붙잡혔다" → "시민한테 붙잡혔다"; "폭격에 의해 끊어진" → "폭격으로 끊어진" | Law/regulation basis: "~에 따라" | 공공2022: 12; 김순영: 74-75, 77; 김정우2012: 57-58 |
| E2 | Unneeded passive -되다 when the agent is known | "이번 행사는 … 높이기 위해 마련되었다" → "○○청은 … 높이고자 이번 행사를 마련하였다"; "노력이 기울여졌다" → "노력을 기울였다" | Keep the passive when the agent is unknown or irrelevant; in papers, methods sentences may keep it | 공공2022: 53, 75 ("피동보다는 능동으로 표현하는 것이 우리말답다"); 김순영: 75 |
| E3 | ~에 있어(서), ~에 있어서의 (Japanese) | "품질에 있어서 세계 최고" → "품질 면에서 세계 최고"; "이행에 있어" → "이행에서"; "지역에 있어서의" → "지역에서(의)/지역의" | — | 공공2022: 13, 77, 83; 공공2014: 13 |
| E4 | ~에 있다 meaning "is" (Japanese) | "우리의 목표는 조국통일에 있다" → "우리 목표는 조국통일이다" | Location 있다 is fine | 공공2022: 13; 공공2014: 13 |
| E5 | ~을/를 통해, ~을 통한 | "박람회 개최 등을 통해" → "박람회를 개최하여"; "현장 방문을 통한" → "현장 방문으로"; "이 지침을 통해" → "이 지침에 따라/지침대로"; "기회를 통해" → "기회에" | Physical passage (터널을 통해) is fine. Removing it often reveals the real verb | 공공2022: 19, 61, 87; 소식지2022-7: 25-26; 김순영: 77 |
| E6 | ~에 대한 / ~에 대해 / ~에 대하여 replaceable by a plain particle | "종사자에 대한 교육" → "종사자에게 교육"; "참석자들에 대하여 감사를" → "참석자들에게 감사를"; "내용에 대해 질문이" → "내용에 질문이"; "후보자에 대해 알아보기" → "후보자 알아보기" | Fix only when a plain particle (에게, 에, 을) carries the meaning. The 2014/2022 booklet itself uses "~에 대하여" as a fix for ~에 있어서 (p.13), so "about/regarding" uses are not hits. korhumanwrite found "~에 대해" more often in human text: flag clusters, not single uses | 공공2022: 41, 53, 63, 99; 소식지2022-7: 26; 김정우2012: 56 (대하다 frequency) |
| E7 | ~(으)로부터 | "그 사람으로부터 … 들은" → "그 사람에게서"; "긴장으로부터의 해방" → "긴장에서 벗어나는" | Source of a quantity in data text ("A로부터 추정") may stay; prefer "~에서" | 공공2022: 97; 김순영: 77; 김정우2012: 57 |
| E8 | Stacked particles before a noun: ~에서의, ~(으)로부터의, ~(으)로의, ~에 있어서의 | "2층에서의 살림" → "2층에서 시작한 살림"; "지역에 있어서의" → "지역의" | Fix by adding the predicate the English preposition hid | 김순영: 76-77; 공공2022: 77 |
| E9 | ~을 필요로 하다 | "현장에서 필요로 하는" → "현장에서 필요한" | — | 공공2022: 87 |
| E10 | ~에 위치한 | "성수동에 위치한" → "성수동에 있는/자리 잡은" | — | 공공2022: 53 |
| E11 | ~(으)로 인한 | "테러로 인한 피해" → "테러로 발생하는/테러에 따른 피해" | — | 소식지2022-7: 26 |

### S rows

| ID | Pattern | Example → fix | Not a hit / genre note | Source |
|---|---|---|---|---|
| S1 | Inanimate or abstract subject doing a human action (말해 주다, 보여 주다, 알려 주다, -게 하다, 만들다, 놀라게 하다) | "이 설문조사 결과는 … 점을 말해 주고 있다" → "… 점을 이 설문 조사 결과에서 알 수 있다"; "… 점이 … 영향을 많이 받았음을 말해 줌" → "… 영향을 받은 구호가 많음"; "이 말은 나를 놀라게 했다" → "이 말에 나는 무척 놀랐다"; "무더운 바람이 우리를 지치게 했지만" → "무더운 바람 때문에 우리는 지치기도" | Fix: make the person or institution the subject, turn the inanimate noun into an adverbial (-에, -에서, -으로, 때문에). Not a hit: a subject that stands for an organisation or group (EU, 정부, 한국 대표팀; 김도훈 calls the rule normative). Papers: "이 결과는 ~을 보여 준다" is an academic convention. So is a self-reference subject with a research verb ("본 연구는/본고는/이 논문은 ~을 분석한다, 제시한다, 다룬다, 추정한다, 확인하였다"): not a hit (user decision 2026-12-16, no source read for this case). Suggest a fix only when the verb is a vague human act (말해 준다, 시사점을 준다) or the sentence stacks nouns | 공공2022: 13, 71; 공공2014: 13; 김도훈: 7-9 and fn5 (p.7); 김정우2012: 57 |
| S2 | Noun-centred sentence: "N의 N은 N을 V" where Korean would use a verb clause | "독일의 국제연맹 탈퇴는 관계 증진을 위한 상호 관심을 증강시켰다" → "독일이 국제연맹에서 탈퇴하면서 두 나라 모두 관계 증진에 전보다 관심을 쏟았다"; "영화는 한국 전통의 아름다운 재현이었다" → "영화는 한국의 전통을 아름답게 재현했다" | Readers often tolerate the noun version (직역주의), so this is style, not error. Typical in academic prose: suggest when a sentence has 3 or more nominalised events | 김정우2012: 61-63 (citing 이희재 2009: 38, 45) |
| S3 | have → 가지다 / 가지고 있다 | "사랑하는 처자를 가진 가장" → "처자가 있는/딸린 가장"; "아름다운 목소리를 가지고 있다" → "목소리가 아름답다"; "회의를 갖는다" → "연다" | Dictionary senses are normal uses (job/qualification, holding a meeting, an attitude, a relation: 한국어기초사전 가지다 senses 3, 4, 11, 12), yet the booklet still calls "회의를 갖는다" 영어식. 온라인가나다 qna_seq=308036 (2024-12-19) reads "문제들도 가지고 있다" as an extended '소유하다' use, not an error. Report as "사전에 있는 쓰임, 다만 ~이 더 우리말답다". korhumanwrite measured "가지다" in 53-54% of human paper bodies: do not flag single uses in papers | 김순영: 72-73; 공공2022: 57; 김정우2012: 56-57 |
| S4 | Plural -들 copying English -s | "다른 모든 집들" → "다른 모든 집"; "네 명의 남자들" → "남자 넷"; "과부들이었다" → "과부가 많았다"; "새로운 아이디어들과 방법들" → "여러 가지 남다른 생각과 방법" | E-strength when plurality is already marked (모든, 온, 많은, numerals, 더미). Otherwise -들 carries nuance (책이 많다 vs 책들이 많다), so do not add or delete mechanically | 김도훈: 5-7; 김순영: 75-76; 김정우2013: 79-80 |
| S5 | Pronouns 그, 그녀, 그의, 그것, 이것 copying English pronouns | "그녀는 어떻게 그걸 다 알까?" → "언니는 어떻게 그걸 다 알까?"; "그 가죽이 아직도 따뜻할 때 그것을 두르십시오" (drop 그것을) | Drop the pronoun or repeat the noun/title. Korean does not need a subject in every sentence | 김도훈: 9-11; 김정우2012: 57, 64-65; 김정우2013: 68 |
| S6 | Commas after topic 은/는 and after sentence-initial conjunctions (Japanese 読点 habit) | "저는, 작년 가을부터 올 봄에 걸쳐서, 친구와 함께, 스포츠 센터에서 수영을 배웠습니다." → drop the commas | Korean newspapers: 0.36 commas per sentence vs Japanese 1.49 | 김한식: 89-91 |

### F rows (frequency markers of translated Korean; flag clusters only)

| ID | Form that translated Korean uses more | Native Korean alternatives (same register) | Source |
|---|---|---|---|
| F1 | Stock connectives 왜냐하면, 만약/만일, ~에도 불구하고, 그러나/하지만 (and fewer 그런데, 및, 한편) | Use a connective ending (-아서, -면, -지만) or 그런데 where the link is a turn, not a contrast | 김정우2012: 56-58 and fn9 (p.59) |
| F2 | Degree adverbs 가장, 매우, 아주, 너무 | Drop or give the number | 김정우2012: 56 |
| F3 | 것, 때문 | Name the thing; 탓/덕분 where fitting | 김정우2012: 56, 59-60 |
| F4 | Periphrastic tense -고 있다, -아/어 왔다, -을 것이다 | Simple tense when no progressive or continuous meaning is needed | 김정우2012: 57 |
| F5 | Long causative -게 하다, -게 만들다; ability negation -ㄹ 수 없다 | Short causative or plain verb; 못 + verb | 김정우2012: 57-58 |
| F6 | -(으)로 되다 for -이/가 되다; many -의; 은/는 where 이/가 fits | Restore 이/가; replace -의 with a clause | 김정우2012: 56-57 |

## 2. Related forms the sources fix without calling them 번역투

Report these under their own name, not as 번역투.

| Pattern | Example → fix | Source |
|---|---|---|
| Unneeded -시키다 | "-하다로 표현할 수 있는데도 불필요하게 -시키다를 쓰는 것은 우리말답지 않다" | 공공2022: 55, 75 |
| ~의 경우 used as a topic marker | "자체안의 경우" → "자체안은" (reason given: 간결하게 쓴다) | 공공2022: 71 |
| Noun-only chains with dropped particles | "계획을 수립, 올 하반기부터 시행" → "계획을 수립하여 …" | 공공2022: 12 |

## 3. Rows carried over from earlier lists without a source read here

These came from the old korhumanwrite §4.4 table and the old ko-translate ban list. Keep using them as S-tier suggestions, but say "출처 미확인" when you report one.

| Pattern | Fix | Came from |
|---|---|---|
| Double passive 되어지다, 보여지다, 잊혀지다 | 되다, 보이다, 잊히다 | korhumanwrite 4.4, ko-translate |
| ~하는 것이 가능하다 | ~할 수 있다 | ko-translate |
| Nominalisation "~의 실시", "~화 진행" | Verb ("실시하다" → "하다"; booklet p.63 also prefers 하다 over 실시하다) | ko-translate; related: 공공2022: 63 |
| "~되고 있다" repeated in one paragraph | Simple tense (see F4) | korhumanwrite 4.4 |
| Long relative clause stacked before a noun | Split into two sentences | korhumanwrite 4.4 |
| Calqued English adverbs and verdicts: "조용히", "진정으로", "필요성은 명확하다" | Drop or give the evidence | korhumanwrite 4.4 |

## 4. Sources (all read in full unless noted)

- 김순영 = 김순영 (2012), 「영한 번역에 나타난 번역투 문장」, 『새국어생활』 22(1), 67-79. https://www.korean.go.kr/nkview/nklife/2012_1/22_0105.pdf
- 김정우2012 = 김정우 (2012), 「현대 국어 번역문의 실태」, 『새국어생활』 22(1), 53-66. https://www.korean.go.kr/nkview/nklife/2012_1/22_0104.pdf
- 김한식 = 김한식 (2012), 「일한 번역에 나타난 번역투 문장」, 『새국어생활』 22(1), 81-98. https://www.korean.go.kr/nkview/nklife/2012_1/22_0106.pdf
- 김도훈 = 김도훈 (2009), 「영한 번역시 발생하는 번역투에 대한 고찰」, 『통역과 번역』 11(2), 3-19. KCI ART001410360 (free PDF on KCI).
- 김정우2013 = 김정우 (2013), 「국어의 특징과 번역상의 함의 - 시점과 사건성을 중심으로」, 『통역과 번역』 15(2), 67-84. KCI ART001841810. Background on subject omission, mobile point of view and -들; no checklist.
- 공공2022 = 국립국어원 (2022), 『개정판 한눈에 알아보는 공공언어 바로 쓰기』. https://www.korean.go.kr/front/etcData/etcDataView.do?etc_seq=699 . Section 「외국어 번역 투 삼가기」 p.12-13; other pages are corrected example documents. The booklet aims at plain public writing for general readers. Only its 번역투 form corrections (and the §2 forms) are used here; its plain-language advice (easier words, shorter sentences for citizens) is not a rule in this file (user decision 2026-12-16).
- 공공2014 = 국립국어원 (2014), 『한눈에 알아보는 공공언어 바로 쓰기』, p.12-13 (same section; checked from page images, text layer unreadable).
- 소식지2022-7 = 국립국어원 소식지 2022년 7월호, 「번역 투 표현을 고쳐 써요!」, p.25-26 (image page). https://www.korean.go.kr/nkview/news_pdf/2022_7.pdf
- 온라인가나다 = 국립국어원 온라인가나다 answers qna_seq=304347 (2024-10-15) and 308036 (2024-12-18, 12-19), korean.go.kr.
- 한국어기초사전 = 국립국어원 한국어기초사전, 가지다 entry (senses 3, 4, 11, 12), krdict.korean.go.kr.

## 5. Seen but not verified (do not cite as 국립국어원 rules)

- wikidocs.net/165392 lists 가지다 uses that "국립국어원에서는 번역 투로 보지 않는다". It cites a 온라인가나다 answer that is now deleted. The senses match the dictionary, but the "not 번역투" wording is unverified.
- A column (엄민용, ppss.kr, 2026-01-21) quotes 국립국어원 that "시간을 가지다" is hard to call wrong. Secondary.
- 이희재 (2009) 『번역의 탄생』 was not read; only the pages quoted inside 김정우2012 are used.
- No source read here calls "~의 경우" 번역투.
