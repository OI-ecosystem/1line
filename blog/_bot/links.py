# links.py v1.1 | 30 Dec 2026 | Also gives every article its link preview picture (by topic), the share strip and the counts script (spread layer) | Previous: v1.0 (15 Dec 2026): keeps article links on the home page and on each tool page up to date
"""Internal links for 1LINE Answers, so Google and readers can reach every article.

publish.py calls build(idx_html) after adding a new article to blog/index.html.
It returns {path: new_html} for:
  - index.html: the 3 newest articles, between the LATEST-ANSWERS markers;
  - <product>_folder.html: every article whose product card points at that tool,
    newest first, between the ANSWERS markers (added just before <footer> the first time).
Nothing is written here; publish.py writes everything together, so a failure
stops the whole publish before any file changes.

Run on its own to refresh the links without publishing anything:
  python3 blog/_bot/links.py
"""
import html, os, re, sys

HOME = "index.html"
# Tools that live elsewhere: list their articles on the nearest 1LINE tool page instead.
NEAREST = {"rcloop-resume": "career", "rcloop-spreadsheet": "bill", "hunter": "signal", "farm": "signal", "signal-1line": "signal"}
H_START, H_END = "<!-- LATEST-ANSWERS:START (kept up to date by blog/_bot/publish.py) -->", "<!-- LATEST-ANSWERS:END -->"
T_START, T_END = "<!-- ANSWERS:START (kept up to date by blog/_bot/publish.py) -->", "<!-- ANSWERS:END -->"
TOOL_CSS = (".ola{max-width:1120px;margin:0 auto;padding:56px 24px 64px;box-sizing:border-box;font-family:'DM Sans',system-ui,sans-serif;color:#1A1916}"
            ".ola h2{font-family:'DM Serif Display',Georgia,serif;font-weight:400;font-size:30px;line-height:1.2;margin:6px 0 8px}"
            ".ola .ola-k{font-size:12px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:#8a6420}"
            ".ola p{color:#4A4840;font-size:16px;margin:0 0 22px;max-width:640px}"
            ".ola ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,1fr);gap:10px}"
            ".ola li a{display:block;height:100%;box-sizing:border-box;background:#fff;border:1px solid rgba(26,25,22,.12);border-radius:10px;padding:13px 16px;color:#1A1916;text-decoration:none;font-size:15.5px;line-height:1.4}"
            ".ola li a:hover{border-color:#1A1916}"
            ".ola .ola-all{display:inline-block;margin-top:18px;color:#1A1916;font-weight:600;font-size:15px}"
            "@media(max-width:700px){.ola ul{grid-template-columns:1fr}.ola h2{font-size:25px}}")


def posts(idx_html):
    """Articles in blog/index.html, newest first: slug, label, title, standfirst."""
    block = idx_html.split("<!-- POSTS:START", 1)[1]
    out = []
    for m in re.finditer(r'<a class="card[^"]*" href="/blog/([a-z0-9-]+)/".*?<span class="eyebrow">(.*?)</span>\s*<h3>(.*?)</h3>\s*<p>(.*?)</p>', block, re.S):
        out.append({"slug": m.group(1), "label": m.group(2).strip(), "title": m.group(3).strip(), "stand": m.group(4).strip()})
    if not out:
        raise SystemExit("links.py: no article cards found in blog/index.html")
    return out


def product_of(slug):
    a = open(f"blog/{slug}/index.html", encoding="utf-8").read()
    m = re.search(r'data-product="([a-z0-9-]+)"', a)
    return m.group(1) if m else None


