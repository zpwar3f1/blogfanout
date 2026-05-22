"""Per-channel adapter Protocol + result types."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class QualityIssue:
    severity: str  # "error" | "warn"
    code: str
    message: str


@dataclass
class ChannelOutput:
    channel: str
    raw_llm_output: str
    rendered: str           # what would actually be posted
    issues: list[QualityIssue] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return not any(i.severity == "error" for i in self.issues)


def load_prompt(channel: str, prompts_dir: Path) -> str:
    """Compose base voice + channel-specific prompt."""
    base = (prompts_dir / "base_voice.md").read_text(encoding="utf-8")
    channel_text = (prompts_dir / f"{channel}.md").read_text(encoding="utf-8")
    return f"{base}\n\n---\n\n{channel_text}"


_HASHTAG = re.compile(r"#\w+")


def count_hashtags(text: str) -> int:
    return len(_HASHTAG.findall(text))


class Channel:
    """Base class — subclasses implement render + check."""
    name: str = "base"

    def __init__(self, prompts_dir: Path):
        self.prompts_dir = prompts_dir

    def system_prompt(self) -> str:
        return load_prompt(self.name, self.prompts_dir)

    def user_prompt(self, post_title: str, post_body: str, post_url: str = "") -> str:
        return (
            f"Blog post to adapt:\n\n"
            f"Title: {post_title}\n"
            f"URL:   {post_url}\n\n"
            f"---\n\n"
            f"{post_body}"
        )

    def render(self, llm_output: str, *, post_url: str = "") -> str:
        """Subclass-specific final rendering (may modify the LLM output)."""
        return llm_output.strip()

    def check(self, rendered: str) -> list[QualityIssue]:
        """Subclass-specific quality checks."""
        return []
