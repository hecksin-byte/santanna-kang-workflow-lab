---
name: econ-paper-prefs
description: "경제학 논문의 언어와 두 언어 초록에 관한 사용자 선호입니다."
when_to_use: The user's preferences for writing and reviewing economics papers - which language the body and abstract use, bilingual abstracts, and how econ-write and econ-review apply to Korean manuscripts. Use whenever a paper's language comes up or must be chosen, when writing a bilingual abstract, and alongside econ-write or econ-review on any paper, thesis or term paper. Examples - "논문 어떤 언어로 쓸까", "초록 두 언어로", "영문 초록 붙여줘", "국문 초록도 써줘". Not for writing that is not a paper.
---

# Paper writing and review preferences

Lab default: these are the repository owner's language rules for papers, shipped as a starting point. Change your personal copy if your lab or journal differs. These rules apply equally to econ-write, econ-review and any other paper work.

## Language

- When you ask or decide the language of a paper's body or abstract, offer only **Korean** and **English**. Do not offer Traditional Chinese (zh-TW), which the old plugin offered.
- A bilingual abstract is **Korean + English**.

## With econ-write and econ-review

- econ-write's style rules were written for English economics papers. For an English body, apply them as written. For a Korean body, apply only the structural advice (stating the contribution, building the introduction, ordering the results) and do not carry over the English sentence-level rules, which do not fit Korean prose.
- econ-review chooses its PDF renderer itself (a TeX renderer first, ReportLab only when no TeX renderer is available). If Korean text in the PDF comes out broken, tell the user that the PDF failed, and hand over `report.md` and `fix-plan.md` as the readable results.
- econ-review makes the judgement; econ-write writes and revises the text.
