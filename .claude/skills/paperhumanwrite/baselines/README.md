# Baselines: human journal prose, 2015-2021

Summary statistics only. No article text is stored here or in any repository.

## Source
- Corpus study of 2026-12-01: 868 open-access research articles from 100 journals in 10 field groups (the owner's journal list), published 2015-2021 by Crossref's earliest publication date, so before ChatGPT.
- Open access was decided from OpenAlex metadata, not from whether a page opened (the PC has institutional access). Publisher HTML for 722 articles; repository PDFs (published or accepted versions) for 146.
- Body text only: abstract, references, back matter, tables, figures and math removed. Paragraph and section metrics use the HTML articles only.
- Collection: eight Sonnet agents with an ego-browser collector; analysis with `tools/style_metrics.py` (this version). The corpus itself stays outside git on the owner's PC.

## Files
- `journal_baselines.tsv`: 15 target journals with n >= 12 (p25, median, p75, bootstrap 95% CI of the median, n, n_html). Status "primary" for n >= 25; "provisional (field band is primary)" for FoodPol 20, CJAE 19, JAERE 12, EnEcon 12. Paragraph metrics (`para_*`) use n_html instead of n for the same rule and are left out below n_html 12 (EnEcon, JAERE). JARE has no texts (AgEcon Search pages carry no HTML body): use the agfood field.
- `field_baselines.tsv`: ALL and 10 fields (agfood, envres, energy, climate, rural, dev, applied, top5, general, behav); each journal weighted equally within a field.
- `tell_thresholds.tsv`: pooled distribution (p05-p95, share with zero) of each metric, all articles weighted equally. The tool marks tails from this file.
- `section_metrics.tsv`: p25, median and p75 by section type (introduction, data, method, results, discussion, conclusion), with n per section. HTML articles only, sections of at least 300 words, all fields pooled, section type matched from heading words. Not journal-specific.
- `word_rates.tsv`: watch-list words: share of articles using each at least once, mean and p90 per 10,000 words, and a class (rare < 5%, uncommon 5-20%, common >= 20%).
- `agecon-pooled-2019-2021.tsv` was removed: nine articles, superseded.

## Units
Per 1,000 words unless the metric ends in `_pct` (percent of sentences or paragraphs), `_median` or `_words` (words), or `sent_cv` (ratio). Word rates are per 10,000 words.

## Limits
- Human-only corpus: the numbers describe pre-2023 human prose. They say nothing about the probability that a text is AI-written, and there is no AI comparison corpus.
- With the tool's 13 tail checks (p95/p05, rare patterns need a raw count of at least 3), 38.8% of these human articles had at least one tail, 13.9% two, 4.5% three or more.
- Open-access selection (funder mandates, more European authors); Elsevier HTML was partly behind verification pages, so some Elsevier journals rely on repository PDFs (accepted manuscripts, pre-copyedit, some table debris).
- Small samples: four provisional journals; top5 (n = 27) and general (n = 31) fields have wide bands.
- Regex heuristics: sentence splitting, passive voice, ", -ing" clauses, citations (superscript citations in Nature-type journals are not counted, so climate citation density is understated).
- No split by native language or by number of authors.
