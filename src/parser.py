"""Fast stdlib RSS/XML parser for podcast host emails, activity, hosting, sponsors & episodes."""
from __future__ import annotations

import html
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

ITUNES_NS = "http://www.itunes.com/dtds/podcast-1.0.dtd"
PODCAST_NS = "https://podcastindex.org/namespace/1.0"
GPLAY_NS = "http://www.google.com/schemas/play-podcasts/1.0"
CONTENT_NS = "http://purl.org/rss/1.0/modules/content/"

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,24}")
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")

IGNORED_EMAIL_DOMAINS = frozenset({
    "example.com", "example.org", "anchor.fm", "spotify.com", "buzzsprout.com",
    "libsyn.com", "megaphone.fm", "simplecast.com", "transistor.fm", "podbean.com",
    "captivate.fm", "acast.com", "spreaker.com", "rss.com", "soundcloud.com",
    "substack.com", "omnycontent.com", "art19.com", "apple.com", "google.com",
})
IGNORED_EMAIL_PREFIXES = ("noreply@", "no-reply@", "donotreply@", "mailer-daemon@", "postmaster@")

HOST_SIGNATURES: tuple[tuple[str, str], ...] = (
    ("anchor.fm", "Spotify / Anchor"),
    ("feeds.megaphone.fm", "Megaphone"),
    ("megaphone.fm", "Megaphone"),
    ("feeds.transistor.fm", "Transistor"),
    ("transistor.fm", "Transistor"),
    ("feeds.buzzsprout.com", "Buzzsprout"),
    ("buzzsprout.com", "Buzzsprout"),
    ("libsyn.com", "Libsyn"),
    ("feeds.simplecast.com", "Simplecast"),
    ("simplecast.com", "Simplecast"),
    ("feeds.captivate.fm", "Captivate"),
    ("captivate.fm", "Captivate"),
    ("podbean.com", "Podbean"),
    ("feeds.acast.com", "Acast"),
    ("acast.com", "Acast"),
    ("rss.art19.com", "Art19"),
    ("art19.com", "Art19"),
    ("omnycontent.com", "Omny Studio"),
    ("omny.fm", "Omny Studio"),
    ("spreaker.com", "Spreaker"),
    ("substack.com", "Substack"),
    ("riverside.fm", "Riverside"),
    ("redcircle.com", "RedCircle"),
    ("audioboom.com", "Audioboom"),
    ("fireside.fm", "Fireside"),
    ("blubrry.com", "Blubrry"),
    ("podomatic.com", "Podomatic"),
    ("soundcloud.com", "SoundCloud"),
    ("castos.com", "Castos"),
    ("rss.com", "RSS.com"),
    ("pinecast.com", "Pinecast"),
    ("podigee.io", "Podigee"),
    ("podspace.com", "Podspace"),
    ("podplay.com", "Podplay"),
)

SPONSOR_PATTERNS = re.compile(
    r"(sponsored by|brought to you by|promo code|use code\b|our sponsor|this episode is supported by"
    r"|sponsorship|advertise with|partner with us|patreon\.com|buymeacoffee\.com"
    r"|podtrac\.com|chartable\.com|podsights\.com|gumball\.fm|swap\.fm|megaphone\.fm|pdst\.fm|dts\.podtrac\.com)",
    re.IGNORECASE,
)


def _clean_text(raw: str | None, max_len: int = 0) -> str:
    if not raw:
        return ""
    text = html.unescape(TAG_RE.sub(" ", raw))
    text = WS_RE.sub(" ", text).strip()
    if max_len and len(text) > max_len:
        return text[: max_len - 1].rstrip() + "…"
    return text


def _valid_email(raw: str | None, allow_platform_domain: bool = False) -> str | None:
    if not raw:
        return None
    for match in EMAIL_RE.findall(raw):
        addr = match.strip().lower().rstrip(".")
        if addr.startswith(IGNORED_EMAIL_PREFIXES):
            continue
        domain = addr.rsplit("@", 1)[-1]
        if not allow_platform_domain and domain in IGNORED_EMAIL_DOMAINS:
            continue
        if domain.endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".mp3")):
            continue
        return addr
    return None


