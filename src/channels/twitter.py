from __future__ import annotations

import json

from .base import Channel, QualityIssue


class TwitterChannel(Channel):
    name = "twitter"

    def render(self, llm_output: str, *, post_url: str = "") -> str:
        # Expected JSON: {"tweets": ["...", "..."]}
        try:
            data = json.loads(llm_output)
            tweets = data["tweets"]
            return "\n---\n".join(tweets)
        except Exception:
            # If the LLM returned a plain string, treat each blank-line block as a tweet
            return llm_output.strip()

    def check(self, rendered: str) -> list[QualityIssue]:
        issues: list[QualityIssue] = []
        tweets = [t.strip() for t in rendered.split("\n---\n") if t.strip()]
        n = len(tweets)
        if n < 4:
            issues.append(QualityIssue("error", "too_few_tweets", f"{n} tweet(s); need 4-8."))
        elif n > 8:
            issues.append(QualityIssue("warn", "too_many_tweets", f"{n} tweets; aim for 4-8."))
        for i, t in enumerate(tweets):
            if len(t) > 280:
                issues.append(QualityIssue("error", "tweet_too_long",
                                            f"Tweet {i+1} is {len(t)} chars (>280)."))
        return issues
