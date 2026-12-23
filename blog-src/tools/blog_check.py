#!/usr/bin/env python3
"""Mechanical publishing checks for the drone blog.

Stdlib only. No secrets, no private planning docs.

Run from the repo root:
  python3 blog-src/tools/blog_check.py
  python3 blog-src/tools/blog_check.py --build

Exit 1 on any FAIL.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html as html_mod
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zoneinfo import ZoneInfo

GA_ID = "G-G54CXENJJD"
GA_SRC = f"https://www.googletagmanager.com/gtag/js?id={GA_ID}"
GA_CONFIG = f"gtag('config', '{GA_ID}')"
LA = ZoneInfo("America/Los_Angeles")

HTML_COMMENT_RE = re.compile(r"<!--(.*?)-->", re.S)
TODO_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b", re.I)
WORKAROUND_RE = re.compile(
    r"bot\s*workaround|workaround\s*comment|<!--\s*bot\b|\bbot:\s",
    re.I,
)
TEASER_RE = re.compile(
    r'<p class="series-teaser">下週：(.+?)（(\d{1,2})/(\d{1,2})）</p>'
)
H2_RE = re.compile(r"<h2>\s*<a [^>]*>(.*?)</a>\s*</h2>", re.S)
TOC_ROW_RE = re.compile(
    r"^\s*\|\s*\d{1,2}\s*\|\s*\d{4}-W\d{2}\s*\|\s*\d{4}-\d{2}-\d{2}\s*\|",
    re.M,
)
WEEK_CODE_RE = re.compile(r"\b20\d{2}-W\d{2}\b")
FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.S)
PRIVATE_NAMES = {
    "handoff.md",
    "post_check.py",
    "drone-toc.md",
    "drone_toc.md",
}


class Report:
    def __init__(self) -> None:
        self.fails: list[str] = []
        self.passes: list[str] = []

    def fail(self, msg: str) -> None:
        self.fails.append(msg)
        print(f"FAIL  {msg}")

    def ok(self, msg: str) -> None:
        self.passes.append(msg)
        print(f"PASS  {msg}")

    def info(self, msg: str) -> None:
        print(f"INFO  {msg}")


def repo_root_from(start: Path) -> Path:
    cur = start.resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "blog-src" / "package.json").is_file() and (
            candidate / "blog"
        ).is_dir():
            return candidate
    raise SystemExit("Could not find repo root (expected blog-src/ and blog/).")


def today_la() -> dt.date:
    return dt.datetime.now(LA).date()


def slugify(value: str) -> str:
    return re.sub(r"[\s/]+", "-", value.strip().lower())


def parse_front_matter(text: str) -> dict[str, str]:
    match = FRONT_MATTER_RE.match(text)
    data: dict[str, str] = {}
    if not match:
        return data
    for raw in match.group(1).splitlines():
        if ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        data[key.strip()] = value.strip().strip("\"'")
    return data


def load_source_posts(content_dir: Path) -> list[dict]:
    posts = []
    if not content_dir.is_dir():
        return posts
    for path in sorted(content_dir.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        meta = parse_front_matter(text)
        date_str = meta.get("date", "")
        try:
            date = dt.date.fromisoformat(date_str)
        except ValueError:
            date = None
        slug = slugify(meta["slug"]) if meta.get("slug") else slugify(path.stem)
        draft = meta.get("draft", "").lower() in {"true", "yes", "1"}
        posts.append(
            {
                "path": path,
                "title": meta.get("title", ""),
                "title_en": meta.get("titleEn", ""),
                "date": date,
                "date_str": date_str,
                "slug": slug,
                "series": meta.get("series", ""),
                "draft": draft,
                "url_path": (
                    f"{date.year:04d}/{date.month:02d}/{slug}.html" if date else ""
                ),
            }
        )
    return posts


def iter_published_files(blog_dir: Path) -> list[Path]:
    files = []
    for path in sorted(blog_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".html", ".xml"}:
            files.append(path)
    return files


def rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def check_ga(blog_dir: Path, root: Path, report: Report) -> None:
    pages = sorted(blog_dir.rglob("*.html"))
    if not pages:
        report.fail(f"no HTML pages under {rel(blog_dir, root)}")
        return
    missing = []
    for page in pages:
        text = page.read_text(encoding="utf-8")
        if GA_SRC not in text or GA_CONFIG not in text or GA_ID not in text:
            missing.append(rel(page, root))
    if missing:
        for item in missing:
            report.fail(f"GA tracking missing on published page {item}")
    else:
        report.ok(f"GA {GA_ID} present on {len(pages)} published HTML pages")


def check_comments_and_todos(blog_dir: Path, root: Path, report: Report) -> None:
    files = iter_published_files(blog_dir)
    hits = 0
    for path in files:
        text = path.read_text(encoding="utf-8")
        shown = rel(path, root)
        for comment in HTML_COMMENT_RE.findall(text):
            body = comment.strip()
            if body.lower().startswith("google analytics"):
                continue
            if TODO_RE.search(body) or WORKAROUND_RE.search(body) or "workaround" in body.lower():
                report.fail(f"TODO/workaround comment in {shown}: <!--{body[:80]}-->")
                hits += 1
            elif re.search(r"\bbot\b", body, re.I):
                report.fail(f"bot comment in published output {shown}: <!--{body[:80]}-->")
                hits += 1
        if TODO_RE.search(text):
            # Article body may theoretically discuss the word; still flag published output.
            for match in TODO_RE.finditer(text):
                snippet = text[max(0, match.start() - 20) : match.end() + 20].replace("\n", " ")
                report.fail(f"TODO-like token in {shown}: ...{snippet}...")
                hits += 1
        if WORKAROUND_RE.search(text) or re.search(r"bot\s*workaround", text, re.I):
            report.fail(f"bot workaround text in published output {shown}")
            hits += 1
        if "<!--lang:en-->" in text:
            report.fail(f"unrendered language split marker leaked into {shown}")
            hits += 1
    if hits == 0:
        report.ok(f"no TODO or bot workaround comments in {len(files)} published HTML/XML files")


def published_series_posts(posts: list[dict], today: dt.date) -> list[dict]:
    out = []
    for post in posts:
        if post["draft"] or post["series"] != "drone" or not post["date"]:
            continue
        if post["date"] > today:
            continue
        out.append(post)
    return out


def check_unpublished_titles(
    blog_dir: Path, posts: list[dict], root: Path, report: Report, today: dt.date
) -> None:
    series_page = blog_dir / "series" / "drone" / "index.html"
    if not series_page.is_file():
        report.fail("series page blog/series/drone/index.html is missing")
        return

    html = series_page.read_text(encoding="utf-8")
    series_posts = published_series_posts(posts, today)
    published_titles = {html_mod.unescape(p["title"]) for p in series_posts if p["title"]}
    published_en = {html_mod.unescape(p["title_en"]) for p in series_posts if p["title_en"]}

    teasers = TEASER_RE.findall(html)
    raw_teaser_count = html.count("series-teaser") + html.count("下週：")
    if len(teasers) > 1:
        report.fail(f"series page has {len(teasers)} next-week teasers; only one is allowed")
    elif raw_teaser_count > 2 and len(teasers) != 1:
        # class + text usually both match once; more than that is extra preview copy
        report.fail("series page exposes more than a single next-week preview")
    elif len(teasers) == 1:
        title, month, day = teasers[0]
        title = html_mod.unescape(title).strip()
        if title in published_titles or title in published_en:
            report.fail(f"series teaser repeats an already published title: {title}")
        teaser_md = (int(month), int(day))
        latest = max((p["date"] for p in series_posts), default=None)
        if latest:
            # Next weekly chapter is the following Saturday, at most ~8 days later.
            expected = latest + dt.timedelta(days=7)
            if teaser_md != (expected.month, expected.day):
                # Allow the teaser to be the next Saturday on/after today if a week was skipped
                # only when it is still a single upcoming Saturday, not a later chapter.
                upcoming = today
                while upcoming.weekday() != 5:
                    upcoming += dt.timedelta(days=1)
                if teaser_md != (upcoming.month, upcoming.day):
                    report.fail(
                        "series teaser date "
                        f"{month}/{day} is not next week after {latest.isoformat()} "
                        f"(expected {expected.month}/{expected.day})"
                    )
        report.ok(f"series page previews only next week: {title} ({month}/{day})")
    else:
        report.ok("series page has no next-week teaser (allowed when the private TOC is absent)")

    h2_titles = [html_mod.unescape(re.sub("<[^>]+>", "", t)).strip() for t in H2_RE.findall(html)]
    extra = [t for t in h2_titles if t not in published_titles]
    if extra:
        report.fail(
            "series page lists chapter titles that are not published posts: "
            + "; ".join(extra)
        )
    else:
        report.ok(f"series page lists only {len(h2_titles)} published chapter titles")

    if "<table" in html.lower() or TOC_ROW_RE.search(html) or WEEK_CODE_RE.search(html):
        report.fail("series page exposes a week-by-week table of contents")
    else:
        report.ok("series page does not expose a full chapter table")

    leaked = []
    for path in iter_published_files(blog_dir):
        text = path.read_text(encoding="utf-8")
        if TOC_ROW_RE.search(text) or WEEK_CODE_RE.search(text):
            leaked.append(rel(path, root))
        if path != series_page and ("下週：" in text or "series-teaser" in text):
            leaked.append(rel(path, root) + " (teaser outside series page)")
    if leaked:
        for item in leaked:
            report.fail(f"unpublished chapter planning leaked into {item}")
    else:
        report.ok("no unpublished week codes or extra teasers in published output")

    future_or_draft = []
    for post in posts:
        if not post["url_path"]:
            continue
        published_path = blog_dir / post["url_path"]
        if post["draft"] and published_path.is_file():
            future_or_draft.append(f"draft post published: {post['url_path']}")
        if post["date"] and post["date"] > today and published_path.is_file():
            future_or_draft.append(
                f"future-dated post published: {post['url_path']} ({post['date_str']})"
            )
        if (
            not post["draft"]
            and post["date"]
            and post["date"] <= today
            and not published_path.is_file()
        ):
            future_or_draft.append(f"published source missing HTML: {post['url_path']}")
    if future_or_draft:
        for item in future_or_draft:
            report.fail(item)
    else:
        report.ok("draft and future-dated posts are not exposed in published output")


def check_private_planning_docs(repo: Path, report: Report) -> None:
    hits = []
    for path in repo.rglob("*"):
        if not path.is_file():
            continue
        if any(part in {".git", "node_modules"} for part in path.parts):
            continue
        name = path.name.lower()
        if name in PRIVATE_NAMES or name == "handoff.md":
            hits.append(str(path.relative_to(repo)))
            continue
        if path.suffix.lower() in {".md", ".txt", ".csv"} and path.stat().st_size < 500_000:
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            rows = TOC_ROW_RE.findall(text)
            if len(rows) >= 8:
                hits.append(f"{path.relative_to(repo)} ({len(rows)} TOC rows)")
    if hits:
        for item in hits:
            report.fail(f"private series planning material committed: {item}")
    else:
        report.ok("full 52-week table of contents is not committed in this repo")


def check_build(repo: Path, report: Report) -> Path | None:
    src = repo / "blog-src"
    if not (src / "package.json").is_file():
        report.fail("blog-src/package.json missing; cannot build")
        return None

    tmp = Path(tempfile.mkdtemp(prefix="blog-check-build-"))
    work = tmp / "repo"
    shutil.copytree(
        repo,
        work,
        ignore=shutil.ignore_patterns(".git", "node_modules", ".scratch"),
    )
    env = os.environ.copy()
    # CI and this checker must not depend on the private planning doc.
    env.pop("DRONE_TOC_PATH", None)
    try:
        subprocess.run(
            ["npm", "ci"],
            cwd=work / "blog-src",
            check=True,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        built = subprocess.run(
            ["npm", "run", "build"],
            cwd=work / "blog-src",
            check=True,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        report.ok("blog build succeeded: " + built.stdout.strip().splitlines()[-1])
        return work / "blog"
    except subprocess.CalledProcessError as exc:
        output = (exc.stdout or "")[-2000:]
        report.fail(f"blog build failed ({exc.returncode}): {output}")
        shutil.rmtree(tmp, ignore_errors=True)
        return None
    except FileNotFoundError:
        report.fail("npm is required to build the blog")
        shutil.rmtree(tmp, ignore_errors=True)
        return None


def strip_teaser(html: str) -> str:
    return TEASER_RE.sub("", html)


def check_output_matches_source(committed: Path, rebuilt: Path, report: Report) -> None:
    committed_files = {
        p.relative_to(committed) for p in committed.rglob("*") if p.is_file()
    }
    rebuilt_files = {p.relative_to(rebuilt) for p in rebuilt.rglob("*") if p.is_file()}
    missing = sorted(committed_files - rebuilt_files)
    extra = sorted(rebuilt_files - committed_files)
    drift = []
    series_rel = Path("series/drone/index.html")
    for rel_path in sorted(committed_files & rebuilt_files):
        left = (committed / rel_path).read_bytes()
        right = (rebuilt / rel_path).read_bytes()
        if left == right:
            continue
        if rel_path == series_rel:
            left_txt = strip_teaser(left.decode("utf-8"))
            right_txt = strip_teaser(right.decode("utf-8"))
            if left_txt == right_txt:
                continue
        drift.append(str(rel_path))
    if missing or extra or drift:
        for item in missing:
            report.fail(f"committed blog file missing after rebuild: {item}")
        for item in extra:
            report.fail(f"rebuild produced uncommitted blog file: {item}")
        for item in drift:
            report.fail(f"committed /blog drifted from source rebuild: {item}")
    else:
        report.ok("committed /blog matches a clean rebuild from blog-src (teaser ignored without private TOC)")


def run_checks(
    repo: Path,
    blog_dir: Path,
    report: Report,
    *,
    source_posts: list[dict],
    today: dt.date,
    check_private: bool,
) -> None:
    check_ga(blog_dir, repo, report)
    check_comments_and_todos(blog_dir, repo, report)
    check_unpublished_titles(blog_dir, source_posts, repo, report, today)
    if check_private:
        check_private_planning_docs(repo, report)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check drone blog publishing rules.")
    parser.add_argument("--root", type=Path, default=None, help="Repository root")
    parser.add_argument(
        "--blog-dir",
        type=Path,
        default=None,
        help="Published blog directory to check (default: <root>/blog)",
    )
    parser.add_argument(
        "--build",
        action="store_true",
        help="Rebuild the blog in a temp copy, then check committed and rebuilt output",
    )
    parser.add_argument(
        "--today",
        default=None,
        help="Override today's date (YYYY-MM-DD) in America/Los_Angeles",
    )
    args = parser.parse_args(argv)

    start = args.root or Path.cwd()
    repo = args.root.resolve() if args.root else repo_root_from(start)
    blog_dir = (args.blog_dir or (repo / "blog")).resolve()
    today = dt.date.fromisoformat(args.today) if args.today else today_la()
    posts = load_source_posts(repo / "blog-src" / "content" / "posts")

    report = Report()
    report.info(f"repo={repo}")
    report.info(f"blog={blog_dir}")
    report.info(f"today(America/Los_Angeles)={today.isoformat()}")

    if not blog_dir.is_dir():
        report.fail(f"blog directory not found: {blog_dir}")
        print(f"\n{len(report.fails)} FAIL")
        return 1

    scratch = args.blog_dir is not None
    run_checks(
        repo,
        blog_dir,
        report,
        source_posts=posts,
        today=today,
        check_private=not scratch,
    )

    rebuilt = None
    tmp_root = None
    if args.build:
        rebuilt = check_build(repo, report)
        if rebuilt and rebuilt.is_dir():
            tmp_root = rebuilt.parents[1]  # <tmp>/repo/blog
            report.info(f"rebuilt blog={rebuilt}")
            run_checks(
                repo,
                rebuilt,
                report,
                source_posts=posts,
                today=today,
                check_private=False,
            )
            if not scratch:
                check_output_matches_source(blog_dir, rebuilt, report)

    print()
    if tmp_root:
        shutil.rmtree(tmp_root, ignore_errors=True)
    if report.fails:
        print(f"{len(report.fails)} FAIL, {len(report.passes)} PASS")
        return 1
    print(f"0 FAIL, {len(report.passes)} PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
