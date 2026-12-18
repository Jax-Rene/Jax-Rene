#!/usr/bin/env python3
"""Fetch latest blog posts from RSS and update README.md in place."""

from email.utils import parsedate_to_datetime
from pathlib import Path
import re
import urllib.request
import xml.etree.ElementTree as ET

RSS_URL = "https://blog.jaxrene.dev/rss.xml"
MAX_POSTS = 5
README_PATH = Path(__file__).resolve().parent.parent / "README.md"
START_MARKER = "<!-- BLOG-POST-LIST:START -->"
END_MARKER = "<!-- BLOG-POST-LIST:END -->"


def fetch_posts(url: str, limit: int) -> list[str]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Jax-Rene-Profile-Sync/1.0"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        xml_bytes = resp.read()

    root = ET.fromstring(xml_bytes)
    lines: list[str] = []
    for item in root.findall(".//item")[:limit]:
        title = (item.findtext("title") or "").strip().replace("[", r"\[").replace("]", r"\]")
        link = (item.findtext("link") or "").strip()
        pub_raw = (item.findtext("pubDate") or "").strip()
        date_str = ""
        if pub_raw:
            try:
                date_str = parsedate_to_datetime(pub_raw).strftime("%Y-%m-%d")
            except Exception:
                date_str = ""
        if title and link:
            suffix = f" — `{date_str}`" if date_str else ""
            lines.append(f"- [{title}]({link}){suffix}")
    return lines


def main() -> None:
    posts = fetch_posts(RSS_URL, MAX_POSTS)
    if not posts:
        raise SystemExit("No posts parsed from RSS feed; aborting update.")

    content = README_PATH.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        re.DOTALL,
    )
    if not pattern.search(content):
        raise SystemExit("Blog post list markers not found in README.md.")

    replacement = f"{START_MARKER}\n" + "\n".join(posts) + f"\n{END_MARKER}"
    updated = pattern.sub(replacement, content, count=1)

    if updated != content:
        README_PATH.write_text(updated, encoding="utf-8")
        print("Updated README.md with latest blog posts.")
    else:
        print("README.md is already up to date.")


if __name__ == "__main__":
    main()
