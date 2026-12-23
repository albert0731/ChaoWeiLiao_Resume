# ChaoWeiLiao_Resume — blog rules

This repo is the resume site plus the drone blog. Blog source lives in `blog-src/`; GitHub Pages serves the committed HTML in `blog/`. Do not change published article content unless the task says so.

## Build and check

```bash
cd blog-src && npm ci && npm run build
python3 blog-src/tools/blog_check.py
python3 blog-src/tools/blog_check.py --build
```

`--build` rebuilds in a temp copy (so a missing private TOC cannot wipe the committed next-week teaser), then checks GA, leftover comments, unpublished chapter titles, and that `/blog` still matches source.

CI runs the same check on every pull request (`.github/workflows/blog-check.yml`).

## Publishing rules the check enforces

- Every published HTML page includes GA4 `G-G54CXENJJD`.
- Published HTML/XML must not contain TODO/FIXME comments or bot workaround comments.
- The series page lists published drone posts and may preview only next week (`下週：…`). The full 52-week TOC stays outside this repo (`HANDOFF.md` is never committed).
- Draft or future-dated posts must not appear in `/blog`.
- Commit source and rebuilt `/blog` together.

If the check fails on current output, report the violation. Do not rewrite articles to make the check pass unless asked.

## Shipping

- Open a PR. Do not merge unless Albert asks.
- Do not commit secrets or the private planning doc.
