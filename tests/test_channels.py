"""Per-channel quality check tests."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from channels import LinkedInChannel, TwitterChannel, InstagramChannel, FacebookChannel  # noqa: E402


PROMPTS = ROOT / "prompts"


def test_linkedin_flags_too_short():
    ch = LinkedInChannel(PROMPTS)
    issues = ch.check("Hi there. Short post. " * 5)
    codes = {i.code for i in issues}
    assert "too_short" in codes


def test_linkedin_flags_too_many_hashtags():
    ch = LinkedInChannel(PROMPTS)
    text = " ".join(["word"] * 250)  # plenty long
    text += " #a #b #c #d"
    issues = ch.check(text)
    codes = {i.code for i in issues}
    assert "too_many_hashtags" in codes


def test_twitter_validates_thread_length():
    ch = TwitterChannel(PROMPTS)
    rendered = ch.render('{"tweets": ["one", "two"]}')
    issues = ch.check(rendered)
    assert any(i.code == "too_few_tweets" for i in issues)


def test_twitter_flags_overlong_tweet():
    long_tweet = "x" * 281
    rendered = "first\n---\n" + long_tweet + "\n---\nthird\n---\nfourth"
    ch = TwitterChannel(PROMPTS)
    issues = ch.check(rendered)
    assert any(i.code == "tweet_too_long" for i in issues)


def test_instagram_flags_url():
    ch = InstagramChannel(PROMPTS)
    text = "Hook\n\nBody body body.\n\n" + " ".join(f"#tag{i}" for i in range(8))
    text += "\nhttps://example.com/post"
    issues = ch.check(text)
    assert any(i.code == "url_in_caption" for i in issues)


def test_facebook_appends_url_idempotently():
    ch = FacebookChannel(PROMPTS)
    body = "This is a great post. " * 20
    rendered = ch.render(body, post_url="https://example.com/x")
    assert rendered.endswith("https://example.com/x")
    # Calling render again should not duplicate the URL
    rendered2 = ch.render(rendered, post_url="https://example.com/x")
    assert rendered2.count("https://example.com/x") == 1


def test_facebook_flags_hashtags():
    ch = FacebookChannel(PROMPTS)
    body = "Post. " * 50 + " #hashtag"
    issues = ch.check(body)
    assert any(i.code == "hashtags_present" for i in issues)
