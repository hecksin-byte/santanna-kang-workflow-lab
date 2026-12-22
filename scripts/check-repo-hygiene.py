#!/usr/bin/env python3
"""Keep the repo structurally clean. Agents generate scratch; scratch must not become main.

Catches the drift that accumulates when Claude or Codex tries five approaches and four of
them get left behind: draft-named files, numbered duplicates, root clutter, stale artifacts
that were never archived, and archives with no explanation of why they exist.

Exit: 0 clean, 1 hygiene violations, 2 internal error.
"""
import os, re, sys, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Files permitted at the repository root. Anything else is clutter until allowlisted.
ROOT_ALLOW = {
    # Codex project entry point and shared-workflow installation guide.
    "AGENTS.md", "CODEX.md",
    "README.md", "CLAUDE.md", "MEMORY.md", "CHANGELOG.md", "TROUBLESHOOTING.md",
    "LICENSE", "CITATION.cff", ".gitignore", ".gitattributes",
    "Bibliography_base.bib", ".DS_Store",
    # Records which source produced the current rendered artifacts. Must live at
    # the root because it is repo-wide and read by check-staleness.py; git does not
    # preserve mtimes, so content fingerprints are the only portable answer.
    ".render-stamp",
    # Written by /voice-profile at the root (the skill documents this location);
    # an author's voice profile is a legitimate committed artifact.
    "voice-profile.md",
    # R package and environment files that /r-package-check and /capture-environment
    # work with at the root (DESCRIPTION, renv.lock, requirements.txt, a Dockerfile, ...).
    "DESCRIPTION", "NAMESPACE", ".Rbuildignore", "renv.lock", ".Rprofile",
    "requirements.txt", "environment.yml", "uv.lock", "pyproject.toml", "Dockerfile",
    # The owner's Korean user manual, kept at the root so it is the first thing
    # seen on the repository page (owner decision 2026-11-27).
    "사용설명서.md",
    # The Korean install guide of the lab release, next to the user manual.
    "시작하기.md",
}
ROOT_ALLOW_DIRS = {
    # Codex skill aliases and project-scoped role/hook registrations.
    ".agents", ".codex",
    ".claude", ".git", ".github", ".githooks", ".vscode", "Figures", "Preambles",
    "Quarto", "Slides", "docs", "explorations", "guide", "master_supporting_docs",
    "quality_reports", "scripts", "templates",
    # The project layout in .claude/rules/repo-hygiene.md ("Where each kind of file
    # goes"): generated results in output/, raw inputs in data/raw/, package-style
    # functions and tests in R/ and tests/. A fork that follows it must not fail here.
    "output", "data", "R", "tests",
    # ...and the rest of an R package (r-package-conventions.md) and a renv library.
    "man", "vignettes", "inst", "renv",
    # The deposit /replication-package assembles for a journal's data editor.
    "replication_package",
    # This project's manuscripts (CLAUDE.md folder tree: paper/main.tex, paper/<name>/).
    "paper",
}

# Names that mean "I was experimenting". These must not live in tracked source.
DRAFT_PATTERNS = [
    (r'(?i)^(untitled|tmp|temp|scratch|foo|bar|baz|asdf|test123)(?![a-z0-9])', "placeholder name"),
    (r'(?i)[-_ ](old|bak|backup|copy|orig|original|prev|deprecated)\.[a-z0-9]+$', "superseded copy — archive it or delete it"),
    (r'(?i)[-_ ](v\d+|final|new|latest|fixed|updated|real|actual)\.[a-z0-9]+$', "version-in-filename — that is what git is for"),
    # 'name 2.md' is flagged ONLY when the base 'name.md' also exists — the true
    # accidental-copy signature. Bare 'Lecture 2.tex' style names are ordinary
    # academic filenames (v2.5 audit false-positive).
    (None, None),
    (r'^.+\(\d+\)\.[a-z0-9]+$', "parenthesised duplicate — an accidental copy"),
    (r'(?i)^(copy of |untitled )', "unrenamed copy"),
]

# Copies of the owner's personal skills, synced by scripts/sync-personal-skills.py (keep this
# set equal to SKILLS there). Their file names are their source's, and a rename here is undone
# by the next sync, so a naming finding inside them is an advisory. A machine path or a private
# artifact link inside them is an error (owner decision 2026-11-29): the copies are shared, and
# the sync script's repo-only edits exist to take such text out. The check is scoped to these
# copies because template-owned files legitimately show example paths.
BUNDLED_SKILLS = {"paper-flow-map", "termhumanwrite", "paperhumanwrite", "econ-paper-prefs", "CCC", "CCCX", "korhumanwrite", "ko-bunyeoktu"}
# Same pattern as LEAK in sync-personal-skills.py: a drive path (D:/, C:/Users/..., also with
# backslashes), a home folder (/home/<name>/, /Users/<name>/), or a claude.ai artifact link.
# A letter after a backslash is a regex escape (\d:\d), not a drive, and C:\Windows is the
# generic SystemRoot fallback in the CCC runner.
LEAK = re.compile(r"(?<![A-Za-z0-9\\])[A-Za-z]:[/\\](?![/\\]*Windows\b)|claude\.ai/artifact/"
                  r"|/(?:home|Users)/[^/\s`'\"]+/")

