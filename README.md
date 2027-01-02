# Claud Computing – Static site (Cloudflare Pages)

Restored from the Wayback Machine archive of the original WordPress site (Toivo Lite theme).

## Adding a new post (recommended: Markdown)

1. Create a new file in `content/posts/` named `your-slug.md`.
2. Start with YAML frontmatter:

```yaml
---
title: "Your post title"
date: 2027-01-15
categories: ["OpenStack", "Kubernetes"]
---

Your content here in Markdown.
```

3. Run the build:

```bash
python3 build.py
```

4. The generated HTML appears in `public/`. Deploy the **contents of `public/`** (or configure Cloudflare Pages to run `python3 build.py` as the build command and set output directory to `public`).

## Cloudflare Pages setup

- Framework preset: **None**
- Build command: `python3 build.py`
- Build output directory: `public`

Then add your custom domain.

## What’s included

All 9 original posts have been recovered as Markdown sources, including the complete Kubernetes-on-ESX tutorial.
Design is a refined version of the original Toivo Lite look (Lato + Raleway, clean typography, better code blocks).
