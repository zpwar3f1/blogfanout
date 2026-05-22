from __future__ import annotations

from .base import Channel, QualityIssue, count_hashtags


class FacebookChannel(Channel):
    name = "facebook"

    def render(self, llm_output: str, *, post_url: str = "") -> str:
        text = llm_output.strip()
        # Ensure the blog URL is present at the end (idempotent — only append if missing)
        if post_url and post_url not in text:
            text = text.rstrip() + "\n\n" + post_url
        return text

    def check(self, rendered: str) -> list[QualityIssue]:
        issues: list[QualityIssue] = []
        word_count = len(rendered.split())
        if word_count < 60:
            issues.append(QualityIssue("error", "too_short", f"FB post is {word_count} words; need 60-400."))
        if word_count > 400:
            issues.append(QualityIssue("warn", "too_long", f"FB post is {word_count} words; aim for 60-400."))

        tags = count_hashtags(rendered)
        if tags > 0:
            issues.append(QualityIssue("warn", "hashtags_present",
                                        "Facebook deranks hashtag-heavy posts; consider removing."))
        return issues
