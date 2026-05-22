from __future__ import annotations

from .base import Channel, QualityIssue, count_hashtags


class InstagramChannel(Channel):
    name = "instagram"

    def check(self, rendered: str) -> list[QualityIssue]:
        issues: list[QualityIssue] = []
        if len(rendered) > 2200:
            issues.append(QualityIssue("error", "too_long", f"Caption is {len(rendered)} chars (>2200)."))

        first_line = rendered.splitlines()[0] if rendered else ""
        if len(first_line) > 125:
            issues.append(QualityIssue("warn", "hook_too_long",
                                        f"Hook line is {len(first_line)} chars; aim ≤125 for feed preview."))

        tags = count_hashtags(rendered)
        if tags < 5:
            issues.append(QualityIssue("warn", "few_hashtags", f"Only {tags} hashtags; aim for 5-15."))
        if tags > 15:
            issues.append(QualityIssue("warn", "many_hashtags", f"{tags} hashtags; aim for 5-15."))

        if "http://" in rendered or "https://" in rendered:
            issues.append(QualityIssue("warn", "url_in_caption",
                                        "URL in caption isn't clickable on Instagram; consider 'link in bio'."))
        return issues
