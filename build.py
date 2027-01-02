#!/usr/bin/env python3
"""
Simple Markdown -> HTML build for Claud Computing static site.
Usage: python3 build.py
Outputs to public/
"""
import os
import re
from pathlib import Path
from datetime import datetime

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
                        # simple list parse
                        v = [x.strip().strip('"').strip("'") for x in v.strip("[]").split(",") if x.strip()]
                    meta[k] = v
            body = parts[2].strip()
            return meta, body
    return {}, text

def md_to_html(md):
    """Pure Python markdown to HTML. No external dependencies."""
    import html as html_lib

    # Protect code blocks first
    code_blocks = []
    def save_code(m):
        lang = m.group(1) or ""
        code = m.group(2)
        code_blocks.append((lang, code))
        return f"\n\nCODEBLOCK_{len(code_blocks)-1}\n\n"
    md = re.sub(r'```(\w*)\n(.*?)```', save_code, md, flags=re.S)

    # Inline code
    inline_codes = []
    def save_inline(m):
        inline_codes.append(m.group(1))
        return f"INLINECODE_{len(inline_codes)-1}"
    md = re.sub(r'`([^`]+)`', save_inline, md)

    # Escape HTML
    md = html_lib.escape(md)

    # Headers
    md = re.sub(r'^### (.+)$', r'<h3>\1</h3>', md, flags=re.M)
    md = re.sub(r'^## (.+)$', r'<h2>\1</h2>', md, flags=re.M)
    md = re.sub(r'^# (.+)$', r'<h1>\1</h1>', md, flags=re.M)

    # Bold / italic
    md = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', md)
    md = re.sub(r'\*(.+?)\*', r'<em>\1</em>', md)

    # Images first (before links, because ![alt](url) contains link syntax)
    md = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'<img src="\2" alt="\1" style="max-width:100%;height:auto;margin:1em 0;">', md)

    # Links
    md = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', md)

    # Lists
    lines = md.split('\n')
    out = []
    in_ul = False
    in_ol = False
    for line in lines:
        stripped = line.strip()
        if re.match(r'^[-*] ', stripped):
            if not in_ul:
                if in_ol:
                    out.append('</ol>')
                    in_ol = False
                out.append('<ul>')
                in_ul = True
            out.append('<li>' + stripped[2:] + '</li>')
        elif re.match(r'^\d+\. ', stripped):
            if not in_ol:
                if in_ul:
                    out.append('</ul>')
                    in_ul = False
                out.append('<ol>')
                in_ol = True
            out.append('<li>' + re.sub(r'^\d+\. ', '', stripped) + '</li>')
        else:
            if in_ul:
                out.append('</ul>')
                in_ul = False
            if in_ol:
                out.append('</ol>')
                in_ol = False
            out.append(line)
    if in_ul:
        out.append('</ul>')
    if in_ol:
        out.append('</ol>')
    md = '\n'.join(out)

    # Paragraphs
    parts = re.split(r'\n\s*\n', md)
    html_parts = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if p.startswith('<h') or p.startswith('<ul') or p.startswith('<ol') or p.startswith('<pre') or p.startswith('CODEBLOCK_'):
            html_parts.append(p)
        else:
            html_parts.append('<p>' + p.replace('\n', ' ') + '</p>')
    html = '\n'.join(html_parts)

    # Restore code blocks
    def restore_code(m):
        idx = int(m.group(1))
        lang, code = code_blocks[idx]
        escaped = html_lib.escape(code)
        cls = f' class="{lang}"' if lang else ''
        return f'<pre{cls}><code>{escaped}</code></pre>'
    html = re.sub(r'CODEBLOCK_(\d+)', restore_code, html)

    # Restore inline code
    def restore_inline(m):
        idx = int(m.group(1))
        return f'<code>{html_lib.escape(inline_codes[idx])}</code>'
    html = re.sub(r'INLINECODE_(\d+)', restore_inline, html)

    return html

def build():
    PUBLIC.mkdir(exist_ok=True)
    (PUBLIC / "css").mkdir(exist_ok=True)
    (PUBLIC / "posts").mkdir(exist_ok=True)

    # copy CSS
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

        # post page
        post_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} - Claud Computing</title>
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
  <div class="top-bar">
    <div class="wrap">
      <div class="nav-left">
        <a href="/">Home</a>
        <a href="/about.html">About</a>
        <a href="/contact.html">Contact</a>
      </div>
      <div class="nav-right">
        <a href="https://www.linkedin.com/in/claudiuvasadi/" target="_blank" class="linkedin-icon" title="LinkedIn"><svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg></a>
      </div>
    </div>
  </div>
  <header class="site-header">
    <div class="wrap"><h1 class="site-title"><a href="/">Claud Computing</a></h1></div>
  </header>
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
      <p style="text-align:center;margin:20px 0;"><a href="/">← Back to home</a></p>
    </div>
  </div>
  <footer>
    <p>Proudly powered by static HTML · Theme inspired by Toivo Lite by <a href="https://foxland.fi/">Foxland</a></p>
  </footer>
