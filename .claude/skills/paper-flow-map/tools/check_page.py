"""Check a flow-map page: math leftovers and broken glyphs in prose, formula rendering, links, embeds.

Usage: python -I check_page.py <flow-map.html>
Outside code blocks, fails on LaTeX commands, $, ^{ _{, raw <sub>/<sup>, U+25A1 and U+FFFD.
Also fails when a formula is not KaTeX-rendered, a <div class="eq"> has no data-tex,
a manuscript block (details.ms) is empty, or an internal link has no target. Exit code 1 on any failure.
"""
import html
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
page = Path(sys.argv[1]).read_text(encoding="utf-8")
body = re.sub(r"<(style|script|pre|code)\b.*?</\1>", " ", page, flags=re.S)
text = html.unescape(re.sub(r"<[^>]+>", " ", body))
bs = chr(92)
found = {
    "LaTeX 명령": re.findall(re.escape(bs) + r"[a-zA-Z]+", text),
    "$": re.findall(r"\$", text),
    "^{ _{": re.findall(r"[\^_]\{", text),
    "□ U+25A1": re.findall("□", text),
    "� U+FFFD": re.findall("�", text),
    "KaTeX 밖 <sub>/<sup>": re.findall(r"<su[bp]>[^<]*</su[bp]>", body),
    "data-tex 없는 수식 상자": re.findall(r'<div class="eq">', page),
    "렌더링 안 된 수식": [m.group(1)[:40] for m in re.finditer(r'class="(?:eq|m)" data-tex="([^"]*)">(?!<span class="katex")', page)],
    "빈 원고 본문": [p for p, inner in re.findall(r'<details class="ms" data-md="([^"]+)">(.*?)</details>', page, flags=re.S)
                if '<pre class="paste">' not in inner],
}
if re.search(r'class="(?:eq|m)" data-tex=', page) and 'href="katex/katex.min.css"' not in page:
    found["KaTeX CSS 링크 없음"] = ["katex/katex.min.css"]
ids = set(re.findall(r'id="([^"]+)"', page))
found["링크 대상 없음"] = sorted({t for t in re.findall(r'href="#([^"]+)"', page) if t not in ids})
for k, v in found.items():
    print(f"{k}: {len(v)}", v[:5] if v else "")
print("수식:", len(re.findall(r'class="(?:eq|m)" data-tex=', page)), "· 원고 본문:", len(re.findall(r'<details class="ms"', page)))
sys.exit(1 if any(found.values()) else 0)