# Directories that hold superseded work must explain themselves.
ARCHIVE_DIRS = ["explorations", "master_supporting_docs"]

# Append-only records: an entry, once committed, is never edited or removed — a
# correction is a new entry. Every committed line must still be present, in order, in
# the staged and the working-tree text; new lines may be added anywhere (a merge can
# interleave two co-authors' entries). Line endings are compared as LF, so a CRLF
# checkout does not read as an edit. ALLOW_LOG_REWRITE=1 downgrades a rewrite to a
# warning, for the one case that needs it: a disclosure redaction, explained in the
# commit. Locally the reference is HEAD, which the pre-commit hook checks before each
# commit; CI sets APPEND_ONLY_BASE to the branch the work merges into, so a rewrite
# committed without the hook is caught there.
APPEND_ONLY = ["quality_reports/replication-log.md", "quality_reports/spec-ledger.md"]

def git_blob(spec):
    """Bytes of `git show <spec>` (e.g. HEAD:path, :path), or None if there is none."""
    r = subprocess.run(["git", "-C", ROOT, "show", spec], capture_output=True)
    return r.stdout if r.returncode == 0 else None

def _lines(b):
    return b.replace(b"\r\n", b"\n").decode("utf-8", "replace").split("\n")

def _kept(old, new):
    """(True, None) if every line of `old` appears in `new` in order; else (False, first lost line no.)."""
    it = iter(enumerate(new))
    for n, line in enumerate(old, 1):
        for _, cand in it:
            if cand == line:
                break
        else:
            return False, n
    return True, None

def append_only_violations():
    """One message per append-only record whose committed lines were edited or removed."""
    out, base = [], os.environ.get("APPEND_ONLY_BASE", "").strip()
    for rel in APPEND_ONLY:
        refs = [("HEAD", git_blob(f"HEAD:{rel}"))]
        if base:
            refs.append((base, git_blob(f"{base}:{rel}")))
        refs = [(name, blob) for name, blob in refs if blob is not None]
        if not refs:                           # never committed: nothing to protect yet
            continue
        versions = []
        stages = subprocess.run(["git", "-C", ROOT, "ls-files", "-s", "--", rel],
                                capture_output=True, text=True).stdout.split("\n")
        stages = [ln.split()[2] for ln in stages if ln.strip()]
        if not stages:
            versions.append(("staged (removed from the index)", b""))
        elif stages == ["0"]:                  # a conflicted merge has stages 1-3: nothing staged yet
            versions.append(("staged", git_blob(f":{rel}") or b""))
        wt_path = os.path.join(ROOT, rel)
        versions.append(("working tree", open(wt_path, "rb").read() if os.path.isfile(wt_path) else b""))
        for ref, old in refs:
            hit = next(((where, n) for where, text in versions
                        for ok, n in [_kept(_lines(old), _lines(text))] if not ok), None)
            if hit:
                where, n = hit
                out.append(f"{rel}: committed line {n} (as of {ref}) was edited or removed in the {where} "
                           f"— this record is append-only, so add a new entry instead. For a disclosure "
                           f"redaction, commit with ALLOW_LOG_REWRITE=1 and give the reason in the commit message.")
                break
    return out

# The spec ledger's eleven-column section also records an order: a specification is approved
# before it runs (staged-analysis.md, Spec ledger). The append-only check above cannot see that,
# because a new line may be inserted above a committed one. Two checks close it: every result row
# (kept / failed / dropped / cleared) needs an earlier `approved` row for its Spec ID in the same
# text — a `cleared` row also an earlier `kept` row — and no `approved` row may be added for a
# Spec ID whose result row is already committed. A result row with an empty Spec ID is rejected,
# since nothing ties it to an approval. Rows of the nine-column section (no Spec ID column) and
# rows with another Status (`recorded`) are not read. Cells are split on unescaped pipes only, so
# `y ~ x \| fe` in a Specification cell stays one cell.
SPEC_LEDGER = "quality_reports/spec-ledger.md"
RESULT_STATUSES = {"kept", "failed", "dropped", "cleared"}   # `cleared` also needs an earlier `kept`
UNESCAPED_PIPE = re.compile(r'(?<!\\)\|')   # `y ~ x \| fe` in a cell is one cell, not two

