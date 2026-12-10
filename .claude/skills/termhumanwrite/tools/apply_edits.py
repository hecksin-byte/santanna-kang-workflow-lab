# Apply text edits to a .hwp copy without touching formatting.
# usage: python apply_edits.py <in.hwp> <edits.json> <out.hwp>
# edits.json: [{"find": "...exact current text...", "replace": "...new text..."}, ...]
# Each edit: search the anchor (first 60 chars), extend the selection to the full length,
# check that the selected text equals "find" exactly, select it again (reading the selection
# clears it), delete it and type the new text.
import json
import sys
from pyhwpx import Hwp

src, edits_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
edits = json.load(open(edits_path, encoding="utf-8"))
hwp = Hwp(visible=False)


def select(find):
    hwp.MoveDocBegin()
    anchor = find[:60]
    if not hwp.find(anchor, direction="Forward"):
        return False
    for _ in range(len(find) - len(anchor)):
        hwp.MoveSelRight()
    return True


ok = 0
try:
    hwp.open(src)
    for k, e in enumerate(edits, 1):
        find, new = e["find"], e["replace"]
        if not select(find):
            print(f"[{k}] NOT FOUND: {find[:50]!r}")
            continue
        got = hwp.get_selected_text()
        if got != find:
            print(f"[{k}] MISMATCH: selected {got[:80]!r}")
            continue
        select(find)
        hwp.HAction.Run("Delete")
        hwp.insert_text(new)
        ok += 1
        print(f"[{k}] ok")
    pages = hwp.PageCount
    hwp.save_as(out)
    print(f"applied {ok}/{len(edits)}; pages {pages}")
finally:
    hwp.clear()
    hwp.quit()
