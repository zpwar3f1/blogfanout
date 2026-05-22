"""Write 3 mock blog posts to data/posts/."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTS_DIR = ROOT / "data" / "posts"
POSTS_DIR.mkdir(parents=True, exist_ok=True)


POSTS = [
    (
        "fewer-meetings-more-output.md",
        """---
slug: fewer-meetings-more-output
title: Fewer Meetings, More Output
author: Jamie Reyes
summary: How removing one weekly standing meeting saved each team 4 hours a week.
url: https://example.com/blog/fewer-meetings-more-output
---

# Fewer Meetings, More Output

We tracked time saved across 14 client engagements last quarter after we
helped each team cut one recurring meeting from their calendar. The
average team got back 4 hours per person per week.

## Why this works

The biggest gains weren't from the meeting time itself. They were from
the prep, the post-meeting follow-ups, and the context switching that
the meeting imposed on the rest of the day.

When we asked teams what they replaced it with, the answer was
boringly consistent: a shared doc updated once a day, a quick async
status post, or — most often — nothing.

## What to try

- Pick one recurring meeting on your calendar that you'd describe as
  "status" or "alignment."
- Ask the organizer to cancel it for two weeks.
- Replace it with a one-paragraph daily update in your team's main channel.

If the world ends, you can put the meeting back.
""",
    ),
    (
        "stop-summarizing-meetings.md",
        """---
slug: stop-summarizing-meetings
title: Stop Summarizing Meetings After They End
author: Jamie Reyes
summary: The brief you write *before* a meeting matters more than the recap.
url: https://example.com/blog/stop-summarizing-meetings
---

# Stop Summarizing Meetings After They End

The recap is the wrong artifact. By the time someone reads it, the
decisions are already made (or worse, already drifting).

The artifact that actually matters is the brief written *before* the
meeting — the one-pager that says: here's the question, here's what we
already know, here's what I'm proposing, here's what I need from you.

If you write that, the meeting takes 15 minutes. If you don't, it takes
45 and produces a recap that nobody reads.

## A test

Look at your last five recurring meetings. How many had a written brief
sent at least 24 hours in advance? If the answer is fewer than four,
that's your highest-leverage change for next week.
""",
    ),
    (
        "automation-isnt-replacement.md",
        """---
slug: automation-isnt-replacement
title: Automation Isn't Replacement
author: Jamie Reyes
summary: The teams that get the most out of automation aren't the ones who fire people.
url: https://example.com/blog/automation-isnt-replacement
---

# Automation Isn't Replacement

The pitch "this AI tool replaces your VA" sells, but the teams who
actually get a lot out of automation are the ones who *don't* lay
anyone off. They take the time the automation gave them and aim it at
work the human is uniquely good at — customer calls, judgment, the
weird cases the bot can't handle.

We tracked outcomes at six small businesses that installed the same
hiring-pipeline automation. Three of them used it to reduce headcount.
Three used it to free up time. A year in, the time-redirecting group
had higher retention and higher revenue per employee.

The lesson isn't "don't lay people off." It's that the value of
automation compounds when you put the recovered hours into the highest-
leverage human work — not when you treat them as savings.
""",
    ),
]


for filename, content in POSTS:
    (POSTS_DIR / filename).write_text(content, encoding="utf-8")

print(f"Wrote {len(POSTS)} blog posts to {POSTS_DIR}")
