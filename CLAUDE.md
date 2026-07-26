# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

A static, single-page personal portfolio site for Hadi Hasan Lubis (network & cyber security). Pure HTML/CSS/vanilla JS — no build step, no framework, no package manager. Content is primarily in Indonesian.

## Commands

There is no build/lint/test tooling in this repo. To preview the site locally:

```bash
python -m http.server 5500
```

(This matches the `static-server` config in `.claude/launch.json`, which serves the repo root on port 5500.) Any static file server works equally well — just serve the repo root and open `index.html`.

`tools/recon.py` is a standalone stdlib-only Python 3 script, runnable directly:

```bash
python tools/recon.py <target> [--ports 1-1024] [--threads 100] [--subdomains wordlist.txt]
```

It has no dependencies and no test suite.

## Architecture

- **`index.html`** — the entire one-page site (hero, about, skills, projects, experience timeline, contact). All sections live in this single file as `<section id="...">` blocks matched to `.nav-link` anchors in `js/main.js`.
- **`css/style.css`** — single stylesheet for the whole site, organized into clearly delimited `/* ===== SECTION ===== */` comment blocks (root variables, navbar, buttons, hero, about, skills, projects, timeline, contact, footer, responsive, etc.). Theme values (colors, fonts, radius) are defined once as CSS custom properties in `:root` — reuse those instead of hardcoding new colors.
- **`js/main.js`** — small, self-contained vanilla JS behaviors, each wrapped in its own IIFE or top-level block: canvas node-graph background, navbar scroll state, mobile hamburger menu, scroll-spy active nav link, hero typing effect, scroll-reveal via `IntersectionObserver`, count-up stats, contact form (client-side only — submits via `mailto:` handoff, no backend), back-to-top button, footer year. There is no bundler; the script is loaded directly via `<script src="js/main.js">`.
- **`writeups/*.html`** — standalone case-study/report pages, one per project card on the homepage. Each is a full, independent HTML document (not a template/partial) that duplicates the `<head>` boilerplate from `index.html` and links back with `../css/style.css` and `../index.html#projects`. Shared layout classes: `.article-topbar`, `.article-wrap`, `.article-eyebrow`, `.article-title`, `.article-meta`/`.meta-item`, `.article-body`, `.callout`. When adding a new writeup, copy the structure of an existing one (e.g. `writeups/automated-recon-script.html`) rather than inventing new markup patterns.
- **`assets/`** — images and the downloadable CV PDF referenced from `index.html`.
- **`files/`** — non-web project artifacts referenced from writeups (e.g. a Cisco Packet Tracer topology file).
- **`tools/recon.py`** — the Python recon tool featured in one of the writeups; kept in sync with its write-up description (`writeups/automated-recon-script.html`) and linked from it as a downloadable source file.

## Conventions

- No JS framework, no CSS preprocessor, no module bundler — keep additions dependency-free and editable directly in the browser.
- New homepage sections go in `index.html` as a `<section id="...">` with a matching entry in `.nav-links` in the navbar; scroll-spy and scroll-reveal behavior picks up new sections automatically as long as they use the existing `section[id]` and `.reveal` conventions.
- Icons are inline SVG (no icon font/library); follow the existing minimal stroke-icon style when adding new ones.
- Site copy is written in Indonesian (informal/conversational tone); keep new content consistent with that voice unless told otherwise.
