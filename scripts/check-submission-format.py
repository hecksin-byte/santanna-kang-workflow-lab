#!/usr/bin/env python3
"""Pre-submission requirements check for a LaTeX manuscript (lab decision 2026-12-14).

Measures what journals check at the desk before anyone reads the argument: main-text words
under the journal's counting rule, tables and figures in the main text, abstract words,
keywords and JEL codes, and -- only when the journal requires anonymised review -- identity
leaks. It reads no profile itself: pass the limits from the journal's owner-approved profile
in .claude/references/journal-profiles.md, or, until one exists, from the dated facts in
.claude/references/field-journal-requirements.md. It judges nothing beyond the numbers and
patterns below, and it is separate from /submission-disclosures and /replication-package.

Counts come from the LaTeX source, so they are approximate. Where the journal counts with its
own tool (JAERE: the AEA PDF Word Counter; AEPP: double-spaced pages), that tool decides.

Components you can combine with --count (comma-separated):
  text       body text of the main part (after the abstract, before the appendix and references)
  footnotes  footnotes of the main part
  abstract   the abstract environment
  references the bibliography (from the .bbl next to the main file, or a thebibliography block)
  exhibits   text inside table and figure environments of the main part (captions, notes, cells)

Example (AJAE: at most 10,000 words incl. footnotes, 12 tables and figures, anonymised):
  python3 scripts/check-submission-format.py paper/main.tex --max-words 10000 \
      --count text,footnotes --max-exhibits 12 --max-abstract 250 --max-keywords 10 --anonymous

Exit 0: every limit given is met and no leak was found. Exit 1: a limit is exceeded or a leak
was found. Exit 2: the input could not be read. --self-test runs a planted-defect test and exits
0 only if the check catches a word-count breach and an identity leak.
"""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

EXHIBIT_ENVS = ("table", "table*", "figure", "figure*", "sidewaystable", "sidewaysfigure", "longtable")
TEXT_COMMANDS = ("textit", "textbf", "emph", "textsc", "texttt", "underline", "mbox", "text",
                 "section", "subsection", "subsubsection", "paragraph", "caption", "item")
DROP_WITH_ARG = ("cite", "citet", "citep", "citeauthor", "citeyear", "ref", "eqref", "label",
                 "autoref", "cref", "Cref", "pageref", "url", "includegraphics", "input",
                 "include", "bibliographystyle", "bibliography", "vspace", "hspace",
                 "usepackage", "documentclass", "setlength", "newcommand", "renewcommand", "bibitem")


def read_tex(path, seen=None):
    """Read a .tex file and inline \\input and \\include files, without comments."""
    seen = seen if seen is not None else set()
    path = path.resolve()
    if path in seen:
        return ""
    seen.add(path)
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"(?<!\\)%.*", "", raw)

    def inline(m):
        name = m.group(2)
        child = (path.parent / name)
        if child.suffix != ".tex":
            child = child.with_suffix(".tex")
        return read_tex(child, seen) if child.exists() else ""

    return re.sub(r"\\(input|include)\{([^}]+)\}", inline, raw)


def braced(s, start):
    """Return (content, end) of the brace group opening at s[start] == '{'."""
    depth = 0
    for i in range(start, len(s)):
        if s[i] == "{" and (i == 0 or s[i - 1] != "\\"):
            depth += 1
        elif s[i] == "}" and s[i - 1] != "\\":
            depth -= 1
            if depth == 0:
                return s[start + 1:i], i + 1
    return s[start + 1:], len(s)


def pull_command(s, name):
    """Remove every \\name{...} from s; return (s without them, list of contents)."""
    out, found, i = [], [], 0
    pat = re.compile(r"\\" + re.escape(name) + r"\s*(\[[^\]]*\])?\s*\{")
    while True:
        m = pat.search(s, i)
        if not m:
            out.append(s[i:])
            break
        out.append(s[i:m.start()])
        content, end = braced(s, m.end() - 1)
        found.append(content)
        i = end
    return "".join(out), found


def pull_envs(s, names):
    """Remove the environments in names from s; return (s without them, list of bodies)."""
    found = []
    for name in names:
        pat = re.compile(r"\\begin\{" + re.escape(name) + r"\}(.*?)\\end\{" + re.escape(name) + r"\}", re.S)
        found += pat.findall(s)
        s = pat.sub(" ", s)
    return s, found


def words(s):
    """Approximate word count of LaTeX text: math removed, commands reduced to their text."""
    s = re.sub(r"\$\$.*?\$\$|\$[^$]*\$|\\\[.*?\\\]|\\\(.*?\\\)", " ", s, flags=re.S)
    s, _ = pull_envs(s, ("equation", "equation*", "align", "align*", "gather", "gather*", "eqnarray"))
    for name in DROP_WITH_ARG:
        s, _ = pull_command(s, name)
    s = re.sub(r"\\(begin|end)\{[^}]*\}(\{[^}]*\}|\[[^\]]*\])*", " ", s)
    s = re.sub(r"\\(" + "|".join(TEXT_COMMANDS) + r")\*?", " ", s)
    s = re.sub(r"\\[A-Za-z@]+\*?", " ", s)
    s = re.sub(r"[{}\[\]&~\\]", " ", s)
    return len(re.findall(r"[A-Za-z0-9\u00C0-\uFFFF][A-Za-z0-9'\-\u00C0-\uFFFF]*", s))


