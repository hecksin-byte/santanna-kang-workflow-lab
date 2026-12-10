"""페이지의 코드 발췌가 실제 파일의 해당 행과 같은지, 빠진 스크립트가 없는지 대조한다.

사용: python verify_excerpts.py <spec.json> <flow-map.html>
spec의 scan(glob 목록)에 걸리는 파일이 페이지에 없으면 '빠짐'으로 보고한다.
"""
import html
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
root = Path(spec["root"])
page = Path(sys.argv[2]).read_text(encoding="utf-8")
ok, bad, on_page = 0, 0, set()
for body in re.findall(r'<article class="run(?: tool)?" id="r[^"]+">(.*?)</article>', page, re.S):
    m = re.search(r'data-src="code/([^"]+)"', body)
    if not m:
        bad += 1
        print("전체 코드 없음:", body[:80])
        continue
    rel = m.group(1)
    on_page.add(rel)
    lines = (root / rel).read_bytes().decode("utf-8-sig").splitlines()
    for a, b, code in re.findall(r'<p class="part">(\d+)–(\d+)행[^<]*</p>\s*<pre>(.*?)</pre>', body, re.S):
        if html.unescape(code) == "\n".join(lines[int(a) - 1:int(b)]):
            ok += 1
        else:
            bad += 1
            print("불일치:", rel, a, b)
disk = {p.relative_to(root).as_posix() for g in spec.get("scan", []) for p in root.glob(g) if p.is_file()}
missing = sorted(disk - on_page)
print(f"발췌 일치 {ok}, 불일치·누락 {bad}; 페이지 스크립트 {len(on_page)}, scan 파일 {len(disk)}, 빠짐 {missing}")
sys.exit(1 if bad or missing else 0)
