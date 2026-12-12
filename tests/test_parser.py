"""Unit tests for Podcast RSS host email, activity, hosting & episode parser."""
from datetime import datetime, timezone

from src.parser import detect_hosting_platform, parse_rss_feed

SAMPLE_RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"
     xmlns:podcast="https://podcastindex.org/namespace/1.0">
  <channel>
    <title>AI Production Weekly</title>
    <link>https://aiproduction.example.net</link>
    <language>en-us</language>
    <generator>Transistor (https://transistor.fm)</generator>
    <description><![CDATA[<p>Practical LLM infrastructure. Sponsored by CloudGPU - use code AIWEEKLY.</p>]]></description>
    <itunes:author>Jane Founder</itunes:author>
    <itunes:explicit>no</itunes:explicit>
    <itunes:image href="https://cdn.aiproduction.example.net/cover.jpg"/>
    <itunes:owner>
      <itunes:name>Jane Founder</itunes:name>
      <itunes:email>Jane@AIProduction.io</itunes:email>
    </itunes:owner>
    <itunes:category text="Technology">
      <itunes:category text="Software"/>
    </itunes:category>
    <item>
      <title>Episode 42: Local Models</title>
      <link>https://aiproduction.example.net/ep42</link>
      <pubDate>Thu, 10 Dec 2026 12:00:00 GMT</pubDate>
      <itunes:duration>42:15</itunes:duration>
      <description>Deep dive into Ollama and vLLM.</description>
      <enclosure url="https://media.transistor.fm/ep42.mp3" length="12345" type="audio/mpeg"/>
      <podcast:transcript url="https://aiproduction.example.net/ep42.srt" type="application/srt"/>
    </item>
    <item>
      <title>Episode 41: Agents</title>
      <pubDate>Thu, 03 Dec 2026 12:00:00 GMT</pubDate>
      <enclosure url="https://media.transistor.fm/ep41.mp3" type="audio/mpeg"/>
    </item>
  </channel>
</rss>
"""

FALLBACK_RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
  <channel>
    <title>Dormant SaaS Show</title>
    <description>Hosted on Buzzsprout (support@buzzsprout.com). Pitch guests to booking@saasfounder.co!</description>
    <itunes:owner>
      <itunes:name>Alex Host</itunes:name>
      <itunes:email>noreply@buzzsprout.com</itunes:email>
    </itunes:owner>
    <item>
      <title>Old Episode</title>
      <pubDate>Mon, 01 Jan 2024 10:00:00 GMT</pubDate>
    </item>
  </channel>
</rss>
"""


def test_parse_full_rss_with_owner_email_and_transcript() -> None:
    now = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)
    row = parse_rss_feed(
        SAMPLE_RSS,
        "https://feeds.transistor.fm/ai-production-weekly",
        search_term="artificial intelligence",
        episodes_limit=5,
        now=now,
    )
    assert row["ok"] is True
    assert row["podcastTitle"] == "AI Production Weekly"
    assert row["hostName"] == "Jane Founder"
    assert row["hostEmail"] == "jane@aiproduction.io"
    assert row["emailSource"] == "itunes:owner"
    assert row["hostingPlatform"] == "Transistor"
    assert row["hasSponsorSignals"] is True
    assert row["episodeCount"] == 2
    assert row["latestEpisodeDate"] == "2026-12-10"
    assert row["daysSinceLastEpisode"] == 2
    assert row["isActive"] is True
    assert row["categories"] == ["Technology", "Software"]
    assert row["recentEpisodes"][0]["audioUrl"] == "https://media.transistor.fm/ep42.mp3"
    assert row["recentEpisodes"][0]["transcriptUrl"] == "https://aiproduction.example.net/ep42.srt"


def test_fallback_description_email_and_dormant_status() -> None:
    now = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)
    row = parse_rss_feed(
        FALLBACK_RSS,
        "https://feeds.buzzsprout.com/12345.rss",
        now=now,
    )
    assert row["ok"] is True
    assert row["hostEmail"] == "booking@saasfounder.co"
    assert row["emailSource"] == "description"
    assert row["hostingPlatform"] == "Buzzsprout"
    assert row["isActive"] is False
    assert row["daysSinceLastEpisode"] > 365
    assert row["hasSponsorSignals"] is False


def test_invalid_xml_or_html_returns_failed_row() -> None:
    html_row = parse_rss_feed(b"<html><body>Not a feed</body></html>", "https://bad.example/feed")
    assert html_row["ok"] is False
    assert "not a valid podcast rss" in html_row["error"].lower()
    bad = parse_rss_feed(b"<rss><unclosed>", "https://bad.example/feed")
    assert bad["ok"] is False
    assert "parse error" in bad["error"].lower()


def test_detect_hosting_platform() -> None:
    assert detect_hosting_platform("https://feeds.megaphone.fm/show") == "Megaphone"
    assert detect_hosting_platform("https://custom.fm/rss", "", "https://dts.podtrac.com/redirect.mp3/anchor.fm/s/1.mp3") == "Spotify / Anchor"
    assert detect_hosting_platform("https://example.org/feed.xml") == "Custom / Self-Hosted"


def test_content_encoded_email_and_sponsor_extraction() -> None:
    xml = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">
  <channel>
    <title>Content Encoded Show</title>
    <item>
      <title>Ep 1</title>
      <pubDate>Thu, 10 Dec 2026 12:00:00 GMT</pubDate>
      <description>Short summary</description>
      <content:encoded><![CDATA[<p>Brought to you by Acme. Reach hosts at sponsors@encodedshow.io</p>]]></content:encoded>
    </item>
  </channel>
</rss>"""
    row = parse_rss_feed(xml, "https://encodedshow.io/feed", now=datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc))
    assert row["ok"] is True
    assert row["hostEmail"] == "sponsors@encodedshow.io"
    assert row["emailSource"] == "episode_description"
    assert row["hasSponsorSignals"] is True