def split_parts(tex):
    """Split a manuscript into preamble, main part, appendix and the inline bibliography."""
    m = re.search(r"\\begin\{document\}(.*?)(\\end\{document\}|$)", tex, re.S)
    body = m.group(1) if m else tex
    preamble = tex[:m.start()] if m else ""
    bib_inline = ""
    bm = re.search(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", body, re.S)
    if bm:
        bib_inline = bm.group(0)
        body = body[:bm.start()] + body[bm.end():]
    cut = re.search(r"\\appendix\b|\\begin\{appendices\}|\\bibliography\{|\\printbibliography", body)
    main = body[:cut.start()] if cut else body
    appendix = body[cut.start():] if cut else ""
    return preamble, main, appendix, bib_inline


def measure(main_path):
    tex = read_tex(main_path)
    preamble, main, appendix, bib_inline = split_parts(tex)
    title_bits = []
    for name in ("title", "date"):
        main, _ = pull_command(main, name)
    for name in ("author", "thanks"):
        main, got = pull_command(main, name)
        title_bits += got
    main, abstracts = pull_envs(main, ("abstract",))
    main, exhibits = pull_envs(main, EXHIBIT_ENVS)
    exhibits = [re.sub(r"^\s*\[[^\]]*\]", "", e) for e in exhibits]
    main, footnotes = pull_command(main, "footnote")
    main = re.sub(r"^.*(?:\\keywords|Key\s*words?\s*[:.]|JEL).*$", " ", main, flags=re.M | re.I)
    keywords_line = re.search(r"(?:\\keywords\s*\{([^}]*)\}|Key\s*words?\s*[:.]\s*([^\n\\]*))", tex, re.I)
    jel_line = re.search(r"JEL[^:\n]*[:.]?[}\s]*((?:[A-Z]\d{1,2}[,;\s]*)+)", tex)
    bbl = main_path.with_suffix(".bbl")
    refs_text = bbl.read_text(encoding="utf-8", errors="replace") if bbl.exists() else bib_inline
    keywords = []
    if keywords_line:
        kw = keywords_line.group(1) or keywords_line.group(2) or ""
        keywords = [k for k in re.split(r"[,;]|\\and", kw) if k.strip()]
    return {
        "tex": tex, "preamble": preamble, "main": main, "appendix": appendix,
        "title_bits": title_bits, "abstracts": abstracts,
        "counts": {
            "text": words(main),
            "footnotes": sum(words(f) for f in footnotes),
            "abstract": sum(words(a) for a in abstracts),
            "references": words(refs_text) if refs_text else None,
            "exhibits": sum(words(e) for e in exhibits),
        },
        "n_exhibits": len(exhibits),
        "n_footnotes": len(footnotes),
        "keywords": keywords,
        "jel": re.findall(r"[A-Z]\d{1,2}", jel_line.group(1)) if jel_line else [],
    }


def identity_leaks(m, pdf):
    """Patterns that identify an author in an anonymised manuscript."""
    leaks = []
    for bit in m["title_bits"]:
        text = re.sub(r"\\[A-Za-z]+|[{}]", " ", bit).strip()
        if text and not re.search(r"anonym|blind|\\today|^\s*$", bit, re.I):
            leaks.append(f"\\author or \\thanks holds text: {text[:60]!r}")
    body = m["main"] + m["appendix"]
    for pat, why in ((r"\\section\*?\{\s*Acknowledg", "an acknowledgments section"),
                     (r"\\begin\{acknowledg", "an acknowledgments environment"),
                     (r"\b(?:we|I) (?:thank|are grateful|gratefully acknowledge)\b", "a thank-you sentence"),
                     (r"\b(?:funded|supported) by\b|\bgrant (?:no\.|number)", "a funding sentence"),
                     (r"github\.com/[A-Za-z0-9\-]+|osf\.io/[a-z0-9]+|dataverse\.[a-z.]+/[^\s}]+", "a repository link that may name the author"),
                     (r"[A-Za-z]:\\\\?Users\\|/Users/[^/\s]+/|/home/[^/\s]+/", "a local path with a user name"),
                     (r"\b(?:our|my) (?:previous|earlier|companion) (?:paper|work|study)\b", "a self-reference")):
        hit = re.search(pat, body, re.I)
        if hit:
            leaks.append(f"{why}: {hit.group(0)[:60]!r}")
    if pdf:
        try:
            info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, timeout=30).stdout
            author = re.search(r"^Author:\s*(.+)$", info, re.M)
            if author and author.group(1).strip():
                leaks.append(f"PDF metadata Author field: {author.group(1).strip()[:60]!r}")
        except (OSError, subprocess.SubprocessError):
            print("note: pdfinfo not available; PDF metadata not checked")
    return leaks


