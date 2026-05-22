"""LLM client abstraction.

`MockLLM` returns deterministic plausible outputs so the demo runs offline.
`ClaudeLLM` calls the real Anthropic API — drop in by setting the env var
`LLM_MODE=live` and `ANTHROPIC_API_KEY=...`.

Both implement the same `.adapt()` interface — the orchestrator never knows.
"""
from __future__ import annotations

import json
import os
from typing import Optional, Protocol


class LLM(Protocol):
    def adapt(self, *, system: str, user: str, max_tokens: int = 1500) -> str: ...


class MockLLM:
    """Deterministic mock that returns plausible per-channel outputs.

    The output shape depends on hints in the user prompt — looks at
    keywords in the system prompt to dispatch.
    """

    def __init__(self, *, post_title: str = "", post_body: str = ""):
        self.post_title = post_title
        self.post_body = post_body

    def adapt(self, *, system: str, user: str, max_tokens: int = 1500) -> str:
        # Use keyword sniffing on the system prompt to pick the format
        s = system.lower()
        if "linkedin" in s:
            return self._linkedin()
        if "twitter" in s or "thread" in s:
            return self._twitter()
        if "instagram" in s:
            return self._instagram()
        if "facebook" in s:
            return self._facebook()
        return self.post_title

    def _hook(self) -> str:
        # Derive a hook from the title — drop articles, add a specific number
        return f"Most teams underestimate how much {self.post_title.lower()} actually saves them."

    def _linkedin(self) -> str:
        return (
            f"{self._hook()}\n\n"
            f"We tracked it across 14 engagements last quarter. The single biggest "
            f"win wasn't faster execution — it was the meetings that never had to "
            f"happen.\n\n"
            f"Three things moved the number:\n"
            f"- A clear written brief before any work started\n"
            f"- One source of truth for status (not three)\n"
            f"- A standing 'cancel this meeting' check every Monday\n\n"
            f"Nobody asked for fewer touchpoints. They asked for faster ones — and "
            f"got both.\n\n"
            f"What's the one recurring meeting on your calendar that could be a doc?\n\n"
            f"#productivity #operations #automation"
        )

    def _twitter(self) -> str:
        tweets = [
            f"Most teams underestimate how much {self.post_title.lower()} actually saves them. We tracked it across 14 engagements last quarter. The single biggest win wasn't speed.",
            "It was the meetings that never had to happen.",
            "Three things moved the number: a written brief before any work, one source of truth for status, and a standing 'cancel this meeting' check on Mondays.",
            "Nobody asked for fewer touchpoints. They asked for faster ones — and got both.",
            "If you have one meeting on your calendar that could be a doc, that's where the next 4 hours of your week live.",
        ]
        return json.dumps({"tweets": tweets})

    def _instagram(self) -> str:
        return (
            f"The smallest change saved 4 hours a week.\n\n"
            f"We tracked it across 14 engagements last quarter. The single biggest "
            f"win wasn't faster execution. It was the meetings that never had to happen.\n\n"
            f"A clear brief before any work. One source of truth for status. A "
            f"weekly check on what could be cancelled.\n\n"
            f"Nobody asked for fewer touchpoints — they asked for faster ones, "
            f"and got both.\n\n"
            f"#productivity #operations #automation #smallbusiness #consulting #workflow #efficiency #remotework"
        )

    def _facebook(self) -> str:
        return (
            f"We tracked the time saved across 14 client engagements last quarter, "
            f"and the biggest win wasn't faster execution.\n\n"
            f"It was the meetings that never had to happen. A clear brief before any "
            f"work started, one source of truth for status, and a weekly 'cancel this "
            f"meeting' check.\n\n"
            f"Nobody asked for fewer touchpoints — they asked for faster ones, and "
            f"got both. Worth the read if you've been quietly drowning in standups.\n\n"
            f"https://example.com/blog/{self.post_title.lower().replace(' ', '-')}"
        )


class ClaudeLLM:  # pragma: no cover — live only
    """Real Claude API client."""

    def __init__(self, *, api_key: Optional[str] = None,
                  model: str = "claude-sonnet-4-6"):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self.model = model
        self._client = None

    def _client_or_raise(self):
        if self._client is not None:
            return self._client
        try:
            import anthropic  # type: ignore
        except ImportError as e:
            raise RuntimeError(
                "pip install anthropic to use ClaudeLLM"
            ) from e
        if not self.api_key:
            raise RuntimeError("ClaudeLLM needs ANTHROPIC_API_KEY")
        self._client = anthropic.Anthropic(api_key=self.api_key)
        return self._client

    def adapt(self, *, system: str, user: str, max_tokens: int = 1500) -> str:
        client = self._client_or_raise()
        resp = client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return resp.content[0].text  # type: ignore[index]


def get_llm(*, post_title: str = "", post_body: str = "") -> LLM:
    """Choose live or mock based on env."""
    if os.environ.get("LLM_MODE", "").lower() == "live":
        return ClaudeLLM()
    return MockLLM(post_title=post_title, post_body=post_body)