def _ledger_rows(text):
    """(Spec ID, Status) for each row of a table whose header has both columns, in file order."""
    rows, cols = [], None
    for line in text.replace("\r\n", "\n").split("\n"):
        s = line.strip()
        if not s.startswith("|"):
            cols = None                        # a markdown table ends at its first non-table line
            continue
        parts = UNESCAPED_PIPE.split(s)
        if parts and not parts[0].strip():
            parts = parts[1:]
        if parts and not parts[-1].strip():
            parts = parts[:-1]
        cells = [c.strip().strip("`").strip() for c in parts]
        if "Status" in cells and "Date" in cells:
            cols = (cells.index("Spec ID"), cells.index("Status")) if "Spec ID" in cells else None
            width = len(cells)
            continue
        if cols is None or not s.strip("|-: "):
            continue
        if len(cells) != width:
            rows.append((None, f"unreadable row with {len(cells)} cells, header has {width}: {s[:60]} "
                               "— escape a literal pipe as \\| so the order check can read the row"))
            continue
        sid, status = cells[cols[0]], cells[cols[1]].lower()
        if sid:
            rows.append((sid, status))
        elif status in RESULT_STATUSES:        # a result nobody can tie to an approval
            rows.append((None, f"a '{status}' row with an empty Spec ID: {s[:60]} — every result "
                               "row names the specification it belongs to"))
    return rows

def ledger_order_violations():
    """Messages for result rows without a prior approval, and for approvals added after a result."""
    out, base = [], os.environ.get("APPEND_ONLY_BASE", "").strip()
    texts = []
    staged = git_blob(f":{SPEC_LEDGER}")
    if staged is not None:
        texts.append(("staged", staged))
    wt_path = os.path.join(ROOT, SPEC_LEDGER)
    if os.path.isfile(wt_path):
        texts.append(("working tree", open(wt_path, "rb").read()))
    committed = {}
    for ref in ["HEAD"] + ([base] if base else []):
        blob = git_blob(f"{ref}:{SPEC_LEDGER}")
        if blob is not None:
            committed[ref] = _ledger_rows(blob.decode("utf-8", "replace"))
    for where, raw in texts:
        rows = _ledger_rows(raw.decode("utf-8", "replace"))
        approved, resulted, kept = set(), set(), set()
        for sid, status in rows:
            if sid is None:                    # unreadable row, or a result row with no Spec ID
                out.append(f"{SPEC_LEDGER} ({where}): {status}")
                continue
            if status == "approved":
                if sid in resulted:
                    out.append(f"{SPEC_LEDGER} ({where}): Spec ID {sid} gets an 'approved' row after "
                               "its result row — a changed specification takes a new Spec ID")
                approved.add(sid)
            elif status in RESULT_STATUSES:
                if sid not in approved:
                    out.append(f"{SPEC_LEDGER} ({where}): Spec ID {sid} has a '{status}' row with no "
                               "earlier 'approved' row — every specification is approved before it runs")
                if status == "cleared" and sid not in kept:
                    out.append(f"{SPEC_LEDGER} ({where}): Spec ID {sid} has a 'cleared' row with no "
                               "earlier 'kept' row — only a kept result is cleared for disclosure")
                if status == "kept":
                    kept.add(sid)
                resulted.add(sid)
        n_now = {}
        for sid, status in rows:
            if status == "approved":
                n_now[sid] = n_now.get(sid, 0) + 1
        for ref, old in committed.items():
            had_result = {sid for sid, st in old if st in RESULT_STATUSES}
            n_then = {}
            for sid, st in old:
                if st == "approved":
                    n_then[sid] = n_then.get(sid, 0) + 1
            for sid in sorted(had_result):
                if n_now.get(sid, 0) > n_then.get(sid, 0):
                    out.append(f"{SPEC_LEDGER} ({where}): an 'approved' row was added for Spec ID {sid}, "
                               f"whose result row is already committed (as of {ref}) — an approval "
                               "cannot be added after the run")
    return sorted(set(out))

def tracked():
    # -z: without it git quotes a non-ASCII path ("paper/\352...tex"), and every
    # name check below would read the quote characters as part of the name.
    r = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, text=True, encoding="utf-8")
    return [f for f in r.stdout.split("\0") if f]

