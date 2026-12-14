# Field-journal submission requirements (agricultural, resource and environmental economics)

**Checked 2026-12-14.** Facts from each journal's or publisher's official page (except items labelled [secondary]), so that a submission does not fail on format, anonymity, data or disclosure before anyone reads the argument. Rules change: **read the journal's own page again on the day you submit.** This file is not a `/review-paper --peer` profile. Those carry referee-pool weights and are added to [`journal-profiles.md`](journal-profiles.md) only after the owner approves a draft (`CLAUDE.md`). Nothing here says which method to use ([`meta-governance.md`](../rules/meta-governance.md)).

Labels: **[read]** the page was read on the date above and the fact re-checked by the maintainer; **[agent]** a research agent read the official page and the maintainer did not re-read it; **[secondary]** not an official page.

## Limits and format

| Journal | Length | Abstract and keywords | Review | Required title-page or cover-letter items |
|---|---|---|---|---|
| AJAE (AAEA, Wiley) | main text at most 10,000 words incl. footnotes; at most 12 tables and figures; **non-compliant papers are withdrawn without review** [read] | initial submission: the first page holds only the title and abstract, and no abstract length or keyword limit is stated [read]; the 2020 final checklist for conditionally accepted papers: 250 words, up to 10 keywords, JEL codes (an agent quoted it; the maintainer's fetch of the PDF timed out) [agent] | anonymised: no acknowledgments or identifying information anywhere [read] | cover letter: pre-publication compliance, conflicts of interest, IRB and deception, ability to share data and code, main-text word count, table and figure count [read] |
| AEPP (AAEA, Wiley) | 30 double-spaced pages incl. footnotes, tables, figures, references [read] | 100 words, no equations or citations [read] | double-blind; separate title page [read] | legal or proprietary data limits in the cover letter [read] |
| JAAE (SAEA, Cambridge) | 12,000 words incl. references, tables, figures [read] | 100 words; at most 8 keywords in alphabetical order; JEL codes [read] | double-anonymous, at least two referees [read] | separate title page: competing interests, funding, data availability statement, AI declaration; CRediT roles [read] |
| JAE (AES, Wiley) | normally at most 7,000 words; notes 1,500 [read] | 250 words, up to 7 keywords, JEL codes; British English [read] | double-anonymised; normally one major revision only [read] | separate title page with the AI statement; an author must be a member of the Agricultural Economics Society (waivers exist) [read] |
| ERAE (EAAE, Oxford) | 8,000 words incl. abstract, tables, figures [read] | 100 words; at most 5 keywords [read] | three anonymous reviewers [read]; authors are asked to remove online copies and references to the paper; if they cannot, processing goes on but an anonymous review is not guaranteed [read] | cover letter with the AI disclosure; ethics statement with IRB details or a justified exemption; funding [read] |
| JAERE (AERE, Chicago) | 16,000 words incl. references, tables, figures, with the AEA PDF Word Counter result attached [read] | 150 words [read] | single or double blind is not stated; the page says only that editors may desk-reject before "anonymous peer review" [read]; an older page said double-blind [agent] | AI disclosure during submission; a disclosure statement per author; submission fee, not refunded on desk rejection [read] |
| Applied Economics Letters (Taylor & Francis) | Letters article at most 2,000 words incl. references and figure or table captions [read] | 200 words, 3-6 keywords [read] | single-anonymous, two reviewers [read] | AI declaration even when AI was not used; data availability statement; funding (or that none was obtained); CRediT roles [read]; non-refundable submission fee of $162 (or the AUD, GBP or EUR amount, plus VAT) [read] |

## Data and code

| Journal | When | What |
|---|---|---|
| AJAE | at acceptance [read] | data, readme and code, downloadable from the journal; TOP Level 1; raise proprietary or confidential data with the editor **at first submission**; preregistration strongly encouraged for experiments [read] |
| AEPP | — | document data, models and estimation; make data available for replication [read] |
| JAAE | at submission and publication [read] | data availability statement on the title page; resources available to reviewers at submission and public by publication; GitHub, Zenodo, Dataverse and OSF are given as examples; personal or departmental websites do not qualify [read] |
| JAE | at submission [read] | data availability statement; code as supplementary material for review; questionnaires and protocols for experiments; with proprietary data, explain why and how a third party can obtain access [read] |
| ERAE | before publication [read] | datasets, programs, data sources and analysis details, published on the journal site; explain why if impossible [read] |
| JAERE | — | empirical papers are published only if data and analysis are documented for replication; request an exemption in the cover letter [read] |
| Applied Economics Letters | at submission [read] | data availability statement; if data are shared, deposit them in a recognised repository by submission; the journal follows Taylor & Francis's "share upon reasonable request" data policy; no code-package requirement was found on the author-instructions page [read] |

## Generative-AI disclosure (where it goes)

- **Wiley** (AJAE, AEPP, JAE): disclose AI used to substantially edit, develop or translate any part of a manuscript; spelling, grammar and general editing need none; editors and reviewers may not upload a manuscript to an AI tool [read]. JAE puts the statement on the title page [read].
- **Cambridge** (JAAE): the title page declares whether AI was used; generated text in acknowledgements or a footnote, data or analysis use in Methods, AI images in captions; tool name, version, dates and a description [read].
- **Oxford** (ERAE): the cover letter, and Methods or Acknowledgements [read].
- **Chicago** (JAERE): a short description during submission; reviewers may not use AI to critique manuscripts [read].
- **Taylor & Francis** (Applied Economics Letters): a declaration, also when AI was not used [read].
- Do not list an AI tool as an author; each policy above treats AI use as something to disclose. Keep the AI-use log that [`paperhumanwrite`](../skills/paperhumanwrite/SKILL.md) writes, and draft the statement with [`/submission-disclosures`](../skills/submission-disclosures/SKILL.md).

## Checking a manuscript against these limits

`scripts/check-submission-format.py` measures a LaTeX manuscript's words by component, its tables and figures, abstract, keywords and JEL codes, and scans for identity leaks when `--anonymous` is given. Pass the limits from the journal's approved profile, or from the table above until one exists; for example, AJAE: `--max-words 10000 --count text,footnotes --max-exhibits 12 --anonymous`. Where a journal counts with its own tool (JAERE's AEA PDF Word Counter, AEPP's pages), that tool decides. New AJAE submissions go through Wiley Research Exchange since 2026-10-29 [read].

## What editors say they screen for first

- Scope and contribution: the JAE editor's first editorial (Brooks, 2024) sums up his predecessor's principles as "are we learning anything new and important?", for a journal receiving over 500 submissions a year [read]; JAAE returned 80 of 167 submissions in 2024 without review as out of scope [secondary: SAEA newsletter].
- Papers of purely local interest are out of scope at JAE [read]; AEPP does not publish highly mathematical articles and edits for accessibility [read]; JAERE lists exposition traits that make papers more likely to be published and cited (a clear introduction, self-explanatory tables, short paragraphs, no road-map paragraph, a conclusion that does not repeat the introduction) [read].
- Acceptance rates: AJAE about 11% (2019) [secondary]; JAE 13% on the journal page (year not stated) [read] and 11% for 2024 in the editor's report [agent]; JAAE 21.6% (2024) [secondary]; Applied Economics Letters 35% for the last full calendar year on the journal metrics page [read]. No acceptance rate was found on the AEPP, ERAE or JAERE pages listed below [read].

## Sources

- AJAE: https://onlinelibrary.wiley.com/page/journal/14678276/homepage/author-guidelines ; final checklist https://onlinelibrary.wiley.com/pb-assets/AJAE%20Author%20Checklist%20Revised%20March%202020-1590686228903.pdf
- AEPP: https://onlinelibrary.wiley.com/page/journal/20405804/homepage/author-guidelines
- JAAE: https://www.cambridge.org/core/journals/journal-of-agricultural-and-applied-economics/information/author-instructions/preparing-your-materials ; https://www.cambridge.org/core/journals/journal-of-agricultural-and-applied-economics/information/transparency-and-openness-promotion
- JAE: https://onlinelibrary.wiley.com/page/journal/14779552/homepage/forauthors.html ; editorial https://doi.org/10.1111/1477-9552.12569 ; 2024 editor's report https://doi.org/10.1111/1477-9552.12639
- ERAE: https://academic.oup.com/erae/pages/General_Instructions
- JAERE: https://www.journals.uchicago.edu/journals/jaere/instruct
- Applied Economics Letters: https://www.tandfonline.com/action/authorSubmission?show=instructions&journalCode=rael20 ; metrics https://www.tandfonline.com/action/journalInformation?show=journalMetrics&journalCode=rael20
- Wiley AI policy: https://authors.wiley.com/ethics-guidelines/index.html
