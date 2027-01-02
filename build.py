#!/usr/bin/env python3
"""
Simple Markdown -> HTML build for Claud Computing static site.
Usage: python3 build.py
Outputs to public/
"""
import os
import re
from pathlib import Path

ROOT = Path(__file__).parent
CONTENT = ROOT / "content" / "posts"
PUBLIC = ROOT / "public"
CSS_SRC = ROOT / "css" / "style.css"

def parse_frontmatter(text):
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            meta = {}
            for line in parts[1].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    k = k.strip()
                    v = v.strip().strip('"').strip("'")
                    if k == "categories":
                        v = [x.strip().strip('"').strip("'") for x in v.strip("[]").split(",") if x.strip()]
                    meta[k] = v
            body = parts[2].strip()
            return meta, body
    return {}, text

def md_to_html(md):
    import subprocess
    try:
        result = subprocess.run(
            ["pandoc", "-f", "markdown", "-t", "html", "--highlight-style=tango"],
            input=md, capture_output=True, text=True, check=True
        )
        return result.stdout
    except Exception:
        html = md
        html = re.sub(r'^### (.*)', r'<h3>\1</h3>', html, flags=re.M)
        html = re.sub(r'^## (.*)', r'<h2>\1</h2>', html, flags=re.M)
        html = re.sub(r'^# (.*)', r'<h1>\1</h1>', html, flags=re.M)
        html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'`([^`]+)`', r'<code>\1</code>', html)
        html = html.replace('\n\n', '</p><p>')
        return f'<p>{html}</p>'

def build():
    PUBLIC.mkdir(exist_ok=True)
    (PUBLIC / "css").mkdir(exist_ok=True)
    (PUBLIC / "posts").mkdir(exist_ok=True)

    if CSS_SRC.exists():
        (PUBLIC / "css" / "style.css").write_text(CSS_SRC.read_text())

    posts = []
    for md_file in sorted(CONTENT.glob("*.md"), reverse=True):
        raw = md_file.read_text()
        meta, body = parse_frontmatter(raw)
        slug = md_file.stem
        title = meta.get("title", slug)
        date = meta.get("date", "")
        cats = meta.get("categories", [])
        html_body = md_to_html(body)

        post_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} - Claud Computing</title>
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
  <header class="site-header">
    <div class="wrap"><h1 class="site-title"><a href="/">Claud Computing</a></h1></div>
  </header>
  <nav class="top-nav">
    <div class="wrap">
      <ul>
        <li><a href="/">Home</a></li>
        <li><a href="/about.html">About</a></li>
        <li><a href="/contact.html">Contact</a></li>
      </ul>
    </div>
  </nav>
  <div id="content">
    <div class="wrap">
      <article class="entry">
        <header class="entry-header">
          <h1 class="entry-title">{title}</h1>
          <div class="entry-meta">Posted on {date} · {', '.join(cats) if isinstance(cats, list) else cats}</div>
        </header>
        <div class="entry-content">
          {html_body}
        </div>
      </article>
      <p><a href="/">← Back to home</a></p>
    </div>
  </div>
  <footer>
    <p>Proudly powered by static HTML · Theme inspired by Toivo Lite by Foxland</p>
  </footer>
</body>
</html>"""
        (PUBLIC / "posts" / f"{slug}.html").write_text(post_html)
        posts.append({"slug": slug, "title": title, "date": date, "cats": cats})

    post_list = ""
    for p in posts:
        post_list += f"""
        <article class="entry">
          <header class="entry-header">
            <h2 class="entry-title"><a href="/posts/{p['slug']}.html">{p['title']}</a></h2>
            <div class="entry-meta">Posted on {p['date']}</div>
          </header>
          <div class="entry-content">
            <p><a href="/posts/{p['slug']}.html">Read more →</a></p>
          </div>
        </article>"""

    index = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Claud Computing</title>
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
  <header class="site-header">
    <div class="wrap"><h1 class="site-title"><a href="/">Claud Computing</a></h1></div>
  </header>
  <nav class="top-nav">
    <div class="wrap">
      <ul>
        <li><a href="/">Home</a></li>
        <li><a href="/about.html">About</a></li>
        <li><a href="/contact.html">Contact</a></li>
        <li><a href="https://github.com/da125" target="_blank">GitHub</a></li>
        <li><a href="https://www.linkedin.com/in/claudiuvasadi/" target="_blank">LinkedIn</a></li>
      </ul>
    </div>
  </nav>
  <div id="content">
    <div class="wrap">
      <main>
        {post_list}
      </main>
    </div>
  </div>
  <footer>
    <p>Proudly powered by static HTML · Theme inspired by Toivo Lite by Foxland</p>
  </footer>
</body>
</html>"""
    (PUBLIC / "index.html").write_text(index)

    for f in ["about.html", "contact.html"]:
        src = ROOT / f
        if src.exists():
            (PUBLIC / f).write_text(src.read_text())

    print(f"Built {len(posts)} posts → public/")

if __name__ == "__main__":
    build()