def main():
    files = tracked()
    if not files:
        print("check-repo-hygiene: no tracked files (not a git repo?)", file=sys.stderr); return 2
    errs, warns = [], []

    # 1. root clutter — files AND top-level directories (ROOT_ALLOW_DIRS was
    #    previously dead code; the audit caught that no directory check ran)
    top_dirs = {f.split("/",1)[0] for f in files if "/" in f}
    for d in sorted(top_dirs - ROOT_ALLOW_DIRS):
        errs.append(f"{d}/: unexpected top-level directory — add to ROOT_ALLOW_DIRS with a reason, or relocate")
    for f in files:
        if "/" in f: continue
        if f not in ROOT_ALLOW:
            errs.append(f"{f}: unexpected file at repo root — move it into a directory, "
                        f"or add it to ROOT_ALLOW in this script with a reason")

    # 2. draft / scratch / duplicate naming anywhere
    NUMBERED_STAGE = re.compile(r'^\d+[-_]')   # 01_explore.R, 02_clean.R — pipeline stages, not drafts
    tracked_set = set(files)
    for f in files:
        base = os.path.basename(f)
        if NUMBERED_STAGE.match(base):
            continue
        # explorations/ is the sandbox BY DESIGN — its own protocol permits
        # versioned and dated filenames there (exploration-folder-protocol.md).
        if f.startswith("explorations/"):
            continue
        # sibling-required numbered-duplicate check
        m2 = re.match(r'^(.*) \d+(\.[a-z0-9]+)$', base, re.I)
        if m2:
            sib = os.path.join(os.path.dirname(f), m2.group(1) + m2.group(2))
            if sib in tracked_set:
                errs.append(f"{f}: numbered duplicate of {sib} — an accidental copy")
                continue
        bundled = any(f.startswith(f".claude/skills/{s}/") for s in BUNDLED_SKILLS)
        for pat, why in DRAFT_PATTERNS:
            if pat is None: continue
            if re.search(pat, base):
                (warns if bundled else errs).append(
                    f"{f}: {why}" + (" (bundled personal skill: the name is its source's)" if bundled else ""))
                break

    # 2b. synced personal-skill copies hold no machine path or private artifact link
    for f in files:
        if not any(f.startswith(f".claude/skills/{s}/") for s in BUNDLED_SKILLS):
            continue
        try:
            with open(os.path.join(ROOT, f), "rb") as fh:
                data = fh.read()
        except OSError:
            continue
        if b"\0" in data:
            continue
        for n, line in enumerate(data.decode("utf-8", errors="replace").splitlines(), 1):
            m = LEAK.search(line)
            if m:
                errs.append(f"{f}:{n}: machine path or private link ({m.group(0)}) in a synced "
                            f"skill copy — add a repo-only edit in scripts/sync-personal-skills.py")
                break

    # 3. archive directories must carry a README explaining what is in them and why
    for d in ARCHIVE_DIRS:
        full = os.path.join(ROOT, d)
        if not os.path.isdir(full): continue
        has_content = any(x for x in os.listdir(full) if not x.startswith("."))
        has_readme = any(os.path.exists(os.path.join(full, n))
                         for n in ("README.md", "readme.md", "README.txt"))
        if has_content and not has_readme:
            errs.append(f"{d}/: holds work but has no README — an archive nobody can interpret "
                        f"is indistinguishable from abandoned clutter")

    # 4. stray build artifacts that should be gitignored
    ART = re.compile(r'\.(aux|log|out|synctex\.gz|fls|fdb_latexmk|toc|nav|snm|vrb|bbl|blg|pyc|Rcheck)$')
    for f in files:
        if ART.search(f) and not f.startswith("master_supporting_docs/"):
            errs.append(f"{f}: build artifact is tracked — add it to .gitignore")

    # 5. append-only records keep every committed entry
    rewrite_ok = os.environ.get("ALLOW_LOG_REWRITE") == "1"
    for msg in append_only_violations():
        (warns if rewrite_ok else errs).append(msg + (" [ALLOW_LOG_REWRITE=1: allowed]" if rewrite_ok else ""))
    # 5b. the spec ledger's approval-before-run order (no override: a redaction never needs it)
    errs.extend(ledger_order_violations())

    # 6. advisory: very large tracked files
    for f in files:
        p = os.path.join(ROOT, f)
        try: sz = os.path.getsize(p)
        except OSError: continue
        if sz > 5_000_000 and not f.endswith(".html"):
            warns.append(f"{f}: {sz//1_000_000} MB tracked — consider Git LFS or a data mirror")

    print(f"check-repo-hygiene: {len(files)} tracked files")
    if errs:
        print(f"\n{len(errs)} HYGIENE VIOLATION(S):")
        for e in errs: print(f"  {e}")
    if warns:
        print(f"\n{len(warns)} advisory:")
        for w in warns: print(f"  {w}")
    if not errs:
        print("\nStructure is clean: no root clutter, no draft-named files, no stray artifacts, archives documented.")
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main())