def short(text, n=150):
    t = re.sub(r"<[^>]+>", "", text)
    t = html.unescape(t).strip()
    if len(t) > n:
        t = t[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return html.escape(t, quote=False)


def replace_between(doc, start, end, inner, where):
    if doc.count(start) != 1 or doc.count(end) != 1:
        raise SystemExit(f"links.py: markers missing or repeated in {where}")
    a, rest = doc.split(start, 1)
    _, b = rest.split(end, 1)
    return a + start + "\n" + inner + "\n" + end + b


def home_block(items):
    lis = "\n".join(
        f'<li><a href="/blog/{p["slug"]}/"><small>{p["label"]}</small><b>{p["title"]}</b><span>{short(p["stand"])}</span></a></li>'
        for p in items)
    return ('<section class="sec" id="answers"><div class="wrap">\n'
            '<div class="eyebrow">1LINE Answers</div><h2>Latest answers.</h2>\n'
            '<p class="sub">Plain-English answers to the questions people ask about bills, refunds, work, homes and gifts.</p>\n'
            f'<ul class="more-list">\n{lis}\n</ul>\n'
            '<p style="margin-top:22px"><a class="btn out" href="/blog/">All answers &rarr;</a></p>\n'
            '</div></section>')


def tool_block(items):
    lis = "\n".join(f'<li><a href="/blog/{p["slug"]}/">{p["title"]}</a></li>' for p in items)
    return (f'<section class="ola" id="answers"><style>{TOOL_CSS}</style>\n'
            '<div class="ola-k">1LINE Answers</div><h2>Questions people ask</h2>\n'
            '<p>Plain-English answers from the LifeKit333 blog.</p>\n'
            f'<ul>\n{lis}\n</ul>\n'
            '<a class="ola-all" href="/blog/">All answers &rarr;</a>\n'
            '</section>')


# Spread layer (30 Dec 2026): link preview picture by topic, share strip and counts script on every article.
TOPIC_IMG = {"complaints & scams": "rights", "bills & money": "money", "gifts & family": "gifts",
             "home & property": "home", "markets": "markets", "work & words": "work"}
SPREAD_JS = '<script src="/assets/spread.js"></script>'


def spread_article(doc, slug):
    """Returns the article with preview tags, share strip and counts script added; unchanged if already there."""
    sec = re.search(r'<meta property="article:section" content="([^"]*)"', doc)
    topic = TOPIC_IMG.get(html.unescape(sec.group(1)).strip().lower(), "all") if sec else "all"
    add = []
    if 'property="og:image"' not in doc:
        add += [f'<meta property="og:image" content="https://lifekit333.com/blog/assets/og-{topic}.jpg">',
                '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">']
    doc = doc.replace('<meta name="twitter:card" content="summary">', '<meta name="twitter:card" content="summary_large_image">', 1)
    if 'name="twitter:card"' not in doc:
        add.append('<meta name="twitter:card" content="summary_large_image">')
    if SPREAD_JS not in doc:
        add.append(SPREAD_JS)
    if add:
        if len(re.findall(r"(?m)^</head>", doc)) != 1:
            raise SystemExit(f"links.py: cannot find one </head> in blog/{slug}/")
        doc = re.sub(r"(?m)^</head>", lambda m: "\n".join(add) + "\n</head>", doc, count=1)
    if 'data-spread="share"' not in doc:
        slot = f'<div data-spread="share" data-from="{slug}"></div>\n'
        for mark in ('        <section class="faq"', '        <p class="disclaimer">', '</main>'):
            if doc.count(mark) >= 1:
                doc = doc.replace(mark, "        " + slot + mark, 1) if mark != "</main>" else doc.replace(mark, slot + mark, 1)
                break
        else:
            raise SystemExit(f"links.py: no place for the share strip in blog/{slug}/")
    return doc


def build(idx_html, root="."):
    cwd = os.getcwd()
    os.chdir(root)
    try:
        items = posts(idx_html)
        out = {}
        h = open(HOME, encoding="utf-8").read()
        out[HOME] = replace_between(h, H_START, H_END, home_block(items[:3]), HOME)
        by_tool = {}
        for p in items:
            prod = product_of(p["slug"])
            prod = NEAREST.get(prod, prod)
            if prod:
                by_tool.setdefault(prod, []).append(p)
        for prod, arts in sorted(by_tool.items()):
            path = f"{prod}_folder.html"
            if not os.path.exists(path):
                continue  # tools that live elsewhere (Hunter, RC Loop)
            doc = open(path, encoding="utf-8").read()
            if T_START not in doc:
                if doc.count("<footer") != 1:
                    raise SystemExit(f"links.py: cannot find one <footer> in {path}")
                doc = doc.replace("<footer", T_START + "\n" + T_END + "\n<footer", 1)
            out[path] = replace_between(doc, T_START, T_END, tool_block(arts), path)
        for p in items:
            path = f"blog/{p['slug']}/index.html"
            doc = open(path, encoding="utf-8").read()
            new = spread_article(doc, p["slug"])
            if new != doc:
                out[path] = new
        return out
    finally:
        os.chdir(cwd)


if __name__ == "__main__":
    idx = open("blog/index.html", encoding="utf-8").read()
    changed = 0
    for path, new in build(idx).items():
        if open(path, encoding="utf-8").read() != new:
            open(path, "w", encoding="utf-8").write(new)
            changed += 1
            print("updated", path)
    print(f"{changed} file(s) changed")
