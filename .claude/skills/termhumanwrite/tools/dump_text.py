# Dump the plain text of a .hwp copy (read-only use) to a UTF-16 text file.
import sys
from pyhwpx import Hwp

src, out = sys.argv[1], sys.argv[2]
hwp = Hwp(visible=False)
try:
    hwp.open(src)
    pages = hwp.PageCount
    hwp.save_as(out, "UNICODE")
    print("pages", pages)
finally:
    hwp.clear()
    hwp.quit()
