# Style metrics for a manuscript, compared with the human journal corpus shipped in ../baselines.
#
# usage:
#   python -I style_metrics.py <manuscript.tex|.md|.txt> [--journal J] [--field F] [--before <older version>]
#                              [--candidates] [--words] [--structure] [--baseline <dir or files>]
#
# - .tex input: comments, math, tables, figures, equations and references are removed before
#   counting; \cite commands are counted for citation density, then removed. .md headings and
#   .txt files with "## " headings keep their section structure.
# - --journal / --field: descriptive band (p25, median, p75) from ../baselines/journal_baselines.tsv
#   or field_baselines.tsv. A journal marked "provisional" (n < 25) is shown with its field band.
# - Every metric is also compared with the pooled human tails (../baselines/tell_thresholds.tsv):
#   "tail" means beyond p95 (below p05 for length metrics); rare patterns need a raw count >= 3.
#   Tails are reasons to read passages, never evidence of AI authorship: 38.8% of the 868 human
#   articles had at least one tail (13 checks).
# - --before: before/after changes for the anti-flattening audit.
# - --candidates: lines with ", -ing" clauses, copula avoidance or throat-clearing. Read each in context.
# - --words: watch-list word rates; --structure: section and introduction regex matches (opt-in; precision not validated).
# Built from the humanwrite corpus study of 2026-12-01 (see ../baselines/README.md).
import argparse
import csv
import re
import statistics as st
import unicodedata
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
BASE = Path(__file__).resolve().parent.parent / "baselines"

IRREG = ("known|shown|given|taken|made|found|done|seen|written|drawn|chosen|held|set|put|built|"
         "brought|thought|led|left|kept|paid|sold|told|run|grown|driven|understood|begun|spent|"
         "won|sent|met|cut|hit|shut|split|spread|bound|caught|felt|heard|hidden|laid|lost|meant|"
         "proven|read|said|sought|shaken|struck|taught|thrown|undertaken|withdrawn|forgone|overcome")
