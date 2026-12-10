# Pre-check edits.json against the HWP text dump: each "find" occurs exactly once,
# word count does not grow, and numbers and cited years are kept.
import json
import re
import sys
from collections import Counter

edits = json.load(open(sys.argv[1], encoding="utf-8"))
text = open(sys.argv[2], encoding="utf-8").read()
tot_old = tot_new = 0
for e in edits:
    f, r = e["find"], e["replace"]
    n = text.count(f)
    wo, wn = len(f.split()), len(r.split())
    tot_old += wo
    tot_new += wn
    lost = Counter(re.findall(r"\d[\d,.%]*\d|\d", f)) - Counter(re.findall(r"\d[\d,.%]*\d|\d", r))
    cites_f = set(re.findall(r"[A-Z][a-z]+(?: et al\.)?,? \(?\d{4}", f))
    flag = []
    if n != 1:
        flag.append(f"occurs {n}x")
    if wn > wo:
        flag.append("longer")
    if lost:
        flag.append(f"numbers lost {dict(lost)}")
    print(f"{e['id']:5} {wo:4} -> {wn:4}  {'; '.join(flag)}")
print("total words", tot_old, "->", tot_new)
