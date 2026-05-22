"""Orchestrator: blog post -> N channel variants -> review queue."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Iterable

from blog_loader import BlogPost, load as load_post
from channels import (
    Channel,
    ChannelOutput,
    FacebookChannel,
    InstagramChannel,
    LinkedInChannel,
    TwitterChannel,
)
from llm import LLM, get_llm


def default_channels(prompts_dir: Path) -> list[Channel]:
    return [
        LinkedInChannel(prompts_dir),
        TwitterChannel(prompts_dir),
        InstagramChannel(prompts_dir),
        FacebookChannel(prompts_dir),
    ]


def fanout_post(*,
                  post: BlogPost,
                  channels: Iterable[Channel],
                  llm: LLM) -> list[ChannelOutput]:
    out: list[ChannelOutput] = []
    for ch in channels:
        system = ch.system_prompt()
        user = ch.user_prompt(post.title, post.body, post.url)
        raw = llm.adapt(system=system, user=user)
        rendered = ch.render(raw, post_url=post.url)
        issues = ch.check(rendered)
        out.append(ChannelOutput(
            channel=ch.name,
            raw_llm_output=raw,
            rendered=rendered,
            issues=issues,
            metadata={"post_slug": post.slug, "post_title": post.title},
        ))
    return out


def write_review_queue(outputs: list[ChannelOutput], *, output_dir: Path,
                         post: BlogPost) -> Path:
    """Write one JSON per variant + an index file. Returns the index path."""
    output_dir.mkdir(parents=True, exist_ok=True)
    index_entries = []
    for variant in outputs:
        filename = f"{post.slug}__{variant.channel}.json"
        record = {
            "variant_id": f"{post.slug}_{variant.channel}",
            "post_slug": post.slug,
            "post_title": post.title,
            "channel": variant.channel,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "status": "passed" if variant.passed else "needs_review",
            "rendered": variant.rendered,
            "issues": [
                {"severity": i.severity, "code": i.code, "message": i.message}
                for i in variant.issues
            ],
        }
        (output_dir / filename).write_text(
            json.dumps(record, indent=2), encoding="utf-8")
        index_entries.append({
            "variant_id": record["variant_id"],
            "channel": variant.channel,
            "status": record["status"],
            "issue_count": len(variant.issues),
            "file": filename,
        })

    index = {
        "post_slug": post.slug,
        "post_title": post.title,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "variants": index_entries,
    }
    index_path = output_dir / f"{post.slug}__INDEX.json"
    index_path.write_text(json.dumps(index, indent=2), encoding="utf-8")
    return index_path


def run(*, post_paths: list[Path], prompts_dir: Path, output_dir: Path) -> dict:
    summary = {"posts": []}
    for p in post_paths:
        post = load_post(p)
        llm = get_llm(post_title=post.title, post_body=post.body)
        outs = fanout_post(post=post,
                            channels=default_channels(prompts_dir),
                            llm=llm)
        idx = write_review_queue(outs, output_dir=output_dir, post=post)
        summary["posts"].append({
            "post": post.slug,
            "index": str(idx.relative_to(output_dir.parent)),
            "passing": sum(1 for o in outs if o.passed),
            "needs_review": sum(1 for o in outs if not o.passed),
        })
    return summary
