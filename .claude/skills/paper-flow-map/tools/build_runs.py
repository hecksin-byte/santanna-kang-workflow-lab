"""Rebuild the run-log section (<section id="runs">) of a flow-map page from the actual code files.

Usage: python -I build_runs.py <spec.json> <flow-map.html>
spec = {"root": code base folder, "scan": [globs relative to root, ...], "entries": [entry, ...]}
entry = id, file (path relative to root), did, why, io, run, sec, extra ([[label, html], ...]),
        excerpt ([function name | [first line, last line, label], ...]), lang (default: from extension),
        kind ("tool" for support code that is not economic analysis, e.g. copying files or writing
        manuscript text; the entry gets a "작업 보조 코드" badge. Default: analysis code, no badge).
Function names are found in Python (ast), R (name <- function, brace matching) and Stata
(program define ... end). R brace matching also counts braces inside strings and comments; if a
range looks wrong, give [first line, last line] instead.
Writes files_map.json (the code/ files for the Artifact publish) next to the spec.
"""
import ast
import datetime as dt
import hashlib
import html
import json
import re
import sys
from pathlib import Path

LANG = {".py": "Python", ".r": "R", ".do": "Stata", ".ado": "Stata"}
sys.stdout.reconfigure(encoding="utf-8")


def read_lines(path):
    try:
        return path.read_bytes().decode("utf-8-sig").splitlines()
    except UnicodeDecodeError:
        sys.exit(f"UTF-8이 아닙니다: {path}. 전체 코드 보기가 깨지므로 먼저 사용자에게 알린다.")


def find_func(path, lines, name):
    suf = path.suffix.lower()
    if suf == ".py":
        for n in ast.parse("\n".join(lines)).body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == name:
                return n.lineno, n.end_lineno
    elif suf == ".r":
        pat = re.compile(rf"^\s*`?{re.escape(name)}`?\s*(<-|=)\s*function\b")
        for i, ln in enumerate(lines):
            m = pat.match(ln)
            if not m:
                continue
            # 인수 목록이 여러 줄에 걸칠 수 있으므로, 닫는 괄호가 있는 k행까지 읽은 뒤 본문 모양을 정한다.
            k, rest, paren, closed = i, "", 0, False
            for k in range(i, len(lines)):
                s = lines[k][m.end():] if k == i else lines[k]
                for c, ch in enumerate(s):
                    paren += (ch == "(") - (ch == ")")
                    if ch == ")" and paren == 0:
                        rest, closed = s[c + 1:].split("#")[0].strip(), True
                        break
                if closed:
                    break
            nxt = lines[k + 1].lstrip() if k + 1 < len(lines) else ""
            if not rest.startswith("{") and not (not rest and nxt.startswith("{")):
                return i + 1, (k + 2 if not rest and nxt else k + 1)  # 본문이 한 식인 함수
            depth = 0
            for j in range(i, len(lines)):
                depth += lines[j].count("{") - lines[j].count("}")
                if depth <= 0 and "{" in "".join(lines[i:j + 1]):
                    return i + 1, j + 1
    elif suf in (".do", ".ado"):
        pat = re.compile(rf"^\s*(cap(ture)?\s+)?program\s+(define\s+)?{re.escape(name)}\b")
        for i, ln in enumerate(lines):
            if pat.match(ln):
                for j in range(i + 1, len(lines)):
                    if re.match(r"^\s*end\s*$", lines[j]):
                        return i + 1, j + 1
    sys.exit(f"함수를 찾지 못했습니다: {path.name} {name}")


def entry(root, e):
    path = root / e["file"]
    lines = read_lines(path)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    mt = dt.datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    parts = []
    for p in e["excerpt"]:
        a, b = find_func(path, lines, p) if isinstance(p, str) else p[:2]
        parts.append((a, b, p + "()" if isinstance(p, str) else (p[2] if len(p) > 2 else "")))
    kv = [("한 일", e["did"]), ("이유", e["why"]), ("입력 → 출력", e["io"])]
    if e.get("run"):
        kv.append(("실행 명령", f"<code>{html.escape(e['run'], quote=False)}</code>"))
    kv += [tuple(x) for x in e.get("extra", [])]
    kv += [("쓰인 절", e["sec"]), ("파일 판", f"{len(lines)}줄 · 수정 {mt} · SHA-256 <code>{sha}</code>")]
    dl = "\n".join(f"      <dt>{k}</dt><dd>{v}</dd>" for k, v in kv)
    label = " · ".join(f"{lbl + ' ' if lbl else ''}{a}–{b}행" for a, b, lbl in parts)
    pres = "\n".join(f'<p class="part">{a}–{b}행{" · " + lbl if lbl else ""}</p>\n'
                     f'<pre>{html.escape(chr(10).join(lines[a - 1:b]), quote=False)}</pre>' for a, b, lbl in parts)
    lang = e.get("lang") or LANG.get(path.suffix.lower(), path.suffix)
    badge = (' <span class="kind-tool" title="경제학 분석 코드가 아닙니다. 파일 복사, 원고 작성 같은 작업을 돕는 코드입니다.">'
             '작업 보조 코드 · 분석 아님</span>') if e.get("kind") == "tool" else ""
    return f'''  <article class="run{" tool" if badge else ""}" id="r{e["id"]}">
    <div class="run-head"><span class="file">{e["file"]}</span>{badge}<span class="lang">{lang}</span></div>
    <dl class="kv">
{dl}
    </dl>
    <details id="code-{e["id"]}"><summary>코드 발췌: {label}</summary>
{pres}
    </details>
    <details class="full" data-src="code/{e["file"]}"><summary>전체 코드 ({len(lines)}줄)</summary><pre>불러오는 중입니다.</pre></details>
  </article>'''


def main(spec_path, page_path):
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    root = Path(spec["root"])
    head = ('<section id="runs">\n'
            '  <div class="sec-head"><span class="eyebrow">4</span><h2>분석 기록</h2>'
            '<p class="muted">스크립트마다 한 항목을 둡니다. 코드는 디스크의 실제 파일에서 그대로 옮겼습니다. '
            '"코드 발췌"는 핵심 함수나 행 범위이고, "전체 코드"는 파일 전체입니다(행 번호 포함). '
            '"파일 판"의 SHA-256으로 같은 파일인지 대조할 수 있습니다. 실행 명령의 인자 형식은 코드에서 읽었습니다.</p></div>')
    sec = "\n".join([head] + [entry(root, e) for e in spec["entries"]] + ["</section>\n\n"])
    page = page_path.read_text(encoding="utf-8")
    i, j = page.index('<section id="runs">'), page.index('<section id="decisions">')
    page_path.write_text(page[:i] + sec + page[j:], encoding="utf-8", newline="\n")
    fmap = {f"code/{e['file']}": {"from": (root / e["file"]).as_posix(), "contentType": "text/plain"} for e in spec["entries"]}
    (spec_path.parent / "files_map.json").write_text(json.dumps(fmap, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"항목 {len(spec['entries'])}개, 발췌 {sum(len(e['excerpt']) for e in spec['entries'])}개, files_map.json 작성")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
