#!/usr/bin/env python3
"""Fails when a page of the built site links to a page or heading that is not there."""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SITE = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")


class Page(HTMLParser):
    def __init__(self, path: Path):
        super().__init__()
        self.links: list[str] = []
        self.ids: set[str] = set()
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        found = dict(attrs)
        self.ids.update(filter(None, [found.get("id")]))
        self.links.extend(filter(None, [found.get("href"), found.get("src")]))


def file_of(page: Path, path: str) -> Path:
    if not path:
        return page
    target = SITE / path.lstrip("/") if path.startswith("/") else page.parent / path
    return target / "index.html" if path.endswith("/") else target


def broken(page: Path, link: str, pages: dict[Path, Page]) -> bool:
    url = urlsplit(link)
    if url.scheme or url.netloc:
        return False
    target = file_of(page, unquote(url.path)).resolve()
    if not target.is_file():
        return True
    return bool(url.fragment) and target in pages and url.fragment not in pages[target].ids


pages = {path.resolve(): Page(path) for path in SITE.rglob("*.html")}
if not pages:
    sys.exit(f"No pages in {SITE}: build the site first")
failures = [f"{page.relative_to(SITE.resolve())}: {link}" for page, content in pages.items() for link in content.links if broken(page, link, pages)]
print("\n".join(failures) or f"{len(pages)} pages, every link works")
sys.exit(bool(failures))