PATTERNS = {
    "we/our/us": (r"\b(?:we|our|us)\b", re.I),
    "I/my": (r"\b(?:I|my)\b", 0),
    "passive": (r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?(?:\w+ed|" + IRREG + r")\b", re.I),
    "hedge": (r"\b(?:may|might|could|suggests?|likely|appears?|possibly|perhaps|seems?)\b", re.I),
    "ing_clause": (r",\s+(?:highlighting|underscoring|emphasizing|emphasising|reflecting|suggesting|indicating|"
                   r"demonstrating|showcasing|ensuring|making|leading|resulting|contributing|allowing|"
                   r"enabling|providing|revealing|signaling|signalling|illustrating|thereby|underlining|"
                   r"fostering|paving|shedding|offering|creating|reinforcing|marking)\b", re.I),
    "ing_any": (r",\s+(?!including\b|according\b|following\b|using\b|controlling\b|holding\b|assuming\b|"
                r"depending\b|beginning\b|starting\b|excluding\b|regarding\b|during\b|something\b|nothing\b|"
                r"everything\b|anything\b|being\b|bring\b|thing\b|spring\b|string\b|king\b|morning\b|evening\b|"
                r"wing\b|ring\b|sing\b|ceiling\b|building\b|funding\b|training\b|pricing\b|meaning\b|setting\b|"
                r"spending\b|lending\b|farming\b|fishing\b|housing\b|schooling\b|earning\b|earnings\b|savings\b)"
                r"[a-z]+ing\b", re.I),
    "copula_avoid": (r"\b(?:serves? as|serving as|stands? as|functions? as|acts? as a|plays? an? (?:key|crucial|pivotal|vital|"
                     r"central|critical|significant|important|major) role)\b", re.I),
    "llm_words": (r"\b(?:delves?|delving|underscores?|underscoring|showcas\w*|pivotal|intricate\w*|tapestry|"
                  r"meticulous\w*|realm|fostering|nuanced|multifaceted|groundbreaking|noteworthy|commendable|"
                  r"seamless\w*|invaluable|interplay|garner\w*|bolster\w*|elucidat\w*|unveil\w*|harness\w*)\b", re.I),
    "common_words": (r"\b(?:crucial|notably|comprehensive|robust\w*|potential\w*|landscape|leverag\w*|"
                     r"significant\w*|novel|insights?|valuable|key)\b", re.I),
    "throat_clear": (r"\b(?:it is (?:important|worth|crucial|essential|interesting) (?:to note|noting|to mention|to emphasi[sz]e|to highlight)|"
                     r"it should be (?:noted|emphasi[sz]ed|stressed|pointed out)|needless to say|it is noteworthy)\b", re.I),
    "not_only": (r"\bnot only\b", re.I),
    "comma_not": (r",\s+not\s+(?!only\b|least\b|necessarily\b|significantly\b|statistically\b|just\b|all\b|surprisingly\b|"
                  r"to\b|in\b|as\b|be\b|have\b|been\b|because\b|the\b)\w+", re.I),
    "not_but": (r"\bnot\b[^.;:]{1,40}?,?\s+but\b", re.I),
    "rather_than": (r"\brather than\b", re.I),
    "colon": (r":", 0),
    "semicolon": (r";", 0),
    "dash": (r"[—–]|\s-{2,3}\s", 0),
    "parenthesis": (r"\(", 0),
    "citation": (r"\((?:e\.g\.,?\s+|see\s+|cf\.\s+)?[A-Z][A-Za-z'’\-]+(?:\s+(?:et al\.|and|&)\s*[A-Z]?[A-Za-z'’\-]*)?,?\s+(?:19|20)\d{2}[a-z]?"
                 r"|[A-Z][A-Za-z'’\-]+(?:\s+(?:et al\.|and|&)\s+[A-Z][A-Za-z'’\-]+)?\s+\((?:19|20)\d{2}[a-z]?\)|\[\d+(?:[,–-]\s*\d+)*\]|\\cite", 0),
}
CANDIDATES = ("ing_clause", "copula_avoid", "throat_clear")
CONNECTIVES = re.compile(r"(?:However|Moreover|Furthermore|Additionally|In addition|Thus|Therefore|Hence|Importantly|Notably|"
                         r"Overall|Consequently|Indeed|In particular|Specifically|Finally|Accordingly|Nevertheless|Nonetheless)\b")
MOREOVER = re.compile(r"(?:Moreover|Furthermore|Additionally|Importantly|Notably|Overall)\b")
WATCH = ["delve", "underscore", "showcase", "pivotal", "intricate", "tapestry", "meticulous", "realm", "fostering",
         "nuanced", "multifaceted", "interplay", "bolster", "elucidate", "unveil", "harness", "garner", "noteworthy",
         "invaluable", "seamless", "crucial", "notably", "comprehensive", "robust", "potential", "landscape",
         "leverage", "novel", "insights", "valuable", "moreover", "furthermore", "additionally", "however",
         "thus", "therefore", "importantly", "overall", "align", "enhance", "facilitate", "utilize", "highlight",
         "emphasize", "notable", "vital", "essential", "key", "critical", "shed light", "pave the way", "in the context of"]
BACK = re.compile(r"^(?:\d+[.)]?\s*|[IVX]+\.\s*|[A-Z]\.\s*)?(?:references|bibliography|literature cited|acknowledg|appendi|"
                  r"online appendi|supplementa|notes|endnotes|footnotes|funding|conflicts? of interest|competing interest|"
                  r"declaration|data availability|availability of data|author contributions?|disclosure|ethic|"
                  r"credit authorship|abbreviations|about the authors?|supporting information|biograph|author information|open research|peer review)", re.I)
JUNK = re.compile(r"^(?:## )?(?:similar content being viewed by others|explore related subjects|rights and permissions|about this article|"
                  r"share this article|cite this article|additional information|change history|download references|reprints and permissions|"
                  r"publisher'?s note|profiles|associated content|recommended articles|cited by|related articles|article metrics|"
                  r"view (?:pdf|full text)|figures? & tables?|login options|contributor information|associated data|citation for published version)", re.I)
FRONT = re.compile(r"^(?:abstract|summary|highlights|keywords|key words|jel|graphical abstract|plain language)", re.I)
SECTION_TYPES = [
    ("introduction", r"introduc|^motivation|^overview"),
    ("literature", r"literature|related (?:work|research|studies)|previous (?:studies|research)|prior (?:studies|research)"),
    ("background", r"background|institution|context|setting|policy|program|history|study area|the case"),
    ("theory", r"model|theor|framework|conceptual|hypothes"),
    ("data", r"data|sample|survey|variables|descriptive"),
    ("method", r"method|empirical (?:strategy|approach|specification|model|framework)|identification|estimation|econometric|research design|experimental design|design"),
    ("results", r"result|finding|estimates|evidence|effects? of|impact"),
    ("robustness", r"robust|sensitivity|heterogene|mechanism|extension|additional analys|placebo|falsification"),
    ("discussion", r"discussion|implication|interpretation|limitation"),
    ("conclusion", r"conclu|summary|final remarks|concluding"),
]
CONTRIB = re.compile(r"\b(?:(?:we|this (?:paper|article|study|note)|our (?:paper|study|analysis|article)) (?:also )?(?:contributes?|adds?|extends?|complements?|builds? on)\b|"
                     r"(?:main|key|primary|first|second|third|our) contributions?\b|contributes? to (?:the|this|several|three|two|a) (?:\w+ )?literatures?|"
                     r"(?:is|are) the first (?:paper|study|article|to)|to (?:the best of )?our knowledge)", re.I)
RESULT = re.compile(r"\b(?:we (?:find|show|document|estimate that|observe)|(?:our|the) (?:main |key |central )?(?:results?|findings?|estimates?|analysis) "
                    r"(?:show|shows|indicate|indicates|suggest|suggests|reveal|reveals|imply|implies|confirm|confirms)|results (?:show|indicate|suggest|reveal))\b", re.I)
ROADMAP = re.compile(r"\b(?:the (?:remainder|rest) of (?:the|this) (?:paper|article|study)|(?:this|the) (?:paper|article) (?:is|proceeds as) (?:organi[sz]ed|structured)|"
                     r"section [2-9IV]+ (?:describes|presents|discusses|introduces|outlines|reviews|provides))", re.I)


def strip_tex(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = t.split(r"\begin{document}", 1)[-1]
    t = re.split(r"\\begin\{thebibliography\}|\\bibliography\{|\\printbibliography", t)[0]
    for env in ("equation", "align", "gather", "multline", "table", "figure", "tabular", "tabularx",
                "longtable", "verbatim", "lstlisting", "displaymath", "eqnarray", "abstract"):
        t = re.sub(r"\\begin\{%s\*?\}.*?\\end\{%s\*?\}" % (env, env), " ", t, flags=re.S)
    t = re.sub(r"\$\$.*?\$\$|\\\[.*?\\\]|\\\(.*?\\\)|\$[^$]*\$", " X ", t, flags=re.S)
    t = re.sub(r"\\(?:cite\w*)\*?(?:\[[^\]]*\])*\{[^}]*\}", r" \\cite ", t)
    t = re.sub(r"\\(?:ref|eqref|label|autoref|cref)\*?(?:\[[^\]]*\])*\{[^}]*\}", "", t)
    t = re.sub(r"\\(?:textit|textbf|emph|texttt|textsc|mbox|text)\{([^}]*)\}", r"\1", t)
    t = re.sub(r"\\(?:sub)*section\*?\{([^}]*)\}", r"\n\n## \1\n\n", t)
    t = re.sub(r"\\(?!cite\b)[A-Za-z]+\*?(?:\[[^\]]*\])?", " ", t)
    t = re.sub(r"[{}~]", " ", t)
    # paragraphs: blank lines separate them in LaTeX; join wrapped lines
    paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n|(?=\n## )", t)]
    return "\n".join(p for p in paras if p)


def load(path):
    t = unicodedata.normalize("NFKC", Path(path).read_text(encoding="utf-8", errors="ignore"))  # fi/fl ligatures in PDFs
    if path.lower().endswith(".tex"):
        return strip_tex(t)
    global PARAGRAPHS_KNOWN
    PARAGRAPHS_KNOWN = True
    if path.lower().endswith(".md"):
        # a heading keeps its own block even when the paragraph follows on the next line
        t = re.sub(r"^#{1,6}[ \t]+(.*)$", lambda m: "\n\n## " + m.group(1).strip() + "\n\n", t, flags=re.M)
        return "\n".join(re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", t) if p.strip())
    return join_wrapped(t)


PARAGRAPHS_KNOWN = True


def join_wrapped(t):
    """Plain text. Corpus format (one paragraph per line) is kept. A hard-wrapped dump with blank
    lines between paragraphs is joined per paragraph. A hard-wrapped dump without blank lines has
    no paragraph boundaries: lines are joined per section and paragraph metrics are switched off."""
    global PARAGRAPHS_KNOWN
    lines = t.splitlines()
    body_lines = [l for l in lines if l.strip() and not l.startswith("## ")]
    if not body_lines:
        return t
    wpl = st.median(len(l.split()) for l in body_lines)
    blank_breaks = len(re.findall(r"\n[ \t]*\n", t))
    if wpl >= 15 and blank_breaks < 3:
        return t  # already one paragraph per line
    out, cur = [], []
    def flush():
        if cur:
            out.append(" ".join(x.strip() for x in cur)); cur.clear()
    for l in lines:
        if l.startswith("## "):
            flush(); out.append(l.strip())
        elif not l.strip():
            if blank_breaks >= 3:
                flush()
        else:
            cur.append(l)
    flush()
    if blank_breaks < 3:
        PARAGRAPHS_KNOWN = False
    return "\n".join(out)


def body(text):
    """Corpus format -> list of (heading, [paragraphs]) for the body: front and back matter removed."""
    lines, related = [], False
    for l in (l.strip() for l in text.splitlines()):
        if not l:
            continue
        low = l.lower()
        if low.startswith("## similar content being viewed by others") and len(lines) <= 20:
            related = True; continue  # Springer/Nature block of other articles' titles near the top
        if related:
            if low.startswith("## explore related subjects"):
                related = False
            continue
        if JUNK.match(l) and len(lines) > 20:
            break  # publisher page furniture after the article (Springer, Nature, Atypon)
        lines.append(l)
    secs, head, cur = [], None, []
    for l in lines:
        if l.startswith("## "):
            secs.append((head, cur)); head, cur = l[3:].strip(), []
        else:
            cur.append(l)
    secs.append((head, cur))
    secs = [(h, ps) for h, ps in secs if ps or h]
    # front: drop abstract/keyword sections; for PDF-like texts drop untitled text before an introduction heading
    out, seen_body = [], False
    heads = [h or "" for h, _ in secs]
    intro_i = next((i for i, h in enumerate(heads) if re.search(r"introduc", h, re.I)), None)
    for i, (h, ps) in enumerate(secs):
        if h and FRONT.match(h):
            done = sum(len(p.split()) for _, pp in out for p in pp)
            if done == 0 or (done < 200 and not re.match(r"summary", h, re.I)):
                continue  # abstract, keywords or an opening summary; a closing "Summary" section stays
        if intro_i is not None and i < intro_i and not seen_body:
            continue
        if h and BACK.match(h) and seen_body:
            # a numbered body section later on means this is a table "Note" or similar, not back matter
            later = any(re.match(r"(?:\d+(?:\.\d+)*\.?|[IVX]+\.)\s", x) and not BACK.match(x) for x in heads[i + 1:])
            if later or re.match(r"notes?$", h.strip(), re.I) and later:
                continue
            if sum(len(p.split()) for _, pp in out for p in pp) > 1500:
                break
            continue
        seen_body = True
        out.append((h, ps))
    return out


def sentences(text):
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\b(?:e\.g|i\.e|et al|cf|vs|Fig|Figs|Eq|Eqs|No|Dr|Mr|Ms|Inc|Ltd|Co|Jr|St|approx|resp|ca)\.", lambda m: m.group(0).replace(".", "§"), text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z(“\"])", text)
    return [p.replace("§", ".") for p in parts if len(p.split()) >= 4]


def classify(h):
    h = re.sub(r"^(?:\d+(?:\.\d+)*\.?|[IVX]+\.|[A-H]\.)\s+", "", (h or "").strip()).lower()
    for name, pat in SECTION_TYPES:
        if re.search(pat, h):
            return name
    return "other"


def metrics(raw, structured=True):
    secs = body(raw) if structured else [(None, [l for l in raw.splitlines() if l.strip()])]
    paras = [p for _, ps in secs for p in ps if len(p.split()) >= 8]
    text = "\n".join(paras)
    words = max(len(text.split()), 1)
    sents = sentences(text)
    sl = [len(s.split()) for s in sents] or [0]
    m = {"words": words, "sentences": len(sents), "sent_mean": st.mean(sl), "sent_median": st.median(sl),
         "sent_sd": st.pstdev(sl), "sent_cv": st.pstdev(sl) / st.mean(sl) if st.mean(sl) else 0,
         "long>35_pct": 100 * sum(x > 35 for x in sl) / len(sl), "short<12_pct": 100 * sum(x < 12 for x in sl) / len(sl)}
    for k, (p, fl) in PATTERNS.items():
        m[k] = 1000 * len(re.findall(p, text, fl)) / words
    pw = [len(p.split()) for p in paras] or [0]
    psent = [len(sentences(p)) for p in paras] or [0]
    m["num_tokens_pct"] = 100 * len(re.findall(r"(?<![\w.,])\d{1,3}(?![\w.,%])", text)) / words
    m["para_words_median"] = st.median(pw)
    m["para_1_2_sent_pct"] = 100 * sum(1 <= x <= 2 for x in psent) / len(psent)
    m["connective_open_pct"] = 100 * sum(bool(CONNECTIVES.match(s)) for s in sents) / max(len(sents), 1)
    m["moreover_type_open_pct"] = 100 * sum(bool(MOREOVER.match(s)) for s in sents) / max(len(sents), 1)
    m["it_is_open_pct"] = 100 * sum(bool(re.match(r"It (?:is|was) ", s)) for s in sents) / max(len(sents), 1)
    m["this_open_pct"] = 100 * sum(bool(re.match(r"(?:This|These) ", s)) for s in sents) / max(len(sents), 1)
    m["we_open_pct"] = 100 * sum(bool(re.match(r"We ", s)) for s in sents) / max(len(sents), 1)
    # structure
    heads = [h for h, _ in secs if h]
    types = [classify(h) for h in heads if not re.match(r"^\d+\.\d", h)]
    m["n_sections"] = len(types)
    first_ps = secs[0][1] if secs else []
    intro_ps = first_ps if (secs and (secs[0][0] is None or classify(secs[0][0]) == "introduction")) else []
    intro = " ".join(p for p in intro_ps if len(p.split()) >= 8)
    iw = len(intro.split())
    m["intro_words"] = iw
    m["intro_share_pct"] = 100 * iw / words
    isents = sentences(intro)
    def pos(rx):
        for i, s in enumerate(isents):
            if rx.search(s):
                return round(i / max(len(isents) - 1, 1), 3)
        return None
    m["contrib_pos"] = pos(CONTRIB)
    m["result_pos"] = pos(RESULT)
    m["roadmap"] = 1.0 if ROADMAP.search(intro) else 0.0
    m["section_types"] = "|".join(types)
    return m


def watch_rates(raw, structured=True):
    secs = body(raw) if structured else [(None, raw.splitlines())]
    text = " ".join(p for _, ps in secs for p in ps).lower()
    words = max(len(text.split()), 1)
    out = {}
    for w in WATCH:
        stem = re.escape(w)
        rx = r"\b" + stem + (r"\w*" if " " not in w else "") + r"\b"
        out[w] = 10000 * len(re.findall(rx, text)) / words
    return out


NUMERIC = ["sent_mean", "sent_median", "sent_sd", "sent_cv", "long>35_pct", "short<12_pct"] + list(PATTERNS) + [
    "num_tokens_pct", "para_words_median", "para_1_2_sent_pct", "connective_open_pct", "moreover_type_open_pct", "it_is_open_pct", "this_open_pct", "we_open_pct", "n_sections",
    "intro_words", "intro_share_pct"]


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    k = (len(xs) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def read_tsv(path):
    return list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))


ZERO_INFLATED = {"comma_not", "throat_clear", "copula_avoid", "not_only", "not_but", "rather_than", "ing_clause", "llm_words"}
LOW_SIDE = {"sent_mean", "long>35_pct"}
TAIL_CHECKS = {"ing_clause", "copula_avoid", "throat_clear", "moreover_type_open_pct", "connective_open_pct", "not_only", "not_but",
               "comma_not", "rather_than", "short<12_pct", "para_1_2_sent_pct", "sent_mean", "long>35_pct"}  # the 13 checks measured on the corpus
REPORT = ["sent_mean", "sent_cv", "long>35_pct", "short<12_pct", "passive", "we/our/us", "hedge", "ing_clause", "copula_avoid",
          "throat_clear", "not_only", "comma_not", "not_but", "rather_than", "colon", "semicolon", "dash", "citation",
          "connective_open_pct", "moreover_type_open_pct", "para_words_median", "para_1_2_sent_pct"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manuscript")
    ap.add_argument("--journal", help="journal abbreviation in baselines/journal_baselines.tsv")
    ap.add_argument("--field", help="field group in baselines/field_baselines.tsv (ALL, agfood, envres, energy, climate, rural, dev, applied, top5, general, behav)")
    ap.add_argument("--before", help="earlier version of the same text: print before/after changes (anti-flattening audit)")
    ap.add_argument("--baseline", nargs="*", default=[], help="plain-text articles instead of the shipped summary baselines")
    ap.add_argument("--candidates", action="store_true")
    ap.add_argument("--words", action="store_true")
    ap.add_argument("--structure", action="store_true")
    a = ap.parse_args()

    raw = load(a.manuscript)
    structured = "## " in raw
    man = metrics(raw, structured)
    para_known = PARAGRAPHS_KNOWN
    if not para_known:
        man["para_words_median"] = man["para_1_2_sent_pct"] = None
    print(f"manuscript: {a.manuscript} ({man['words']} words, {man['sentences']} sentences)")
    if not para_known:
        print("paragraph boundaries unknown (hard-wrapped text without blank lines): paragraph metrics are skipped")
    tails = {r["metric"]: r for r in read_tsv(BASE / "tell_thresholds.tsv")}
    jband, fband, parts = {}, {}, []
    if a.journal:
        rows = [r for r in read_tsv(BASE / "journal_baselines.tsv") if r["unit"] == a.journal]
        jband = {r["metric"]: r for r in rows}
        parts.append(f"journal {a.journal} (n={rows[0]['n']}, n_html={rows[0]['n_html']})" if rows else f"no journal band for {a.journal!r}")
    if a.field:
        rows = [r for r in read_tsv(BASE / "field_baselines.tsv") if r["unit"] == a.field]
        fband = {r["metric"]: r for r in rows}
        parts.append(f"field {a.field} (n={rows[0]['n']}, {rows[0]['journals']} journals weighted equally)" if rows else f"no field {a.field!r}")
    band = {}
    for k in set(jband) | set(fband):
        jr = jband.get(k)
        band[k] = jr if jr and jr["status"] == "primary" else (fband.get(k) or jr)
        if band[k] is not None:
            band[k] = {**band[k], "src": "J" if band[k] is jr else "F"}
    label = "; ".join(parts) + ("  [J = journal band (n >= 25), F = field band, used when the journal row is provisional or missing]" if parts else "")
    if a.baseline:
        files = []
        for b in a.baseline:
            p = Path(b)
            files += sorted(p.glob("*.txt")) if p.is_dir() else [p]
        base = [metrics(load(str(f)), True) for f in files]
        label = f"{len(base)} supplied articles"
        band = {k: {"p25": pct([b[k] for b in base], .25), "median": pct([b[k] for b in base], .5), "p75": pct([b[k] for b in base], .75), "src": "S"}
                for k in REPORT if all(b.get(k) is not None for b in base)}
    print(f"descriptive band: {label or 'none (pass --journal or --field)'}")
    print("p25-p75 is context only. 'tail' marks values beyond the pooled human p95 (p05 for length metrics);")
    print("for rare patterns a tail needs a raw count of at least 3. A tail is a reason to read passages, never evidence of AI use.\n")
    print(f"{'metric':22} {'value':>8} {'count':>6} {'p25':>7} {'median':>7} {'p75':>7} {'pool p05':>8} {'pool p95':>8}  note")
    n_tail = 0
    for k in REPORT:
        v = man.get(k)
        if v is None:
            continue
        b = band.get(k) or {}
        t = tails.get(k, {})
        cnt = round(v * man["words"] / 1000) if k in PATTERNS else ""
        note = ""
        if t and k in TAIL_CHECKS:
            if k in LOW_SIDE and v < float(t["p05"]):
                note = "tail (low)"
            elif k not in LOW_SIDE and v > float(t["p95"]) and (k not in ZERO_INFLATED or (cnt or 0) >= 3):
                note = "tail (high)"
        n_tail += bool(note)
        f = lambda x: f"{float(x):7.2f}" if x not in (None, "") else "      -"
        print(f"{k:22} {v:8.2f} {str(cnt):>6} {f(b.get('p25'))} {f(b.get('median'))} {f(b.get('p75'))} {f(t.get('p05')):>8} {f(t.get('p95')):>8}  {b.get('src', ' ')} {note}")
    print(f"\nchecks in a tail: {n_tail}. With these exact rules, 38.8% of the 868 human articles had at least one tail, 13.9% two or more, 4.5% three or more.")
    # rare-word cluster
    wr = read_tsv(BASE / "word_rates.tsv")
    rare = [w["word"] for w in wr if w["class"].startswith("rare")]
    rates = watch_rates(raw, structured)
    used = [w for w in rare if rates.get(w, 0) > 0]
    per10k = 10000 * len(used) / man["words"]
    flag = len(used) >= 3 and per10k > 2.31  # joint rule: 2.5% of the 868 human articles
    print(f"rare words (used by <5% of human articles): {len(used)} distinct ({per10k:.2f} per 10,000 words){': ' + ', '.join(used) if used else ''}"
          + ("  -> read these passages in context" if flag else ""))
    if a.before:
        old = load(a.before)
        bm = metrics(old, "## " in old)
        if not PARAGRAPHS_KNOWN or not para_known:
            bm["para_words_median"] = bm["para_1_2_sent_pct"] = man["para_words_median"] = man["para_1_2_sent_pct"] = None
        print("\nbefore -> after (anti-flattening audit; look at changed passages if a line says 'look'):")
        for k, floor in (("sent_mean", 22.88), ("long>35_pct", 11.44), ("sent_cv", 0.44), ("para_words_median", 82.0)):
            if bm.get(k) is None or man.get(k) is None:
                continue
            look = (k == "sent_mean" and bm[k] - man[k] >= 2.5) or (man[k] < bm[k] and man[k] < floor)  # 2.5 words is an editorial choice
            print(f"  {k:20} {bm[k]:8.2f} -> {man[k]:8.2f}  (pooled p10 {floor}){'  look' if look else ''}")
        if bm.get("para_1_2_sent_pct") is not None and man.get("para_1_2_sent_pct") is not None:
            look = man["para_1_2_sent_pct"] > bm["para_1_2_sent_pct"] and man["para_1_2_sent_pct"] > 39.29
            print(f"  {'para_1_2_sent_pct':20} {bm['para_1_2_sent_pct']:8.2f} -> {man['para_1_2_sent_pct']:8.2f}  (pooled p90 39.29){'  look' if look else ''}")
        print(f"  {'words':20} {bm['words']:8d} -> {man['words']:8d}")
    if a.structure:
        print("\nstructure (regex matches; in 722 human HTML articles the contribution pattern matched 38.0% and the result pattern 36.8%; read the introduction before calling anything absent):")
        print(f"  contribution sentence position in introduction: {man['contrib_pos']}; main-result sentence: {man['result_pos']}; "
              f"roadmap paragraph: {man['roadmap']:.0f}; sections: {man['section_types']}")
    if a.words:
        print("\nwatch-list words per 10,000 words (see baselines/word_rates.tsv for human usage):")
        for w, v in rates.items():
            if v:
                print(f"  {w:20} {v:6.2f}")
    if a.candidates:
        print("\ncandidates (read in context; not violations):")
        for i, line in enumerate(raw.splitlines(), 1):
            for k in CANDIDATES:
                for mm in re.finditer(PATTERNS[k][0], line, PATTERNS[k][1]):
                    s = max(mm.start() - 60, 0)
                    print(f"  line {i} [{k}] ...{line[s:mm.end() + 40].strip()}...")


if __name__ == "__main__":
    main()
