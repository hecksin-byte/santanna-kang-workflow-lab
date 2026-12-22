# First-pass scanner for AI-style tells in Korean prose.
# usage: python -I scan_ko.py <text_utf8.txt>
# Prints candidate hits by item with line numbers. Hits are candidates only:
# a reader (or the skill) must check each one in context and drop legitimate uses.
import re
import sys
from collections import Counter

ITEMS = {
    "01 A가 아니다, B다": [r"(단순한|단순히|그저|단지)\s[^.\n]{0,40}?(이|가)\s?(아니라|아닌|아닙니다|아니다)",
                         r"[가-힣]+(이|가) 아닙니다\.\s+[^.\n]{1,60}(입니다|습니다)\.",
                         r"[가-힣]+(이|가) 아니다\.\s+[^.\n]{1,60}다\.",
                         r"단순한 [^.\n]{1,20}(을|를) 넘어", r"것이 아니라 "],
    "02 본론 미루기": [r"핵심은[^.\n]{0,12}(이겁니다|이것입니다|다음과 같습니다|간단합니다)",
                    r"(결론부터|솔직히|단도직입적으로|한마디로) (말하면|말씀드리면|말해서|말하자면)",
                    r"(중요한|주목할) (건|것은|점은)", r"(먼저|우선) 한 가지", r"(필요한 것은|관건은|핵심은) [^.\n]{0,30}(이다|입니다)\."],
    "03 없고 없고 결과만": [r"[가-힣]+도 없고[^.\n]{0,30}도 없", r"[가-힣]+ 없이, [가-힣 ]{0,15} 없이"],
    "04 비밀인 척": [r"아무도 (모르는|말해주지|알려주지|말하지)", r"(대부분|많은 사람|많은 분)[^.\n]{0,12}(모르는|놓치는|간과)",
                  r"(숨겨진|숨은) (비밀|진실|함정)", r"잘 알려지지 않은"],
    "05 혼자 묻고 답하기": [r"[가-힣]{1,10}(은|는)\?\s", r"[가-힣]{1,12}(은|는)요\?",
                        r"(일까요|걸까요|뭘까요|무엇일까요|왜일까요)\?\s+[^.\n]{0,30}(입니다|이다|때문)"],
    "06 독자 반응 지정": [r"다시 (한 ?번 )?읽어 ?보", r"(곱씹어|되새겨) 보", r"(상상해|생각해) 보세요", r"(놀랍지 않|기억하세요|명심하세요)"],
    "07 이유 없는 과장": [r"모든 (것|게)(이|을)? ?(바뀌|달라|바꿉)", r"(게임 ?체인저|판도를 바꾸|판을 바꾸|새로운 시대)"],
    "08 짧은 말 쌓기": [r"(?:(?<=[.!?] )|^)(?:[가-힣][가-힣 ]{0,8}[다요죠]\. ){2,}[가-힣][가-힣 ]{0,8}[다요죠]\."],
    "09 셋으로 묶기": [r"[가-힣]{1,6}게, [가-힣]{1,6}게,? (그리고 |더 )?[가-힣]{1,6}게 "],
    "10 일상에서 안 쓰는 단어": [r"(지평을|여정|초석|청사진|견인하|견인했|톺아|방점을)"],
    "S 전환·범위 상승·결산": [r"[가-힣]+에서 [^.\n]{0,40}?(으로|로)(의)? ?(전환|이동|바뀌)", r"(을|를) 넘어 ", r"(이유다|이유입니다)\.",
                         r"결국 [^.\n]{0,30}(이어진다|이어집니다)", r"보다는 [^.\n]{0,20}가깝",
                         r"셈(이다|입니다)\."],
    "T 번역투": [r"에 있어(서)? ", r"(을|를) 통해", r"되어진", r"에 의해 [가-힣]+(된|되)",
               r"(에서의|으로부터의|에로의)", r"(은|는) (명확하다|분명하다|명확합니다|분명합니다)"],
    "H 겹친 헤지": [r"(할|될|볼) 수 있을 것으로 (보인다|보입니다|예상)", r"가능성이 있을 수 있"],
    "F 빈 수식어·겹침": [r"(다양한|효과적으로|성공적으로)", r"중요하고 핵심적인", r"역할과 기능"],
    "C 문두 접속어": [r"(?:(?<=[.!?] )|^)(또한|따라서|즉|나아가|이처럼|이는),? "],
    "P 쉼표(연결어미·접속부사 뒤)": [r"[가-힣](지만|고|며|면서|는데|므로|어서|아서),", r"(?:^|[.!?] )(그리고|그러나|그런데|그러므로|따라서|또한|하지만),"],
    "X 상투 마무리": [r"(결론적으로|요약하면|요약하자면)", r"(할 때입니다|할 때다|노력하겠습니다|기대된다|기대됩니다)\.",
                  r"(지속적인 관심|과제도 남아|한계도 존재)", r"도움이 될 (수 있|것)"],
    "A 초록 증가 어휘": [r"시사(한다|하며|하고|하는|하였|했|합니다)", r"확인되었다|확인되었으며|규명(하|했)", r"((구조적|실증적|제도적|통합적) |체계적 (?!문헌|고찰))"],
}
COMPILED = {k: [re.compile(p, re.M) for p in v] for k, v in ITEMS.items()}
# Paragraph-level rule from ko-ai-tells.md 4.4: more than three sentence-initial connectives
# in one paragraph (one line = one paragraph). Uses the C list only: KatFish human essays used
# "또", "그런데", "그리고" at line start far more often than the LLM essays did.
CLUSTER = "C4 한 문단 문두 접속어 4회 이상"
# Paragraph-level rule from ko-bunyeoktu rules row S3 (2026-12-16, user request): "을/를 가지다"
# is a normal dictionary use and common in human papers, so flag it only when it clusters
# (3 or more in one paragraph). Replaces the old single-use T pattern "(을|를) 가지고 있".
# "갖추다" (to equip) is a different verb and is excluded.
GAJIDA_CLUSTER = "T3 한 문단 '을/를 가지다' 3회 이상"
GAJIDA = re.compile(r"(을|를) (가[지진질졌져]|갖(?!추))")
ALL_ITEMS = list(ITEMS) + [CLUSTER, GAJIDA_CLUSTER]