</body>
</html>"""
        (PUBLIC / "posts" / f"{slug}.html").write_text(post_html)
        posts.append({"slug": slug, "title": title, "date": date, "cats": cats, "html": html_body})

    # Sort newest first
    posts.sort(key=lambda p: p["date"] or "", reverse=True)

    # index – excerpt feed
    def make_excerpt(html, max_chars=700):
        # Strip tags for length check, but keep simple structure
        text = re.sub(r'<[^>]+>', '', html)
        text = re.sub(r'\s+', ' ', text).strip()
        if len(text) <= max_chars:
            return html
        # Take roughly first max_chars of plain text, then cut at last period/space
        cut = text[:max_chars]
        last_space = cut.rfind(' ')
        if last_space > 200:
            cut = cut[:last_space]
        # Rebuild a simple excerpt from the first few block elements
        blocks = re.findall(r'<(p|h2|h3|pre|ul|ol)[^>]*>.*?</\1>', html, flags=re.S)
        excerpt = []
        length = 0
        for block in re.finditer(r'<(p|h2|h3|pre|ul|ol)[^>]*>.*?</\1>', html, flags=re.S):
            excerpt.append(block.group(0))
            length += len(re.sub(r'<[^>]+>', '', block.group(0)))
            if length >= max_chars:
                break
        return '\n'.join(excerpt) if excerpt else f'<p>{cut}…</p>'

    post_list = ""
    for p in posts:
        excerpt = make_excerpt(p["html"])
        post_list += f"""
        <article class="entry">
          <header class="entry-header">
            <h2 class="entry-title"><a href="/posts/{p['slug']}.html">{p['title']}</a></h2>
            <div class="entry-meta">Posted on {p['date']} · {', '.join(p['cats']) if isinstance(p['cats'], list) else p['cats']}</div>
          </header>
          <div class="entry-content">
            {excerpt}
            <p class="continue"><a href="/posts/{p['slug']}.html">Continue reading →</a></p>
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
  <div class="top-bar">
    <div class="wrap">
      <div class="nav-left">
        <a href="/">Home</a>
        <a href="/about.html">About</a>
        <a href="/contact.html">Contact</a>
      </div>
      <div class="nav-right">
        <a href="https://www.linkedin.com/in/claudiuvasadi/" target="_blank" class="linkedin-icon" title="LinkedIn"><svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg></a>
      </div>
    </div>
  </div>
  <header class="site-header">
    <div class="wrap"><h1 class="site-title"><a href="/">Claud Computing</a></h1></div>
  </header>
  <div id="content">
    <div class="wrap">
      <main>
        {post_list}
      </main>
    </div>
  </div>
  <footer>
    <p>Proudly powered by static HTML · Theme inspired by Toivo Lite by <a href="https://foxland.fi/">Foxland</a></p>
  </footer>
</body>
</html>"""
    (PUBLIC / "index.html").write_text(index)

    # Consistent about page
    about_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>About - Claud Computing</title>
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
  <div class="top-bar">
    <div class="wrap">
      <div class="nav-left">
        <a href="/">Home</a>
        <a href="/about.html">About</a>
        <a href="/contact.html">Contact</a>
      </div>
      <div class="nav-right">
        <a href="https://www.linkedin.com/in/claudiuvasadi/" target="_blank" class="linkedin-icon" title="LinkedIn"><svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg></a>
      </div>
    </div>
  </div>
  <header class="site-header">
    <div class="wrap"><h1 class="site-title"><a href="/">Claud Computing</a></h1></div>
  </header>
  <div id="content">
    <div class="wrap">
      <article class="entry">
        <header class="entry-header">
          <h1 class="entry-title">About</h1>
        </header>
        <div class="entry-content">
          <h2>The scope of this blog</h2>
          <p>I want to achieve two things with this blog. Firstly, with 12 years in this industry I want to give back to the community and help others advance in their careers, just as others helped me and secondly, to share my opinions and hacks on cloud architecture challenges that we as professionals face in the field.</p>
          <h2>Background</h2>
          <p>My name Claudiu-Florin Vasadi and I’m a cloud architect based in Central Europe. I’m running large scale cloud projects at several clients and I have particular expertise with OpenStack cloud infrastructure, Amazon Web Services and Kubernetes, being certified in the former and the latter.</p>
          <h2>In my spare time</h2>
          <p>I absolutely love getting away from behind a monitor and enjoying going on an adventure to interesting places. I blog about my adventures and I’ve taken a few photos that I would like to share – feel free to check out my travel blog here.</p>
        </div>
      </article>
    </div>
  </div>
  <footer>
    <p>Proudly powered by static HTML · Theme inspired by Toivo Lite by <a href="https://foxland.fi/">Foxland</a></p>
  </footer>
</body>
</html>"""
    (PUBLIC / "about.html").write_text(about_html)

    # Consistent contact page
    contact_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Contact - Claud Computing</title>
  <link rel="stylesheet" href="/css/style.css">
</head>
<body>
  <div class="top-bar">
    <div class="wrap">
      <div class="nav-left">
        <a href="/">Home</a>
        <a href="/about.html">About</a>
        <a href="/contact.html">Contact</a>
      </div>
      <div class="nav-right">
        <a href="https://www.linkedin.com/in/claudiuvasadi/" target="_blank" class="linkedin-icon" title="LinkedIn"><svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg></a>
      </div>
    </div>
  </div>
  <header class="site-header">
    <div class="wrap"><h1 class="site-title"><a href="/">Claud Computing</a></h1></div>
  </header>
  <div id="content">
    <div class="wrap">
      <article class="entry">
        <header class="entry-header">
          <h1 class="entry-title">Contact</h1>
        </header>
        <div class="entry-content">
          <p>For questions or collaboration, reach out via LinkedIn: <a href="https://www.linkedin.com/in/claudiuvasadi/" target="_blank">Claudiu-Florin Vasadi</a></p>
        </div>
      </article>
    </div>
  </div>
  <footer>
    <p>Proudly powered by static HTML · Theme inspired by Toivo Lite by <a href="https://foxland.fi/">Foxland</a></p>
  </footer>
</body>
</html>"""
    (PUBLIC / "contact.html").write_text(contact_html)

    print(f"Built {len(posts)} posts → public/")

if __name__ == "__main__":
    build()
