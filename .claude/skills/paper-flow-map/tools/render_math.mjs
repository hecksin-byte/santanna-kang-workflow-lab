// Pre-render every formula in a flow-map page with KaTeX (no client-side math).
// Usage: node render_math.mjs <flow-map.html> <files_map.json>
// Formulas are written as <div class="eq" data-tex="TeX">fallback</div><!--/eq--> (block)
// or <span class="m" data-tex="TeX">fallback</span><!--/m--> (inline); data-tex is HTML-escaped TeX.
// The inner HTML is replaced on every run, so the page can be rebuilt any number of times.
// Also links katex/katex.min.css in <head> and adds the CSS and fonts to files_map.json for publishing.
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const kdir = join(dirname(fileURLToPath(import.meta.url)), "..", "assets", "katex");
const katex = createRequire(import.meta.url)(join(kdir, "katex.min.js"));
const [pagePath, mapPath] = process.argv.slice(2);
let page = readFileSync(pagePath, "utf8");

const unesc = (s) => s.replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
// Each formula ends with an end marker (<!--/eq--> or <!--/m-->) because KaTeX output nests many spans.
let n = 0;
const pat = /<(div|span) class="(eq|m)" data-tex="([^"]*)">[\s\S]*?<\/\1><!--\/\2-->/g;
page = page.replace(pat, (m, tag, cls, tex) => {
  n++;
  const out = katex.renderToString(unesc(tex), { throwOnError: true, output: "html", strict: "ignore" });
  return `<${tag} class="${cls}" data-tex="${tex}">${out}</${tag}><!--/${cls}-->`;
});

const link = '<link rel="stylesheet" href="katex/katex.min.css">';
if (!page.includes(link)) page = page.replace("<style>", `${link}\n<style>`); // pages have no </head>; put it before the first <style>
writeFileSync(pagePath, page);

const fmap = JSON.parse(readFileSync(mapPath, "utf8"));
const posix = (p) => p.replace(/\\/g, "/");
fmap["katex/katex.min.css"] = { from: posix(join(kdir, "katex.min.css")), contentType: "text/css" };
for (const f of readdirSync(join(kdir, "fonts"))) {
  fmap[`katex/fonts/${f}`] = { from: posix(join(kdir, "fonts", f)), contentType: "font/woff2" };
}
writeFileSync(mapPath, JSON.stringify(fmap, null, 1));
console.log(`rendered ${n} formulas; files_map.json: ${Object.keys(fmap).length} files`);
