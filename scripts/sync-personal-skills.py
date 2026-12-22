#!/usr/bin/env python3
"""
sync-personal-skills.py — keep the repository copies of the owner's personal
skills paper-flow-map, termhumanwrite, paperhumanwrite, econ-paper-prefs, CCC,
CCCX, korhumanwrite and ko-bunyeoktu in step with the personal versions in ~/.claude/skills/.

The personal version is the source of truth. On the owner's PC Claude Code
loads it, because a personal skill overrides a project skill of the same name
(https://code.claude.com/docs/en/skills); the copy here is for people who
clone this repository. The third-party skills econ-write and econ-review are
not bundled (owner decision 2026-11-29): README.md says how to install them,
and this script never copies them.

  python3 scripts/sync-personal-skills.py           # dry run (default): what would change
  python3 scripts/sync-personal-skills.py --apply   # copy, then re-apply the repo-only edits
  python3 scripts/sync-personal-skills.py --check   # warnings only, always exits 0 (backtest)

Repo-only edits, re-applied on every --apply:
  - left out: __pycache__/ and *.pyc;
  - paper-flow-map/SKILL.md: the "Codex copy:" and "Tool folder:" lines name
    folders on the owner's PC and are replaced with project-relative wording,
    and the "Samples:" sentence (research folders and private artifact links)
    is cut from its line;
  - termhumanwrite/SKILL.md: the reviewer-command lines and the process checks
    that need the owner's model bridges ("- Astra: ", "- Within 1 minute, ...",
    "- Attach files by putting ...") are replaced with generic wording and the
    "- Neon: " line is dropped; the three lines that describe the owner's own
    term paper (origin, factual-fix and earlier-decision examples) are replaced
    with generic examples;
  - paperhumanwrite/SKILL.md: the "Reviewer commands (owner's PC): " line is
    replaced with generic wording;
  - econ-paper-prefs/SKILL.md: the "Moved here from ..." line (the owner's plugin
    history) is replaced with a line saying these are the lab's default language rules;
  - CCCX/SKILL.md: the "Follow each provider's terms ..." line points to the
    provider-terms links in this repository's README.md instead of the runner's own
    README, which is not shipped;
  - korhumanwrite/SKILL.md: the opening line, which names the session that built the
    skill, the line on where the rule documents came from and the
    ".hwp" line, which names the owner's personal-skill path, get generic wording; the
    ".hwpx"/".docx" line drops the owner's `hwp-read` skill, which is not shipped (the
    two reading lines also note what the tested routes do with tables and equations);
  - korhumanwrite/references/: the first rule document's dated header line says who
    wrote it, its 번역투 section points to the bundled ko-bunyeoktu folder instead of the
    owner's personal-skill path, and three examples in the second that resemble the
    owner's research topic are replaced with neutral ones;
  - ko-bunyeoktu/: the lines that name the owner's term paper, an index and terms from
    the owner's research, and the unshipped skills `hwp-read` and `ko-translate` get
    generic wording.
The owner's personal skill gpt-review is not bundled (owner decision 2026-12-14): CCC
covers a one-shot GPT review with a two-turn run on the newest Astra at xhigh, and
CCCX needs CCC's runner, so one GPT-review path is kept.
--apply refuses to write a copy that would still hold a drive path (D:/,
C:/Users/...) or a claude.ai/artifact/ link; check-repo-hygiene.py rejects the
same patterns in the committed copy.
Text files are compared and written with LF line endings.
"""

from __future__ import annotations

import argparse
import difflib
import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEST_ROOT = REPO / ".claude" / "skills"
DEFAULT_SOURCE = Path.home() / ".claude" / "skills"
# The same names are BUNDLED_SKILLS in check-spec-conformance.py, check-skill-integrity.py
# and check-repo-hygiene.py: the first two treat findings inside these copies as advisories,
# and check-repo-hygiene.py rejects machine paths and private links in them.
SKILLS = ("paper-flow-map", "termhumanwrite", "paperhumanwrite", "econ-paper-prefs", "CCC", "CCCX", "korhumanwrite", "ko-bunyeoktu")

