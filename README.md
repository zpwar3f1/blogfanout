# BlogFanout — Blog-to-Social Fan-Out

n8n workflow that turns every new blog post into channel-ready posts across LinkedIn, Twitter/X, Instagram, and Facebook — with brand voice preserved per channel and a human review queue before publish.

## What this repo demonstrates

The orchestration runs in **n8n** as a workflow triggered by the blog's RSS feed. The defensible piece — the per-channel prompt strategy and quality checks — runs as a Python service that n8n calls via HTTP. The same Python module also runs standalone for testing and offline drafting.

## Architecture

```mermaid
graph LR
  RSS[Blog RSS<br/>or webhook] --> N8N1[n8n: trigger]
  N8N1 --> SVC[Fan-out service]
  SVC --> CLAUDE[Claude API:<br/>4 parallel calls]
  CLAUDE --> CHECK[Per-channel<br/>quality checks]
  CHECK --> QUEUE[(Review queue)]
  QUEUE --> APPROVE{Human<br/>approval}
  APPROVE -->|approved| N8N2[n8n:<br/>publish]
  N8N2 --> LI[LinkedIn]
  N8N2 --> TW[Twitter/X]
  N8N2 --> IG[Instagram]
  N8N2 --> FB[Facebook]

  subgraph "This repo"
    SVC
    CLAUDE
    CHECK
  end
```

## Channels supported

| Channel | Format | Constraints enforced |
| --- | --- | --- |
| **LinkedIn** | Long-form post (200–600 words) | Char count, hashtag ≤ 3, no link shorteners |
| **Twitter/X** | Thread of 4–8 tweets | Each tweet ≤ 280 chars, total within 4–8 tweets, thread numbering |
| **Instagram** | Caption + hashtags | ≤ 2200 chars, 5–15 hashtags, first line is hook ≤ 125 chars |
| **Facebook** | Mid-form post (60–400 words) | Char count, optional link card description |

Each channel has its own prompt template and post-LLM quality checks. Failing the quality check sends the variant back to Claude with a retry hint.

## Prompt strategy

Three layers in every prompt:

1. **System** — brand voice + writing style + content rules.
2. **Few-shot exemplars** — 1-2 examples of past posts that nailed the voice (per channel).
3. **Task** — the blog post + the specific channel's format requirements.

This keeps the voice consistent across channels while letting the format vary. The exemplars live in `prompts/exemplars/` and are easy to swap per client.

## Layout

```
blogfanout/
  README.md
  prompts/
    base_voice.md            # The brand voice description
    linkedin.md              # Channel-specific prompt
    twitter.md
    instagram.md
    facebook.md
    exemplars/               # Few-shot examples per channel
  src/
    blog_loader.py           # Parse the blog post (markdown + frontmatter)
    llm.py                   # Claude API wrapper (live + mock)
    fanout.py                # Orchestrator
    channels/
      base.py                # Channel Protocol
      linkedin.py
      twitter.py
      instagram.py
      facebook.py
  data/
    posts/                   # Mock blog posts to fan out
    output/                  # Review queue + per-variant JSON
  scripts/
    run_fanout.py
    seed_posts.py
  tests/
    test_channels.py
    test_fanout.py
```

## Quick start (one click)

- **Windows**: double-click `start.bat`
- **Mac / Linux**: `chmod +x start.sh && ./start.sh`

Creates a virtual env, installs deps, generates 3 mock posts, fans out across 4 channels (12 variants total).

## Manual run

```powershell
python -m pip install -r requirements.txt
python scripts\seed_posts.py
python scripts\run_fanout.py
```

By default the demo uses a **MockLLM** so it runs offline. Drop your `ANTHROPIC_API_KEY` and `LLM_MODE=live` to hit the real Claude API.

## Going live in n8n

| n8n node | What it does |
| --- | --- |
| **RSS Feed Read** or **Webhook** | Fires when a new blog post is detected / published |
| **HTTP Request** | POST blog markdown to this repo's `/fanout` endpoint |
| **Function** | Branch on quality-check result; failing variants go back to the LLM with a hint |
| **Set / Item Lists** | Pivot one input post into N channel variants |
| **Notion** / **Airtable** | Write each variant to the review queue table |
| **HTTP Request** × N | After human approval, publish to each platform's API |

The Python service is the smart part; n8n is the wiring.

## Status

- Channel formatters + quality checks for 4 channels: built + tested
- Prompt templates with brand-voice anchoring: written
- Claude API integration shape with `MockLLM` fallback: built
- Fan-out orchestrator with parallel channel calls: built
- Review queue output (one JSON per variant + summary index): built
- 3 mock blog posts: written
- 7 tests passing
