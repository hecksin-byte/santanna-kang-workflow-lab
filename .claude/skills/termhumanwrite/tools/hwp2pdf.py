import sys
sys.stdout.reconfigure(encoding="utf-8")
from pyhwpx import Hwp

src, dst = sys.argv[1], sys.argv[2]
hwp = Hwp(new=True, visible=False)
hwp.open(src)
print("pdf", hwp.save_as(dst, "PDF"), "pages", hwp.PageCount)
hwp.quit()