def scan(text):
    """Return {item: sorted list of (line, context)}."""
    starts, pos = [], 0
    for ln in text.split("\n"):
        starts.append(pos)
        pos += len(ln) + 1

    def line_of(i):
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if starts[mid] <= i:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1

    out = {}
    for item, regs in COMPILED.items():
        # Two patterns of one item that hit the same phrase count once: same start, or a
        # partial overlap. A match inside a longer one stays separate (a second frame that a
        # two-sentence pattern happens to cover).
        spans = sorted({(m.start(), m.end()) for rg in regs for m in rg.finditer(text)},
                       key=lambda s: (s[0], -s[1]))
        kept = []
        for a, b in spans:
            if kept and (a == kept[-1][0] or a < kept[-1][1] < b):
                kept[-1][1] = max(kept[-1][1], b)
            else:
                kept.append([a, b])
        hits = []
        for a, b in kept:
            ctx = text[max(0, a - 30):b + 30].replace("\n", " ")
            hits.append((line_of(a), ctx))
        out[item] = hits
    out[CLUSTER] = []
    for i, ln in enumerate(text.split("\n"), 1):
        n = sum(len(rg.findall(ln)) for rg in COMPILED["C 문두 접속어"])
        if n >= 4:
            out[CLUSTER].append((i, f"{n} connectives: {ln[:50]}"))
    out[GAJIDA_CLUSTER] = []
    for i, ln in enumerate(text.split("\n"), 1):
        n = len(GAJIDA.findall(ln))
        if n >= 3:
            out[GAJIDA_CLUSTER].append((i, f"{n}x 을/를 가지다: {ln[:50]}"))
    return out


MD_BACKMATTER = re.compile(r"^(#+)\s*(참고\s?문헌|References|Bibliography|Works Cited|(생성형\s?)?AI\s?(활용|사용)\s?(고지|명시|밝힘))", re.I)


