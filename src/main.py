"""Apify Actor entry point for Podcast Host Email, RSS Feed & Episode Scraper."""
from __future__ import annotations

import asyncio
from typing import Any

import httpx
from apify import Actor

from .parser import parse_rss_feed

APPLE_SEARCH_URL = "https://itunes.apple.com/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; PodcastRSSLeadScraper/1.0; +https://apify.com/vimplement)",
    "Accept": "application/rss+xml, application/xml, text/xml, application/json;q=0.9, */*;q=0.8",
}


async def _search_apple(
    client: httpx.AsyncClient,
    term: str,
    country: str,
    limit: int,
) -> list[dict[str, Any]]:
    params = {
        "media": "podcast",
        "entity": "podcast",
        "term": term,
        "country": country.upper(),
        "limit": limit,
    }
    try:
        resp = await client.get(APPLE_SEARCH_URL, params=params, timeout=15.0)
        resp.raise_for_status()
        return list(resp.json().get("results") or [])
    except Exception as exc:
        Actor.log.warning(f"Apple Podcasts search failed for '{term}': {exc}")
        return []


async def _fetch_and_parse(
    client: httpx.AsyncClient,
    feed_url: str,
    apple_meta: dict[str, Any] | None,
    search_term: str | None,
    country: str,
    episodes_limit: int,
) -> dict[str, Any]:
    try:
        resp = await client.get(feed_url, follow_redirects=True, timeout=20.0)
        resp.raise_for_status()
        return parse_rss_feed(
            resp.content,
            str(resp.url) or feed_url,
            apple_meta=apple_meta,
            search_term=search_term,
            country=country,
            episodes_limit=episodes_limit,
        )
    except Exception as exc:
        meta = apple_meta or {}
        return {
            "ok": False,
            "error": f"RSS fetch failed: {exc}",
            "podcastTitle": meta.get("collectionName") or "",
            "feedUrl": feed_url,
            "applePodcastUrl": meta.get("collectionViewUrl"),
            "searchTerm": search_term,
        }


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        search_terms = [str(t).strip() for t in (inp.get("searchTerms") or []) if str(t).strip()]
        feed_urls = [str(u).strip() for u in (inp.get("feedUrls") or []) if str(u).strip()]
        country = str(inp.get("country") or "US").strip().upper()[:2] or "US"
        max_per_term = max(1, min(200, int(inp.get("maxResultsPerTerm", 10))))
        episodes_limit = max(0, min(50, int(inp.get("episodesPerPodcast", 5))))
        only_with_email = bool(inp.get("onlyWithEmail", False))
        only_active_days = max(0, min(3650, int(inp.get("onlyActiveDays", 0))))
        max_concurrency = max(1, min(25, int(inp.get("maxConcurrency", 10))))

        if not search_terms and not feed_urls:
            Actor.log.warning("Provide at least one searchTerm or feedUrl.")
            return

        limits = httpx.Limits(max_connections=max_concurrency * 3, max_keepalive_connections=max_concurrency)
        sem = asyncio.Semaphore(max_concurrency)

        # Deduplicate feeds by lowercase URL while preserving discovery order.
        targets: list[tuple[str, dict[str, Any] | None, str | None]] = []
        seen_feeds: set[str] = set()

        def _add_target(url: str, meta: dict[str, Any] | None, term: str | None) -> None:
            norm = url.strip().rstrip("/")
            key = norm.lower()
            if norm.startswith(("http://", "https://")) and key not in seen_feeds:
                seen_feeds.add(key)
                targets.append((norm, meta, term))

        async with httpx.AsyncClient(headers=HEADERS, timeout=20.0, limits=limits) as client:
            for url in feed_urls:
                _add_target(url, None, None)

            for term in search_terms:
                results = await _search_apple(client, term, country, max_per_term)
                for item in results:
                    f_url = item.get("feedUrl")
                    if f_url:
                        _add_target(str(f_url), item, term)

            Actor.log.info(f"Discovered {len(targets)} unique podcast RSS feeds.")

            stats = {"total": 0, "ok": 0, "withEmail": 0, "active": 0, "failed": 0, "filteredOut": 0}

            async def _worker(url: str, meta: dict[str, Any] | None, term: str | None) -> None:
                async with sem:
                    row = await _fetch_and_parse(client, url, meta, term, country, episodes_limit)
                    if not row.get("ok"):
                        stats["failed"] += 1
                        if not only_with_email and not only_active_days:
                            await Actor.push_data(row)
                            stats["total"] += 1
                        return

                    if only_with_email and not row.get("hostEmail"):
                        stats["filteredOut"] += 1
                        return
                    days = row.get("daysSinceLastEpisode")
                    if only_active_days > 0 and (days is None or days > only_active_days):
                        stats["filteredOut"] += 1
                        return

                    await Actor.push_data(row)
                    stats["total"] += 1
                    stats["ok"] += 1
                    if row.get("hostEmail"):
                        stats["withEmail"] += 1
                    if row.get("isActive"):
                        stats["active"] += 1
                    try:
                        await Actor.charge(event_name="podcast-extracted", count=1)
                    except Exception:
                        pass

            await asyncio.gather(*(_worker(u, m, t) for u, m, t in targets))

        await Actor.set_value("OUTPUT", stats)