def _parse_pubdate(raw: str | None) -> datetime | None:
    if not raw:
        return None
    text = raw.strip()
    try:
        dt = parsedate_to_datetime(text)
        return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        pass
    try:
        iso = text.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso)
        return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def detect_hosting_platform(feed_url: str, generator: str = "", audio_url: str = "") -> str:
    haystack = f"{feed_url} {generator} {audio_url}".lower()
    for token, label in HOST_SIGNATURES:
        if token in haystack:
            return label
    return "Custom / Self-Hosted"


def _find_text(el: ET.Element, *tags: str) -> str:
    for tag in tags:
        child = el.find(tag)
        if child is not None and child.text and child.text.strip():
            return child.text.strip()
    return ""


def parse_rss_feed(
    xml_bytes: bytes,
    feed_url: str,
    *,
    apple_meta: dict[str, Any] | None = None,
    search_term: str | None = None,
    country: str = "US",
    episodes_limit: int = 5,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Parse podcast RSS XML bytes into a normalized B2B lead & episode record."""
    meta = apple_meta or {}
    ref_now = now or datetime.now(timezone.utc)

    try:
        cleaned = xml_bytes.lstrip(b"\xef\xbb\xbf \t\r\n")
        root = ET.fromstring(cleaned)
    except ET.ParseError as exc:
        return {
            "ok": False,
            "error": f"RSS XML parse error: {exc}",
            "podcastTitle": meta.get("collectionName") or "",
            "feedUrl": feed_url,
            "applePodcastUrl": meta.get("collectionViewUrl"),
            "searchTerm": search_term,
        }

    root_tag = root.tag.rsplit("}", 1)[-1].lower()
    channel = root.find("channel")
    if root_tag == "html" or (channel is None and root_tag not in ("rss", "feed", "rdf")):
        return {
            "ok": False,
            "error": f"Not a valid podcast RSS feed (root <{root_tag}>)",
            "podcastTitle": meta.get("collectionName") or "",
            "feedUrl": feed_url,
            "applePodcastUrl": meta.get("collectionViewUrl"),
            "searchTerm": search_term,
        }
    if channel is None:
        channel = root

    title = _clean_text(_find_text(channel, "title")) or str(meta.get("collectionName") or "")
    raw_desc = _find_text(channel, "description", f"{{{ITUNES_NS}}}summary")
    description = _clean_text(raw_desc, max_len=600)

    owner = channel.find(f"{{{ITUNES_NS}}}owner")
    owner_name = _clean_text(_find_text(owner, f"{{{ITUNES_NS}}}name")) if owner is not None else ""
    owner_email_raw = _find_text(owner, f"{{{ITUNES_NS}}}email") if owner is not None else ""

    host_name = owner_name or _clean_text(_find_text(channel, f"{{{ITUNES_NS}}}author")) or str(meta.get("artistName") or "")

    # Priority order: explicit itunes:owner email -> channel managingEditor/webMaster -> description fallback
    host_email = _valid_email(owner_email_raw, allow_platform_domain=False)
    email_source: str | None = "itunes:owner" if host_email else None

    if not host_email:
        for tag in ("managingEditor", "webMaster", f"{{{ITUNES_NS}}}email", f"{{{GPLAY_NS}}}email"):
            found = _valid_email(_find_text(channel, tag), allow_platform_domain=False)
            if found:
                host_email = found
                email_source = f"channel:{tag.split('}')[-1]}"
                break

    if not host_email:
        found = _valid_email(raw_desc, allow_platform_domain=False)
        if found:
            host_email = found
            email_source = "description"

    website_url = _find_text(channel, "link") or None
    language = _find_text(channel, "language") or None
    generator = _find_text(channel, "generator")

    artwork_url: str | None = None
    itunes_img = channel.find(f"{{{ITUNES_NS}}}image")
    if itunes_img is not None and itunes_img.attrib.get("href"):
        artwork_url = itunes_img.attrib["href"].strip()
    if not artwork_url:
        artwork_url = _find_text(channel, "image/url") or meta.get("artworkUrl600") or meta.get("artworkUrl100")

    explicit_raw = _find_text(channel, f"{{{ITUNES_NS}}}explicit").lower()
    explicit = explicit_raw in ("yes", "true", "explicit") or meta.get("collectionExplicitness") == "explicit"

    categories: list[str] = []
    seen_cats: set[str] = set()
    for cat in channel.findall(f".//{{{ITUNES_NS}}}category"):
        val = (cat.attrib.get("text") or "").strip()
        if val and val.lower() not in seen_cats:
            seen_cats.add(val.lower())
            categories.append(val)
    for genre in (meta.get("genres") or []):
        val = str(genre).strip()
        if val and val.lower() != "podcasts" and val.lower() not in seen_cats:
            seen_cats.add(val.lower())
            categories.append(val)

    items = channel.findall("item")
    episode_count = len(items) if items else int(meta.get("trackCount") or 0)

    latest_dt: datetime | None = None
    first_audio_url = ""
    sponsor_blobs: list[str] = [raw_desc]
    recent_episodes: list[dict[str, Any]] = []

    for idx, item in enumerate(items):
        pub_raw = _find_text(item, "pubDate")
        pub_dt = _parse_pubdate(pub_raw)
        if pub_dt and (latest_dt is None or pub_dt > latest_dt):
            latest_dt = pub_dt

        enc = item.find("enclosure")
        audio_url = enc.attrib.get("url", "").strip() if enc is not None else ""
        audio_type = enc.attrib.get("type", "").strip() if enc is not None else ""
        if audio_url and not first_audio_url:
            first_audio_url = audio_url

        if idx < max(episodes_limit, 3):
            ep_desc_raw = _find_text(item, "description", f"{{{ITUNES_NS}}}summary")
            ep_content_raw = _find_text(item, f"{{{CONTENT_NS}}}encoded")
            ep_blob = f"{ep_desc_raw} {ep_content_raw}".strip()
            sponsor_blobs.append(ep_blob)
            if audio_url:
                sponsor_blobs.append(audio_url)
            if not host_email:
                found = _valid_email(ep_blob, allow_platform_domain=False)
                if found:
                    host_email = found
                    email_source = "episode_description"

        if idx < episodes_limit:
            transcript_el = item.find(f"{{{PODCAST_NS}}}transcript")
            transcript_url = transcript_el.attrib.get("url", "").strip() if transcript_el is not None else None
            recent_episodes.append({
                "title": _clean_text(_find_text(item, "title")),
                "pubDate": pub_dt.strftime("%Y-%m-%d") if pub_dt else (pub_raw or None),
                "duration": _find_text(item, f"{{{ITUNES_NS}}}duration") or None,
                "audioUrl": audio_url or None,
                "audioType": audio_type or None,
                "transcriptUrl": transcript_url or None,
                "episodeUrl": _find_text(item, "link") or None,
                "summary": _clean_text(ep_desc_raw, max_len=280),
            })

    if latest_dt is None and meta.get("releaseDate"):
        latest_dt = _parse_pubdate(str(meta["releaseDate"]))

    days_since_last: int | None = None
    if latest_dt is not None:
        days_since_last = max(0, (ref_now - latest_dt).days)

    is_active = bool(days_since_last is not None and days_since_last <= 60)
    hosting_platform = detect_hosting_platform(feed_url, generator, first_audio_url)
    has_sponsor_signals = bool(SPONSOR_PATTERNS.search(" ".join(sponsor_blobs)))

    return {
        "ok": True,
        "podcastTitle": title,
        "hostName": host_name or None,
        "hostEmail": host_email,
        "emailSource": email_source,
        "websiteUrl": website_url,
        "feedUrl": feed_url,
        "applePodcastUrl": meta.get("collectionViewUrl"),
        "applePodcastId": meta.get("collectionId"),
        "artworkUrl": artwork_url,
        "country": str(meta.get("country") or country).upper(),
        "language": language,
        "categories": categories,
        "explicit": explicit,
        "episodeCount": episode_count,
        "latestEpisodeDate": latest_dt.strftime("%Y-%m-%d") if latest_dt else None,
        "daysSinceLastEpisode": days_since_last,
        "isActive": is_active,
        "hostingPlatform": hosting_platform,
        "hasSponsorSignals": has_sponsor_signals,
        "description": description,
        "recentEpisodes": recent_episodes,
        "searchTerm": search_term,
    }