EXCLUDE_DIRS = {"__pycache__"}
EXCLUDE_SUFFIXES = (".pyc",)
LINE_EDITS = {
    ("paper-flow-map", "SKILL.md"): {
        "Codex copy: ": (
            "Project copy: this folder ships with the repository "
            "(`.claude/skills/paper-flow-map/`). The repository owner's personal skill of the "
            "same name is the source of truth, and `scripts/sync-personal-skills.py` refreshes "
            "this copy from it. Codex does not publish, so a `flow-map.html` that Codex changed "
            "is published from a Claude session."
        ),
        "Tool folder: ": (
            "Tool folder: the folder that holds this SKILL.md "
            "(`.claude/skills/paper-flow-map/` in this repository; `$K` below)"
        ),
    },
    ("termhumanwrite", "SKILL.md"): {
        # The owner's term paper: the copy keeps the rule and drops the paper's content.
        "Built from the user's requests in the 2026-12-01 session on ": (
            "Built from the user's requests in the 2026-12-01 session on a course term paper "
            "(user decision 2026-12-01). Use it on a term paper that is already written and only "
            "needs its final content and style pass. For journal papers use the sibling "
            "`/paperhumanwrite`, which keeps claim sentences author-first, calibrates to the "
            "target journal and logs AI use for disclosure."
        ),
        "- Fix factual problems found along the way ": (
            "- Fix factual problems found along the way (for example an attribute list that "
            "wrongly includes a variable the design excludes, a causal overclaim drawn from a "
            "cross-section, an undefined acronym)."
        ),
        "- Keep the user's earlier decisions even if a reviewer proposes otherwise.": (
            "- Keep the user's earlier decisions even if a reviewer proposes otherwise. Example: "
            "the order of reasons the user chose for a hypothesis."
        ),
        # Reviewer commands and process checks that need the owner's model bridges.
        "- Astra: ": (
            "- This repository does not ship the owner's bridges to GPT Astra and Gemini Neon. "
            "Use two independent models you can call, with the same brief, in parallel."
        ),
        "- Within 1 minute, check that both ": "- Within 1 minute, check that both started.",
        "- Attach files by putting ": (
            "- Attach the PDF and a text dump of the submission copy. Do not attach unrelated "
            "private data."
        ),
    },
    ("paperhumanwrite", "SKILL.md"): {
        "Reviewer commands (owner's PC): ": (
            "Reviewer commands: this repository does not ship the owner's bridges to GPT Astra "
            "and Gemini Neon. Use two independent models you can call (for example GPT through "
            "the Codex CLI and a second model through your own script), with the same brief, in "
            "parallel."
        ),
    },
    ("econ-paper-prefs", "SKILL.md"): {
        "Moved here from ": (
            "Lab default: these are the repository owner's language rules for papers, shipped "
            "as a starting point. Change your personal copy if your lab or journal differs. "
            "These rules apply equally to econ-write, econ-review and any other paper work."
        ),
    },
    ("korhumanwrite", "SKILL.md"): {
        "Korean sibling of `/termhumanwrite` and `/paperhumanwrite`": (
            "Korean sibling of `/termhumanwrite` and `/paperhumanwrite` (both are for English "
            "text). Built on 2026-12-06 from two rule documents that were checked against their "
            "sources. The user talks with you in Korean. Report in Korean."
        ),
        "Both documents are in `references/` next to this file": (
            "Both documents are in `references/` next to this file. Each lists its sources at "
            "the end."
        ),
        "   - `.hwp`: `~/.claude/skills/termhumanwrite/": (
            "   - `.hwp`: the sibling `termhumanwrite` skill's `tools/dump_text.py`, then "
            "`iconv -f UTF-16 -t UTF-8`. Pass Windows paths, run Python with "
            "`PYTHONUTF8=1 python -I`. The dump writes table cells in reading order with no "
            "table marker, one line per paragraph in a cell (a merged cell appears once), and "
            "leaves equations out (checked 2026-12-15): read a hit on a short cell line as "
            "table text."
        ),
        # This prefix matches the personal line both before and after the owner pastes the
        # released wording into it, and not the step-6 line that starts the same way.
        "   - `.hwpx`, `.docx`: read": (
            "   - `.hwpx`, `.docx`: read `.hwpx` by the same route as `.hwp` (Hangul opens both; "
            "checked 2026-12-14), and `.docx` with `pandoc -t plain --wrap=none`. By default pandoc breaks paragraphs at 72 "
            "columns, which can spread a paragraph's connectives over several lines so that the "
            "connective-cluster check (`C4`) misses them (it did in testing, 2026-12-15). A "
            "simple table comes out ruled with `-`; a table with a merged cell, or with a cell "
            "that holds two paragraphs, comes out as a grid of `+`, `|` and `=` (each case "
            "checked on its own). Cell text is indented or follows `|`, so in all three tested "
            "tables a sentence-initial connective inside a cell was not flagged: read table "
            "cells yourself. Equations come out as plain text. "
            "If the tool for the format is not installed, ask the "
            "user for a `.txt` or `.md` export. These two formats are report-only (see step 6)."
        ),
    },
    # The rule documents: the header names who wrote them, and the examples that resemble the
    # owner's own research topic are replaced with neutral ones.
    ("korhumanwrite", "references/한국어-AI티-안-나는-글쓰기.md"): {
        "작성일 2026-10-11.": (
            "작성일 2026-10-11. 저장소 소유자의 요청으로 Claude가 국내 자료를 모아 검토하고 의견을 "
            "정리한 문서다. 문서 안의 \"내\"는 이 문서를 쓴 Claude를 가리킨다. `/korhumanwrite`가 "
            "규칙 출처로 읽는다."
        ),
        "번역투의 꼴과 고치는 법은 `~/.claude/skills/ko-bunyeoktu/": (
            "번역투의 꼴과 고치는 법은 함께 든 스킬 `ko-bunyeoktu`의 `references/bunyeoktu-rules.md` 한 "
            "곳에만 둔다(사용자 결정 2026-12-16). 번역투 항목을 판정하거나 고칠 때는 그 문서를 끝까지 "
            "읽고 행 번호(E1, S3 등)와 출처 쪽수를 함께 적는다. 이 절에 있던 10줄 표의 항목은 그 문서의 "
            "E1·E2·E3·E5·E8, S1·S3·S5, F4와 3절(출처 미확인)로 모두 옮겼다. 아래 문단의 사람·LLM 빈도 "
            "근거와 8절, `tools/scan_ko.py`의 `T 번역투` 목록은 AI 티를 재는 근거이므로 이 스킬에 남긴다. "
            "`T` 목록을 고치면 그 문서의 E 행과 맞는지 함께 본다."
        ),
    },
    ("korhumanwrite", "references/글쓰기-지침-AI-문체-10가지.md"): {
        "- **대신**: B만 쓴다.": (
            '- **대신**: B만 쓴다. "이 연구는 단순한 현황 정리가 아니라 인과 분석이다" → '
            '"이 연구는 보조금 단가 인상이 밀 재배면적을 얼마나 늘렸는지 추정한다."'
        ),
        "- **대신**: 내용을 바로 쓴다.": (
            '- **대신**: 내용을 바로 쓴다. 실제로 덜 다뤄진 내용이면 그 근거를 쓴다. '
            '"검토한 국내 연구 12편 가운데 지역별 효과를 따로 추정한 것은 1편이다."'
        ),
        "- **대신**: 무엇이 얼마나 달라지는지 쓴다.": (
            '- **대신**: 무엇이 얼마나 달라지는지 쓴다. "단가를 ha당 50만 원 올리면 밀 면적이 약 '
            '1,200ha 늘어난다." 크기를 모르면 모른다고 쓴다.'
        ),
    },
    # The 번역투 table moved to ko-bunyeoktu (2026-12-16); the copy points to the sibling folder.
    ("ko-bunyeoktu", "SKILL.md"): {
        "when_to_use: Check Korean sentences": (
            "when_to_use: Check Korean sentences or a Korean document for 번역투 (translationese - "
            "English or Japanese structures copied into Korean) and propose fixes with the source "
            "and page for each rule. Works on text written directly in Korean (papers, term papers, "
            "reports), not only on translations. Use when the user says \"번역투\", \"번역 투\", "
            "\"직역투\", \"번역체\", \"번역문 같아\", \"영어 직역 같아\", \"일본어 투\", or asks "
            "whether a Korean sentence reads like a translation. Not for a general AI-style check "
            "(/korhumanwrite) or for translating a text."
        ),
        "Built 2026-12-16 at the user's request": (
            "Built 2026-12-16 at the repository owner's request. User decisions: model-invocable; "
            "this skill's reference file is the single source of truth for 번역투 rules across skills."
        ),
        "1. **Scope.** Take the sentences": (
            "1. **Scope.** Take the sentences the user gave, or the file and section they named. "
            "Infer the genre (논문, 보고서, 일반); if unclear and it changes the advice (S1, S2, S3 "
            "differ by genre), ask with a decision card. For `.hwp`/`.hwpx`, read the text by the "
            "route in step 2 of the sibling `korhumanwrite` skill. Judge whole sentences in context "
            "(user decision 2026-12-16): if you were given part of a sentence and the source file is "
            "available, find and read the whole sentence and the sentence before it; parallel "
            "clauses and the subject of the other clause change the verdict. If the file is not "
            "available, judge what you have and say in the report that the rest of the sentence was "
            "not seen."
        ),
        "   Before you report, compare each fix": (
            "   Before you report, compare each fix with its 원문 (user decision 2026-12-16): in the "
            "최소안 every change must sit inside a span listed under 걸린 곳; in the 권장안, inside a "
            "걸린 곳 or 번역투 아님 span. In both, every span listed under 그대로 둔 것 must appear "
            "unchanged. If not, rewrite the fix. Then check each fix itself against the E and S rows: "
            "removing a form can expose a new hit (for example, \"지수 A의 경우 … 곱한다\" → \"지수 "
            "A는 … 곱한다\" makes the index read as the doer of 곱한다, an S1 hit). If it does, rewrite "
            "the fix."
        ),
        "- `korhumanwrite` (§4.4 of its reference)": (
            "- `korhumanwrite` (§4.4 of its reference) points to this file instead of keeping its own "
            "list. `korhumanwrite/tools/scan_ko.py` items `T 번역투` and `T3` (가지다 cluster) overlap "
            "some rows but are not an exact mirror (see the rules file header); when rows change, "
            "check that regex list too, and ask the user before changing the scanner."
        ),
    },
    ("ko-bunyeoktu", "references/bunyeoktu-rules.md"): {
        "- `ko-translate/SKILL.md` (its": (
            "- `ko-translate`, a personal translation skill of the repository owner that is not "
            "shipped here (its 번역투 ban list was replaced by a pointer to this file)."
        ),
        "- **Keep meaning.**": (
            "- **Keep meaning.** A fix must keep the claim, numbers, terms, hedging strength and the "
            "agent. Technical and field terms are never translationese (user decision recorded in "
            "korhumanwrite). Project term rules (for example a term list in the project's AGENTS.md) "
            "override any fix here."
        ),
    },
    ("CCCX", "SKILL.md"): {
        "Follow each provider": (
            "Follow each provider's terms and usage policies (linked under \"Provider terms for "
            "CCC and CCCX\" in this repository's README.md). The user is responsible for "
            "compliance. Call `agy` only through `model_bridge.py`. Never read or reuse a CLI's "
            "sign-in tokens."
        ),
    },
}
# Text cut from the one line that holds its label, from the label to the end of that line.
LABEL_CUTS = {
    ("paper-flow-map", "SKILL.md"): ("Samples: ",),
    # The second owner-only reviewer command; the "- Astra: " line above covers both.
    ("termhumanwrite", "SKILL.md"): ("- Neon: ",),
}
# Machine paths and private links; check-repo-hygiene.py holds the same pattern.
# A letter after a backslash is a regex escape (\d:\d in a timestamp pattern), not a
# drive, and C:\Windows is the generic SystemRoot fallback in the CCC runner.
LEAK = re.compile(r"(?<![A-Za-z0-9\\])[A-Za-z]:[/\\](?![/\\]*Windows\b)|claude\.ai/artifact/"
                  r"|/(?:home|Users)/[^/\s`'\"]+/")
