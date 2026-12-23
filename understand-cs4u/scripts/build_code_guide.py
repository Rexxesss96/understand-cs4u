#!/usr/bin/env python3
"""Build an HTML code guide from a JSON description of a project.

Usage:
    python3 build_code_guide.py guide.json path/to/project output.html

The JSON format is described in references/project-guide.md. Code
excerpts are copied from the real files, cut with start and end markers,
so the guide never shows code that is not in the project.
"""
import html
import json
import os
import sys

DEFAULT_LABELS = {
    "overview": "Overview",
    "reading_order": "Reading order",
    "lines": "lines",
    "step": "step",
    "of": "of",
    "start": "Start",
    "ignore": "you can ignore it",
}


def fail(msg):
    sys.exit(f"build_code_guide: {msg}")


def find(lines, marker, start):
    for i in range(start, len(lines)):
        if marker in lines[i]:
            return i
    return -1


def excerpt(root, path, parts):
    """Return (code, ranges) for a list of [start, end] markers."""
    full = os.path.join(root, path)
    try:
        with open(full, encoding="utf-8") as f:
            lines = f.read().split("\n")
    except OSError as e:
        fail(f"cannot read {full}: {e}")
    chunks, ranges, pos = [], [], 0
    for part in parts:
        start, end = (part + [None])[:2] if isinstance(part, list) else (part, None)
        i = find(lines, start, pos)
        if i < 0:
            fail(f"{path}: start marker not found after line {pos + 1}: {start!r}")
        if end is None:
            j = len(lines)
        else:
            j = find(lines, end, i + 1)
            if j < 0:
                fail(f"{path}: end marker not found after line {i + 1}: {end!r}")
        while j > i + 1 and not lines[j - 1].strip():
            j -= 1
        chunks.append("\n".join(lines[i:j]))
        ranges.append(f"{i + 1}-{j}")
        pos = j
    return "\n    ...\n".join(chunks), ", ".join(ranges)


def build_tree(files):
    """Turn file paths into tree rows: (prefix, name, path or None)."""
    tree = {}
    for f in files:
        node = tree
        bits = f["path"].split("/")
        for d in bits[:-1]:
            node = node.setdefault(d + "/", {})
        node[bits[-1]] = f["path"]
    rows = []

    def walk(node, prefix):
        items = list(node.items())
        for k, (name, child) in enumerate(items):
            last = k == len(items) - 1
            branch = "└── " if last else "├── "
            if isinstance(child, dict):
                rows.append((prefix + branch, name, None))
                walk(child, prefix + ("    " if last else "│   "))
            else:
                rows.append((prefix + branch, name, child))

    walk(tree, "")
    return rows


def main():
    if len(sys.argv) != 4:
        fail("usage: build_code_guide.py guide.json project_dir output.html")
    spec_path, root, out = sys.argv[1:]
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    labels = {**DEFAULT_LABELS, **spec.get("labels", {})}
    files = spec.get("files", [])
    if not files:
        fail("the JSON has no files")

    data = {}
    for f in files:
        if "path" not in f:
            fail("every file needs a path")
        secs = []
        for s in f.get("sections", []):
            code, rng = excerpt(root, f["path"], s.get("parts", []))
            secs.append({"t": s.get("title", ""), "x": s.get("text", ""), "code": code, "r": rng})
        data[f["path"]] = {
            "o": 0 if f.get("ignore") else int(f.get("order", 0)),
            "s": f.get("short", ""),
            "w": f.get("what", f.get("short", "")),
            "io": f.get("io", []),
            "lang": f.get("lang", ""),
            "n": f.get("note", ""),
            "sec": secs,
        }

    payload = {
        "title": spec.get("title", "Code guide"),
        "root": spec.get("root", ""),
        "ot": spec.get("overview_title", labels["overview"]),
        "otext": spec.get("overview_text", ""),
        "odia": spec.get("overview_diagram", ""),
        "labels": labels,
        "files": data,
        "tree": build_tree(files),
    }
    js = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    page = TEMPLATE.replace("__TITLE__", html.escape(payload["title"])).replace("__DATA__", js)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    n = sum(len(v["sec"]) for v in data.values())
    print(f"wrote {out}: {len(data)} files, {n} code sections")


TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#111315);--ink:light-dark(#16181a,#e8eaec);--soft:light-dark(#f4f5f6,#1b1e21);--code:light-dark(#f7f7f8,#181a1d);--line:light-dark(#e1e3e5,#2c3034);--mute:light-dark(#62686e,#9aa1a7);--acc:#d7000f;--kw:light-dark(#a3000b,#ff7b7f);--str:light-dark(#0b6b3a,#7ed39f);--com:light-dark(#7a8088,#7f868d);--num:light-dark(#0a4f9e,#8ab8ff)}
*{box-sizing:border-box;min-width:0}
html,body{height:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,-apple-system,Segoe UI,sans-serif}
code,pre,.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.app{display:grid;grid-template-columns:minmax(280px,380px) minmax(0,1fr);min-height:100%}
#side{border-right:1px solid var(--line);background:var(--soft);padding:18px 14px;position:sticky;top:0;height:100vh;overflow:auto}
#side h1{font-size:15px;margin:0 0 12px}
.tree{font-size:13.5px;line-height:1.45}
.tree button,.tree .dir{all:unset;box-sizing:border-box;display:grid;grid-template-columns:auto auto minmax(0,1fr);gap:0 8px;align-items:baseline;width:100%;padding:5px 8px;border-radius:6px;min-height:32px}
.tree button{cursor:pointer}
.tree button:hover{background:var(--line)}
.tree button:focus-visible{outline:2px solid var(--acc)}
.tree button.on{background:var(--ink);color:var(--bg)}
.tree button.on .c{color:inherit;opacity:.7}
.tree .p{color:var(--mute);white-space:pre}
.tree .f{font-weight:600}
.tree .c{grid-column:3;color:var(--mute);font-family:system-ui,sans-serif;font-size:13px}
.tree .ig{opacity:.55}
.num{display:inline-block;min-width:20px;text-align:center;font:700 11px system-ui;background:var(--acc);color:#fff;border-radius:10px;padding:1px 5px;margin-left:6px}
#view{padding:clamp(18px,3vw,40px) max(4vw,16px);max-width:1000px}
.crumb{font-size:14px;color:var(--mute);margin-bottom:6px}
#view h2{font-size:clamp(24px,3vw,32px);line-height:1.1;margin:0 0 10px}
.what{font-size:17px;max-width:70ch;margin:0 0 14px}
.io{display:grid;gap:4px;margin:0 0 22px;padding:12px 14px;background:var(--soft);border-radius:8px;font-size:15px}
.io div{display:grid;grid-template-columns:100px minmax(0,1fr);gap:10px}
.io b{color:var(--mute);font-weight:600}
.sec{margin:0 0 30px}
.sec h3{font-size:18px;margin:0 0 8px;display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}
.sec h3 .r{font:400 13px ui-monospace,monospace;color:var(--mute)}
.sec .x{max-width:72ch;margin:10px 0 0;white-space:pre-line}
pre{margin:0;background:var(--code);border:1px solid var(--line);border-left:3px solid var(--acc);border-radius:6px;padding:12px 14px;overflow-x:auto;font-size:13.5px;line-height:1.5}
.hljs-keyword,.hljs-built_in,.hljs-literal{color:var(--kw)}.hljs-string{color:var(--str)}.hljs-comment{color:var(--com);font-style:italic}.hljs-number{color:var(--num)}.hljs-title{font-weight:600}
.note{border-left:3px solid var(--acc);background:var(--soft);padding:10px 14px;border-radius:4px;max-width:72ch}
.nav{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:18px;margin-top:10px}
.nav button{font:600 15px system-ui,sans-serif;min-height:44px;padding:0 16px;border-radius:6px;border:1.5px solid var(--ink);background:transparent;color:var(--ink);cursor:pointer}
.steps{padding-left:22px}.steps li{margin:6px 0}
a{color:var(--acc)}
@media(max-width:860px){.app{grid-template-columns:1fr}#side{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line)}}
</style>
</head>
<body>
<div class="app">
<aside id="side"><h1 class="mono" id="root"></h1><div class="tree mono" id="tree"></div></aside>
<main id="view" aria-live="polite"></main>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script>
{
const D=__DATA__,F=D.files,L=D.labels;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $=id=>document.getElementById(id);
const READ=Object.keys(F).filter(f=>F[f].o>0).sort((a,b)=>F[a].o-F[b].o);
$('root').textContent=D.root;
$('tree').innerHTML=`<button data-f=""><span class="p"></span><span class="f">./</span><span class="c">${esc(D.ot)}</span></button>`+
 D.tree.map(([p,name,path])=>{
  if(!path)return `<div class="dir"><span class="p">${esc(p)}</span><span class="f">${esc(name)}</span><span></span></div>`;
  const d=F[path];
  return `<button data-f="${esc(path)}" class="${d.o?'':'ig'}"><span class="p">${esc(p)}</span><span class="f">${esc(name)}${d.o?`<span class="num">${d.o}</span>`:''}</span><span class="c"># ${esc(d.o?d.s:(d.s||L.ignore))}</span></button>`}).join('');
const sel=f=>document.querySelectorAll('#tree button').forEach(b=>b.classList.toggle('on',b.dataset.f===f));
const overview=()=>{sel('');
 $('view').innerHTML=`<div class="crumb mono">${esc(D.root)}</div><h2>${esc(D.ot)}</h2><p class="what">${esc(D.otext)}</p>`+
 (D.odia?`<pre class="mono"><code>${esc(D.odia)}</code></pre>`:'')+
 `<h3 style="margin-top:24px">${esc(L.reading_order)}</h3><ol class="steps">${READ.map(f=>`<li><a href="#" data-go="${esc(f)}"><code>${esc(f)}</code></a>: ${esc(F[f].s)}</li>`).join('')}</ol>`+
 (READ.length?`<div class="nav"><span></span><button data-go="${esc(READ[0])}">${esc(L.start)}: ${esc(READ[0])} →</button></div>`:'');};
const open=f=>{const d=F[f];sel(f);const i=READ.indexOf(f),prev=READ[i-1],next=READ[i+1];
 $('view').innerHTML=`<div class="crumb mono">${esc(D.root)}${esc(f)}${d.o?` · ${esc(L.step)} ${d.o} ${esc(L.of)} ${READ.length}`:''}</div><h2 class="mono">${esc(f)}</h2><p class="what">${esc(d.w)}</p>`+
 (d.io.length?`<div class="io">${d.io.map(r=>`<div><b>${esc(r[0])}</b><span>${esc(r[1])}</span></div>`).join('')}</div>`:'')+
 d.sec.map((s,k)=>`<section class="sec"><h3>${k+1}. ${esc(s.t)}<span class="r">${esc(L.lines)} ${esc(s.r)}</span></h3><pre><code id="c${k}"></code></pre><p class="x">${esc(s.x)}</p></section>`).join('')+
 (d.n?`<p class="note">${esc(d.n)}</p>`:'')+
 `<div class="nav">${prev?`<button data-go="${esc(prev)}">← ${esc(prev)}</button>`:`<button data-go="">← ${esc(L.overview)}</button>`}${next?`<button data-go="${esc(next)}">${esc(next)} →</button>`:'<span></span>'}</div>`;
 d.sec.forEach((s,k)=>{const el=$('c'+k);el.textContent=s.code;if(window.hljs&&d.lang&&hljs.getLanguage(d.lang)){el.classList.add('language-'+d.lang);hljs.highlightElement(el)}});
 window.scrollTo(0,0);};
document.addEventListener('click',e=>{const b=e.target.closest('[data-f],[data-go]');if(!b)return;e.preventDefault();const f=b.dataset.f??b.dataset.go;f?open(f):overview()});
overview();
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
