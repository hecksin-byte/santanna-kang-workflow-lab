# List open-access research articles of one journal from OpenAlex (pre-ChatGPT years by default),
# in random order, with the OA status and version needed to judge eligibility.
#
# usage: python -I openalex_oa.py <ISSN> [--years 2015-2021] [--n 60] [--seed 1] [--crossref] [--out list.tsv]
#
# Facts from the 2026-12-01 corpus study:
# - OpenAlex needs an API key in practice: the free key-less budget is shared per IP address and
#   was exhausted that day. Put the key in the environment variable OPENALEX_API_KEY.
# - publication_year can be a working-paper year: several "2018-2019" items were 2022-2025 journal
#   articles. --crossref adds the earliest Crossref publication year; keep only rows inside --years.
# - A page that opens is not evidence of open access when the PC has institutional access. Judge
#   OA from oa_status: gold/hybrid/bronze/diamond = the publisher's page; green = a repository copy
#   only, and only publishedVersion or acceptedVersion (submittedVersion is pre-review text).
import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("issn")
ap.add_argument("--years", default="2015-2021")
ap.add_argument("--n", type=int, default=60)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--crossref", action="store_true")
ap.add_argument("--out")
a = ap.parse_args()
UA = {"User-Agent": "style-baseline/0.2"}
SKIP = ("editorial", "erratum", "corrigendum", "comment", "reply", "rejoinder", "viewpoint", "book review", "introduction to the special",
        "obituary", "retraction", "correction", "cover and", "front matter", "back matter", "issue information", "presidential address")

params = {"filter": f"primary_location.source.issn:{a.issn},is_oa:true,publication_year:{a.years},type:article",
          "sample": min(a.n, 200), "seed": a.seed, "per_page": min(a.n, 200),
          "select": "id,publication_year,doi,title,open_access,best_oa_location"}
key = os.environ.get("OPENALEX_API_KEY")
if key:
    params["api_key"] = key
try:
    data = json.load(urllib.request.urlopen(urllib.request.Request(
        "https://api.openalex.org/works?" + urllib.parse.urlencode(params), headers=UA), timeout=60))
except urllib.error.HTTPError as e:
    sys.exit(f"OpenAlex HTTP {e.code}" + (": set OPENALEX_API_KEY (the key-less daily budget is shared per IP)" if e.code == 429 else ""))
lo, hi = (int(x) for x in a.years.split("-"))
rows = []
for w in data.get("results", []):
    title = " ".join((w.get("title") or "").split()).replace("\t", " ")
    if not title or any(s in title.lower() for s in SKIP):
        continue
    loc = w.get("best_oa_location") or {}
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    cr = ""
    if a.crossref and doi:
        try:
            m = json.load(urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works/" + doi, headers=UA), timeout=60))["message"]
            ys = [m[k]["date-parts"][0][0] for k in ("published-online", "published-print", "issued") if m.get(k, {}).get("date-parts", [[None]])[0][0]]
            cr = min(ys) if ys else ""
        except Exception:
            cr = "?"
        time.sleep(0.5)
        if isinstance(cr, int) and not lo <= cr <= hi:
            continue
    rows.append((w["publication_year"], cr, doi, w["open_access"].get("oa_status", ""), loc.get("version") or "",
                 loc.get("license") or "", loc.get("landing_page_url") or "", loc.get("pdf_url") or "", title))
head = "year\tcrossref_year\tdoi\toa_status\tversion\tlicense\toa_url\tpdf_url\ttitle"
print(head)
for r in rows:
    print(*r, sep="\t")
if a.out:
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(head + "\n")
        fh.writelines("\t".join(map(str, r)) + "\n" for r in rows)
print(f"{len(rows)} articles", file=sys.stderr)
