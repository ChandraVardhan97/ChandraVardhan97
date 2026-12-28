"""Refresh the "Latest writing" list in README.md from the site's RSS feed.

If the feed can't be read, the script fails and leaves README.md as it was.
"""
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

SITE = "https://chandubodduluri.com/"
FEED = SITE + "rss.xml"
COUNT = 4
README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- writing:start -->", "<!-- writing:end -->"


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "profile-readme-updater"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def render(feed):
    posts = []
    for item in ET.fromstring(feed).iter("item"):
        title = " ".join((item.findtext("title") or "").split())
        link = (item.findtext("link") or "").strip()
        date = parsedate_to_datetime(item.findtext("pubDate"))
        if title and link.startswith(SITE):
            posts.append((date, title, link))
    if not posts:
        sys.exit("The feed has no posts. README.md was not changed.")
    posts.sort(reverse=True)
    rows = [
        f'- <a href="{html.escape(link)}">{html.escape(title)}</a>, {date:%b %Y}'
        for date, title, link in posts[:COUNT]
    ]
    return "\n".join(rows)


def main():
    readme = README.read_text(encoding="utf-8")
    pattern = re.compile(f"{re.escape(START)}.*?{re.escape(END)}", re.S)
    if len(pattern.findall(readme)) != 1:
        sys.exit("README.md must contain the writing markers exactly once.")
    block = f"{START}\n{render(fetch(FEED))}\n{END}"
    README.write_text(pattern.sub(lambda _: block, readme), encoding="utf-8")


if __name__ == "__main__":
    main()
