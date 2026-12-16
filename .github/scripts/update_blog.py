"""Rewrite the section between the BLOG-POST-LIST markers in README.md from the site's RSS feed."""
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

FEED_URL = "https://www.keeganpatton.dev/feed.xml"
README = Path("README.md")
LIMIT = 5
START, END = "<!-- BLOG-POST-LIST:START -->", "<!-- BLOG-POST-LIST:END -->"


def fetch_posts():
    req = urllib.request.Request(FEED_URL, headers={"User-Agent": "profile-readme-updater"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        root = ET.fromstring(resp.read())
    posts = []
    for item in root.iterfind("./channel/item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub = item.findtext("pubDate")
        date = parsedate_to_datetime(pub) if pub else None
        if title and link:
            posts.append((date, title, link))
    posts.sort(key=lambda p: p[0].timestamp() if p[0] else 0, reverse=True)
    return posts[:LIMIT]


def main():
    posts = fetch_posts()
    if not posts:
        sys.exit("No posts found in feed; leaving README untouched.")
    lines = [
        f"- [{title}]({link})" + (f" <sub>{date:%b %d, %Y}</sub>" if date else "")
        for date, title, link in posts
    ]
    block = f"{START}\n" + "\n".join(lines) + f"\n{END}"
    text = README.read_text()
    new, n = re.subn(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    if n != 1:
        sys.exit("BLOG-POST-LIST markers not found exactly once in README.md")
    if new != text:
        README.write_text(new)


if __name__ == "__main__":
    main()
