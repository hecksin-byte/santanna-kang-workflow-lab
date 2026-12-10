"""Embed manuscript text (e.g. paste-ready section drafts) into a flow-map page.

Usage: python -I embed_ms.py <flow-map.html>
Marker in the page: <details class="ms" data-md="ABSOLUTE PATH TO .md"></details><!--/ms-->
The body is the text between the first two lines that are exactly "---" (the whole file if there are none).
It is shown verbatim in <pre class="paste"> with a copy button, so it can be pasted into the manuscript.
The content is replaced on every run. Exits 1 if a file is missing.
"""
import datetime as dt
import html
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
page_path = Path(sys.argv[1])
page = page_path.read_text(encoding="utf-8")
pat = re.compile(r'<details class="ms" data-md="([^"]+)">.*?</details><!--/ms-->', re.S)
missing = []


def fill(m):
    src = Path(html.unescape(m.group(1)))
    if not src.is_file():
        missing.append(str(src))
        return m.group(0)
    lines = src.read_bytes().decode("utf-8-sig").splitlines()
    cuts = [i for i, ln in enumerate(lines) if ln.strip() == "---"]
    body = lines[cuts[0] + 1:cuts[1]] if len(cuts) >= 2 else lines
    text = "\n".join(body).strip("\n")
    mt = dt.datetime.fromtimestamp(src.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    return (f'<details class="ms" data-md="{m.group(1)}"><summary>원고 본문 보기 ({src.name}, {len(text):,}자)</summary>\n'
            f'<p class="ms-note">원본 <code>{html.escape(str(src))}</code> · 수정 {mt} · 파일 머리의 메모와 뒤쪽 변경 기록은 뺐습니다.'
            f' <button type="button" class="copy">본문 복사</button></p>\n'
            f'<pre class="paste">{html.escape(text, quote=False)}</pre></details><!--/ms-->')


page, n = pat.subn(fill, page)
page_path.write_text(page, encoding="utf-8", newline="\n")
print(f"embedded {n - len(missing)} manuscript blocks")
if missing:
    sys.exit("missing: " + "; ".join(missing))