MAX_DIFFS = 3
MAX_DIFF_LINES = 40


def is_text(data: bytes) -> bool:
    if b"\0" in data:
        return False
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def normalise(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n") if is_text(data) else data


def list_files(root: Path) -> dict[str, Path]:
    files = {}
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if p.suffix in EXCLUDE_SUFFIXES:
            continue
        files[rel.as_posix()] = p
    return files


def apply_line_edits(skill: str, rel: str, data: bytes, problems: list[str]) -> bytes:
    edits = LINE_EDITS.get((skill, rel), {})
    cuts = LABEL_CUTS.get((skill, rel), ())
    if not edits and not cuts:
        return data
    lines = data.decode("utf-8").split("\n")
    for prefix, replacement in edits.items():
        hits = [i for i, line in enumerate(lines) if line.startswith(prefix)]
        if len(hits) != 1:
            problems.append(f"{skill}/{rel}: expected one line starting with {prefix!r}, "
                            f"found {len(hits)} — update LINE_EDITS in this script")
            continue
        lines[hits[0]] = replacement
    drop = set()
    for label in cuts:
        hits = [i for i, line in enumerate(lines) if label in line]
        if len(hits) != 1 or lines[hits[0]].count(label) != 1:
            problems.append(f"{skill}/{rel}: expected the label {label!r} once, found it on "
                            f"{len(hits)} line(s) — update LABEL_CUTS in this script")
            continue
        kept = lines[hits[0]].split(label)[0].rstrip()
        if kept:
            lines[hits[0]] = kept
        else:
            drop.add(hits[0])
    lines = [line for i, line in enumerate(lines) if i not in drop]
    return "\n".join(lines).encode("utf-8")


def expected_tree(source: Path, skill: str, problems: list[str]) -> dict[str, bytes]:
    tree = {}
    for rel, path in list_files(source / skill).items():
        data = normalise(path.read_bytes())
        tree[rel] = apply_line_edits(skill, rel, data, problems)
    for rel, data in tree.items():
        if is_text(data):
            m = LEAK.search(data.decode("utf-8"))
            if m:
                problems.append(f"{skill}/{rel}: holds a machine path or private link "
                                f"({m.group(0)}) — add a repo-only edit for it")
    return tree


def compare(skill: str, tree: dict[str, bytes]) -> tuple[list[str], list[str], list[str]]:
    current = {rel: normalise(p.read_bytes()) for rel, p in list_files(DEST_ROOT / skill).items()}
    added = sorted(set(tree) - set(current))
    removed = sorted(set(current) - set(tree))
    changed = sorted(rel for rel in set(tree) & set(current) if tree[rel] != current[rel])
    return added, changed, removed


def show_diff(skill: str, rel: str, tree: dict[str, bytes]) -> None:
    dest = DEST_ROOT / skill / rel
    old = normalise(dest.read_bytes()) if dest.is_file() else b""
    new = tree.get(rel, b"")
    print(f"\n--- {skill}/{rel}")
    if not (is_text(old) and is_text(new)):
        print(f"  binary file differs ({len(old)} bytes -> {len(new)} bytes)")
        return
    diff = list(difflib.unified_diff(old.decode("utf-8").splitlines(), new.decode("utf-8").splitlines(),
                                     "repository copy", "personal version (after repo-only edits)",
                                     lineterm="", n=1))
    for line in diff[:MAX_DIFF_LINES]:
        print("  " + line[:200])
    if len(diff) > MAX_DIFF_LINES:
        print(f"  ... {len(diff) - MAX_DIFF_LINES} more diff lines")


def write_tree(skill: str, tree: dict[str, bytes], removed: list[str]) -> None:
    dest = DEST_ROOT / skill
    for rel, data in tree.items():
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    for rel in removed:
        (dest / rel).unlink()
    for d in sorted((p for p in dest.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        if d.name in EXCLUDE_DIRS:
            shutil.rmtree(d)
        elif not any(d.iterdir()):
            d.rmdir()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="show what would change (default)")
    mode.add_argument("--apply", action="store_true", help="copy and re-apply the repo-only edits")
    mode.add_argument("--check", action="store_true", help="warnings only; always exits 0")
    ap.add_argument("--source", type=Path, default=DEFAULT_SOURCE,
                    help="personal skills folder (default: ~/.claude/skills)")
    args = ap.parse_args()

    missing = [s for s in SKILLS if not (args.source / s / "SKILL.md").is_file()]
    if missing:
        msg = f"no personal version of {', '.join(missing)} under {args.source}"
        if args.check:
            print(f"personal-skills: {msg} — skipped (expected on any PC but the owner's, and in CI)")
            return 0
        print(f"sync-personal-skills: {msg}", file=sys.stderr)
        return 2

    problems: list[str] = []
    plans = {}
    for skill in SKILLS:
        tree = expected_tree(args.source, skill, problems)
        plans[skill] = (tree, *compare(skill, tree))

    total = sum(len(a) + len(c) + len(r) for _, a, c, r in plans.values())
    for skill, (_, added, changed, removed) in plans.items():
        print(f"{skill}: {len(added)} added, {len(changed)} changed, {len(removed)} removed")

    if args.check:
        if total:
            print(f"WARNING: {total} file(s) of the repository copies differ from the personal "
                  f"versions on this PC — run scripts/sync-personal-skills.py to see them")
        for p in problems:
            print(f"WARNING: {p}")
        if not total and not problems:
            print("personal-skills: repository copies match the personal versions")
        return 0

    if problems:
        for p in problems:
            print(f"ERROR: {p}", file=sys.stderr)
        return 1

    if not args.apply:
        shown = 0
        for skill, (tree, added, changed, removed) in plans.items():
            for rel in changed + added + removed:
                if shown == MAX_DIFFS:
                    break
                show_diff(skill, rel, tree if rel not in removed else {})
                shown += 1
        print(f"\ndry run: {total} file(s) would change; rerun with --apply to copy")
        return 0

    for skill, (tree, added, changed, removed) in plans.items():
        write_tree(skill, tree, removed)
    print(f"applied: {total} file(s) changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
