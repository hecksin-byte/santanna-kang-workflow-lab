// Template for ego-browser (ego lite): save the body text of open-access articles for a style
// baseline. Copy this file into a new folder for the run, fill OUT and ITEMS, then run
//   ego-browser nodejs < <copy>.mjs
// Output: one paragraph per line, headings as "## <heading>", which style_metrics.py reads.
// Tables, figures, math (replaced by "X"), reference lists and footnotes are removed.
// Rules (corpus study 2026-12-01): only items whose OpenAlex oa_status makes them open access
// (institutional access opens paywalled pages too); an automatic "just a moment" or ScienceDirect
// "are you a robot" check is waited for passively (no clicks, up to 20 s); any page that still shows
// a verification, CAPTCHA or access screen is skipped, never worked around. Pause between pages.
// Known: Wiley /doi/full/ and OUP pages work; University of Chicago Press needs /doi/full/<doi>;
// SAGE, Brill, MIT Press, APA and Econometrica pages gave no body text; AEA PDFs refuse scripts.
const fs = await import("node:fs/promises");
const OUT = "/absolute/path/to/baseline/txt"; // fill in an absolute path, forward slashes
const ITEMS = [
  // { id: "short_name", url: "https://doi.org/10.xxxx/xxxxx", title: "article title for the page check" },
];
const PAUSE_MS = 4000;
await fs.mkdir(OUT, { recursive: true });
const task = await taskSpace("journal style baseline");
const page = task.page("p1");
const results = [];
const log = async (o) => results.push(o);
const items = ITEMS.map((x) => ({ ...x, kind: "html", out_txt: `${OUT}/${x.id}.txt` }));
for (const it of items) {
  const base = { id: it.id, doi: it.doi, kind: it.kind, url: it.url };
  try {
    {
      await page.goto(it.url, { timeout: 60000 });
      // An automatic "just a moment" or ScienceDirect "are you a robot" check may clear by itself: wait passively (no clicks) up to 20 s.
      for (let w = 0; w < 6; w++) {
        await page.waitForTimeout(3500);
        const g = await page.evaluate(() => { const h = ((document.title || "") + " " + (document.body ? document.body.innerText.slice(0, 600) : "")).toLowerCase();
          return !document.body || ["just a moment", "잠시만 기다리십시오", "checking your browser", "are you a robot"].some((x) => h.includes(x)); });
        if (!g) break;
      }
      const r = await page.evaluate((wantTitle) => {
        if (!document.body) return { gate: "no_body" };
        const head = (document.title + " " + document.body.innerText.slice(0, 1500)).toLowerCase();
        const gate = ["just a moment", "verify you are human", "are you a robot", "captcha", "잠시만 기다리십시오",
          "checking your browser", "access denied", "unusual traffic"].find((g) => head.includes(g));
        if (gate) return { gate };
        // the DOI must lead to this article (OpenAlex sometimes maps a DOI to issue front or back matter)
        const words = (s) => new Set((s || "").toLowerCase().replace(/[^a-z0-9 ]/g, " ").split(/\s+/).filter((w) => w.length > 3));
        const want = words(wantTitle), got = words(document.title + " " + (document.querySelector("h1") || {}).textContent);
        const hit = [...want].filter((w) => got.has(w)).length;
        if (want.size >= 3 && hit / want.size < 0.4) return { gate: "title_mismatch", title: document.title.slice(0, 120) };
        const sel = ["section.article-section__full", "div.article__body", "div#body", "div.c-article-body", "div.hlFld-Fulltext",
          "div.widget-items[data-widgetname='ArticleFulltext']", "section#bodymatter", "div.article-body", "div#htmlArticle", "section[aria-label='Article content']", "div.jig-ncbiinpagenav"];
        let el = null, used = null;
        for (const s of sel) { const e = document.querySelector(s); if (e && e.innerText.length > 5000) { el = e; used = s; break; } }
        if (!el) { // generic: smallest element holding 80% of long-paragraph text
          const ps = [...document.querySelectorAll("p")].filter((p) => p.innerText.length > 80);
          const total = ps.reduce((n, p) => n + p.innerText.length, 0);
          const acc = new Map();
          for (const p of ps) for (let a = p.parentElement; a && a !== document.body; a = a.parentElement) acc.set(a, (acc.get(a) || 0) + p.innerText.length);
          let best = null;
          for (const [a, n] of acc) if (n >= 0.8 * total && (!best || a.innerText.length < best.innerText.length)) best = a;
          el = best; used = "generic";
        }
        if (!el) return { len: 0 };
        const c = el.cloneNode(true);
        c.querySelectorAll("table, figure, .table-wrap, .fig, .figure, script, style, nav, aside, button, noscript, " +
          ".ref-list, .references, section.bibliography, #references, .article-section__references, .c-article-references, " +
          "[data-title='References'], .footnotes, .fn-group, .article-section__footnotes, section.footnotes, .Footnotes")
          .forEach((n) => n.remove());
        c.querySelectorAll("math, mjx-container, .MathJax, .MathJax_Preview, .MathJax_Display, .math, .formula, .disp-formula, " +
          ".inline-formula, .mathjax-tex, script[type^='math'], .display-formula, .inline-equation")
          .forEach((n) => n.replaceWith(document.createTextNode(" X ")));
        const blocks = [...c.querySelectorAll("h1,h2,h3,h4,h5,p,li,blockquote,div.u-margin-s-bottom,div.para,div[role='paragraph']")];
        const set = new Set(blocks);
        const lines = [];
        for (const b of blocks) {
          let nested = false;
          for (let a = b.parentElement; a && a !== c; a = a.parentElement) if (set.has(a)) { nested = true; break; }
          if (nested) continue;
          const t = b.textContent.replace(/\s+/g, " ").trim();
          if (!t) continue;
          lines.push(/^H[1-5]$/.test(b.tagName) ? "## " + t : t);
        }
        let text = lines.join("\n");
        if (text.length < 5000) text = c.textContent.replace(/[ \t]+/g, " ");
        return { len: text.length, text, used, title: document.title.slice(0, 120), finalUrl: location.href };
      }, it.title || "");
      if (r.gate === "title_mismatch") await log({ ...base, status: "title_mismatch", page_title: r.title });
      else if (r.gate) await log({ ...base, status: "blocked", gate: r.gate });
      else if (!r.len || r.len < 6000) await log({ ...base, status: "short", chars: r.len || 0, used: r.used });
      else {
        await fs.writeFile(it.out_txt, r.text, "utf8");
        await log({ ...base, status: "ok", chars: r.len, used: r.used, final_url: r.finalUrl, page_title: r.title });
      }
    }
  } catch (e) {
    await log({ ...base, status: "error", error: String(e).slice(0, 200) });
  }
  await new Promise((res) => setTimeout(res, PAUSE_MS));
}
console.log({ taskSpaceId: task.spaceId });
console.log(JSON.stringify(results, null, 1));
// Close the space in a separate, last script: await (await taskSpace(<id>)).finish({ keep: [] });