def report(m, args):
    c = m["counts"]
    problems = []
    print("Component word counts (approximate, from the LaTeX source):")
    for k in ("text", "footnotes", "abstract", "references", "exhibits"):
        v = c[k]
        print(f"  {k:<11} {'not counted (no .bbl or thebibliography found)' if v is None else v}")
    print(f"  tables and figures in the main part: {m['n_exhibits']}")
    if args.max_words is not None:
        parts = [p.strip() for p in args.count.split(",") if p.strip()]
        unknown = [p for p in parts if p not in c]
        if unknown:
            print(f"error: unknown --count component(s): {', '.join(unknown)}")
            return 2
        missing = [p for p in parts if c[p] is None]
        total = sum(c[p] for p in parts if c[p] is not None)
        line = f"Counted words ({' + '.join(parts)}): {total} of at most {args.max_words}"
        print(line + (f"  [incomplete: {', '.join(missing)} not counted]" if missing else ""))
        if total > args.max_words:
            problems.append(f"word limit exceeded by {total - args.max_words}")
    if args.max_exhibits is not None and m["n_exhibits"] > args.max_exhibits:
        problems.append(f"{m['n_exhibits']} tables and figures in the main part, at most {args.max_exhibits}")
    if args.max_abstract is not None:
        if not m["abstracts"]:
            problems.append("no abstract environment found")
        elif c["abstract"] > args.max_abstract:
            problems.append(f"abstract has {c['abstract']} words, at most {args.max_abstract}")
    print(f"Keywords found: {len(m['keywords'])}; JEL codes found: {', '.join(m['jel']) or 'none'}")
    if args.max_keywords is not None and len(m["keywords"]) > args.max_keywords:
        problems.append(f"{len(m['keywords'])} keywords, at most {args.max_keywords}")
    if args.require_jel and not m["jel"]:
        problems.append("no JEL codes found")
    if args.anonymous:
        leaks = identity_leaks(m, args.pdf)
        print(f"Anonymity scan: {len(leaks)} possible leak(s)")
        problems += [f"possible identity leak — {x}" for x in leaks]
    print("Where the journal counts with its own tool (JAERE: AEA PDF Word Counter; AEPP: pages), that tool decides.")
    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("\nAll limits given are met.")
    return 0


def self_test():
    """Planted-defect test: a word-count breach and an identity leak must both be caught."""
    doc = (r"\documentclass{article}\begin{document}\title{A Paper}\author{Jane Doe}\maketitle"
           r"\begin{abstract}Short abstract here.\end{abstract}"
           r"Main text has exactly twelve words in this sentence, counted by us.\footnote{Two words.}"
           r"\section*{Acknowledgments} We thank our colleagues."
           r"\begin{table}\caption{One table}\end{table}\end{document}")
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "planted.tex"
        p.write_text(doc, encoding="utf-8")
        m = measure(p)
        args = argparse.Namespace(max_words=5, count="text,footnotes", max_exhibits=0, max_abstract=None,
                                  max_keywords=None, require_jel=False, anonymous=True, pdf=None)
        print("--- planted manuscript ---")
        status = report(m, args)
        leaks = identity_leaks(m, None)
    caught_words = m["counts"]["text"] + m["counts"]["footnotes"] > 5
    caught_leak = any("author or" in x for x in leaks) and any("acknowledgments" in x for x in leaks)
    caught_exhibit = m["n_exhibits"] == 1
    ok = status == 1 and caught_words and caught_leak and caught_exhibit
    print(f"\nself-test: word breach {'caught' if caught_words else 'MISSED'}, "
          f"identity leak {'caught' if caught_leak else 'MISSED'}, "
          f"exhibit count {'caught' if caught_exhibit else 'MISSED'}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("manuscript", nargs="?", help="main .tex file")
    ap.add_argument("--max-words", type=int)
    ap.add_argument("--count", default="text,footnotes", help="components counted toward --max-words")
    ap.add_argument("--max-exhibits", type=int)
    ap.add_argument("--max-abstract", type=int)
    ap.add_argument("--max-keywords", type=int)
    ap.add_argument("--require-jel", action="store_true")
    ap.add_argument("--anonymous", action="store_true", help="scan for identity leaks")
    ap.add_argument("--pdf", type=Path, help="compiled PDF, for its metadata in --anonymous")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.manuscript:
        ap.error("give the main .tex file, or --self-test")
    path = Path(args.manuscript)
    if not path.exists() or path.suffix != ".tex":
        print(f"error: {path} is not an existing .tex file (LaTeX manuscripts only)")
        return 2
    return report(measure(path), args)


if __name__ == "__main__":
    sys.exit(main())