def strip_md_backmatter(text):
    """Blank Markdown sections headed 참고문헌/References or an AI-use disclosure, keeping line numbers."""
    out, level = [], None
    for ln in text.split("\n"):
        h = re.match(r"^(#+)\s", ln)
        if level and h and len(h.group(1)) <= level:
            level = None
        m = MD_BACKMATTER.match(ln)
        if m:
            level = len(m.group(1))
        out.append("" if level else ln)
    return "\n".join(out)


TEX_SKIP = re.compile(r"\\begin\{(equation|align|gather|multline|eqnarray|displaymath|table|figure|"
                      r"tabular|tabularx|longtable|thebibliography|verbatim|lstlisting)\*?\}")


def strip_tex(text):
    """Blank out non-prose lines of a LaTeX file (preamble, display math, tables,
    figures, bibliography, comments) and drop markup, keeping line numbers."""
    out, in_doc, skip_end = [], False, None
    for ln in text.split("\n"):
        s = ln.strip()
        if not in_doc:
            in_doc = s.startswith(r"\begin{document}")
            out.append("")
            continue
        if skip_end:
            if skip_end in s:
                skip_end = None
            out.append("")
            continue
        m = TEX_SKIP.search(s)
        if m or s.startswith(r"\["):
            end = r"\end{" + m.group(1) if m else r"\]"
            if end not in s:
                skip_end = end
            out.append("")
            continue
        t = re.sub(r"(?<!\\)%.*", "", ln)
        t = re.sub(r"\\\(.*?\\\)|\$[^$]*\$", "X", t)
        t = re.sub(r"\\(cite[tp]?|ref|eqref|label)\{[^}]*\}", "", t)
        t = re.sub(r"\\item\[([^\]]*)\]", r"\1", t)
        for _ in range(3):
            t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?\{([^{}]*)\}", r"\2", t)
        t = re.sub(r"\\[a-zA-Z]+\*?", "", t)
        t = t.replace("~", " ").replace("\\%", "%").replace("``", '"').replace("''", '"').replace("--", "–")
        out.append(t)
    return "\n".join(out)


def main(path):
    sys.stdout.reconfigure(encoding="utf-8")
    text = open(path, encoding="utf-8").read()
    if path.lower().endswith(".tex"):
        text = strip_tex(text)
        print("(.tex: scanned prose only; preamble, display math, tables, figures, bibliography and comments skipped)")
    elif path.lower().endswith(".md"):
        text = strip_md_backmatter(text)
        print("(.md: sections headed 참고문헌/References or an AI-use disclosure skipped)")
    print(f"hangul chars: {len(re.findall(r'[가-힣]', text))}")
    res = scan(text)
    for item, hits in res.items():
        if hits:
            print(f"\n## {item}: {len(hits)}")
            for ln, ctx in hits[:40]:
                print(f"  L{ln}: …{ctx}…")
            if len(hits) > 40:
                print(f"  (+{len(hits) - 40} more)")
    ends = re.findall(r"([가-힣]{2})[.!?](?=\s|$)", text)
    if ends:
        print(f"\nsentence endings (last 2 syllables): {Counter(ends).most_common(5)}")
    # Split per line first so a heading without a period is not glued to the next sentence,
    # and count only pieces that end like a sentence.
    sents = [s.strip() for ln in text.split("\n") for s in re.split(r"(?<=[.!?])\s+", ln)
             if re.search(r"[가-힣]", s) and re.search(r"[.!?][\"'”’)\]]*\s*$", s)]
    if len(sents) > 5:
        L = [len(s) for s in sents]
        mean = sum(L) / len(L)
        sd = (sum((x - mean) ** 2 for x in L) / len(L)) ** 0.5
        print(f"sentence length: n={len(L)} mean={mean:.1f} sd={sd:.1f}")
    han = max(len(re.findall(r"[가-힣]", text)), 1)
    print("\nsummary (hits, per 10k hangul):",
          ", ".join(f"{k.split()[0]}={len(v)} ({len(v) / han * 1e4:.1f})" for k, v in res.items() if v))


if __name__ == "__main__":
    main(sys.argv[1])
