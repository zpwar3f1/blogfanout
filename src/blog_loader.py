"""Parse a blog post (markdown + simple frontmatter)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BlogPost:
    slug: str
    title: str
    author: str
    summary: str
    url: str
    body: str   # markdown without frontmatter


def load(path: Path) -> BlogPost:
    raw = path.read_text(encoding="utf-8")
    fm: dict = {}
    body = raw
    if raw.startswith("---"):
        end = raw.find("---", 3)
        if end > 0:
            for line in raw[3:end].strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    fm[k.strip()] = v.strip().strip('"')
            body = raw[end + 3:].lstrip("\n")

    return BlogPost(
        slug=fm.get("slug", path.stem),
        title=fm.get("title", path.stem),
        author=fm.get("author", "Unknown"),
        summary=fm.get("summary", ""),
        url=fm.get("url", ""),
        body=body,
    )
