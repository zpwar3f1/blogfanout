"""End-to-end fan-out demo."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fanout import run  # noqa: E402


def main() -> None:
    posts_dir = ROOT / "data" / "posts"
    output_dir = ROOT / "data" / "output"
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    post_paths = sorted(posts_dir.glob("*.md"))
    if not post_paths:
        print("No blog posts found in data/posts/. Run scripts/seed_posts.py first.")
        return

    summary = run(post_paths=post_paths,
                   prompts_dir=ROOT / "prompts",
                   output_dir=output_dir)

    print("=" * 64)
    print("BlogFanout — review queue summary")
    print("=" * 64)
    for entry in summary["posts"]:
        print(f"  {entry['post']:35s}  passing={entry['passing']}  needs_review={entry['needs_review']}")
    print()
    print(f"Per-variant JSON files written to {output_dir.relative_to(ROOT)}")
    print("Each variant file has: rendered text, issues, and post metadata.")
    print()
    print("Sample (first LinkedIn variant) —")
    sample = next(iter(output_dir.glob("*linkedin.json")))
    rec = json.loads(sample.read_text(encoding="utf-8"))
    print(f"  channel: {rec['channel']}  status: {rec['status']}")
    print()
    for line in rec["rendered"].splitlines():
        print(f"  {line}")


if __name__ == "__main__":
    main()
