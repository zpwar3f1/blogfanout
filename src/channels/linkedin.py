from __future__ import annotations

from .base import Channel, QualityIssue, count_hashtags


class LinkedInChannel(Channel):
    name = "linkedin"

    def check(self, rendered: str) -> list[QualityIssue]:
        issues: list[QualityIssue] = []
        word_count = len(rendered.split())
        if word_count < 200:
            issues.append(QualityIssue("error", "too_short", f"LinkedIn post is {word_count} words; need 200-600."))
        if word_count > 600:
            issues.append(QualityIssue("warn", "too_long", f"LinkedIn post is {word_count} words; aim for 200-600."))

        tags = count_hashtags(rendered)
        if tags > 3:
            issues.append(QualityIssue("error", "too_many_hashtags", f"{tags} hashtags; max is 3."))

        if "bit.ly" in rendered or "tinyurl" in rendered:
            issues.append(QualityIssue("error", "link_shortener", "LinkedIn deranks link-shortener URLs."))

        return issues
