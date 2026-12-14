# Podcast Host Email, RSS Feed & Episode Scraper (n8n / MCP)


[![Watch 45s Live Demo on YouTube](https://img.youtube.com/vi/HSMdpsHGC-I/maxresdefault.jpg)](https://youtu.be/HSMdpsHGC-I)
> **Watch the live walkthrough:** [How to Scrape Podcast Host Emails & RSS Feeds Automatically (No Proxies | n8n + MCP Demo)](https://youtu.be/HSMdpsHGC-I)
> **Try 1 podcast feed free in your browser (zero signup):** https://vimplement-tools.pages.dev/podcast-email-finder/
Fast, **zero-proxy** Apple Podcasts & RSS feed extractor for **PR agencies, B2B guest-booking teams, podcast sponsors, AI audio/RAG pipelines, n8n / Make workflows, and MCP agents**. Discover shows by keyword or parse direct RSS URLs to extract verified `<itunes:owner>` host emails, active status, hosting platform, sponsor signals, MP3 audio URLs, and `<podcast:transcript>` links — priced at **`$0.005` per podcast (`$5/1k`)**.

## Why teams use this Actor
- **Verified Host Emails from RSS XML (`<itunes:email>`)** — Pulls direct host/producer emails from `<itunes:owner>`, `<managingEditor>`, or show notes while automatically skipping boilerplate platform/no-reply addresses (`noreply@`, `support@buzzsprout.com`, etc.).
- **Skip Dead Podcasts Automatically** — Calculates `latestEpisodeDate`, `daysSinceLastEpisode`, and `isActive` (`<=60 days`) with built-in `onlyActiveDays` and `onlyWithEmail` filters so you only pay for active, reachable leads.
- **Sponsor & Hosting Intelligence** — Detects 25+ podcast hosts (Megaphone, Transistor, Buzzsprout, Libsyn, Simplecast, Spotify/Anchor, Acast, Art19, Captivate, Substack) and flags existing ad/sponsor signals (`hasSponsorSignals`).
- **AI Audio & Transcript Ready** — Extracts up to 50 recent episodes per show with direct `audioUrl` (MP3/M4A) and Podcasting 2.0 `transcriptUrl` (`<podcast:transcript>`) for Whisper/LLM pipelines.
- **Zero Proxies, Sub-5-Second Runs** — Queries Apple's official Podcasts Search API and fetches public RSS XML feeds concurrently over async HTTP.

## Example Input
```json
{
  "searchTerms": ["artificial intelligence", "saas founders"],
  "country": "US",
  "maxResultsPerTerm": 25,
  "episodesPerPodcast": 3,
  "onlyWithEmail": true,
  "onlyActiveDays": 60
}
```

## Example Output Item
```json
{
  "ok": true,
  "podcastTitle": "AI Production Weekly",
  "hostName": "Jane Founder",
  "hostEmail": "jane@aiproduction.io",
  "emailSource": "itunes:owner",
  "websiteUrl": "https://aiproduction.example.net",
  "feedUrl": "https://feeds.transistor.fm/ai-production-weekly",
  "applePodcastUrl": "https://podcasts.apple.com/us/podcast/...",
  "country": "US",
  "language": "en-us",
  "categories": ["Technology", "Software"],
  "episodeCount": 42,
  "latestEpisodeDate": "2026-12-10",
  "daysSinceLastEpisode": 2,
  "isActive": true,
  "hostingPlatform": "Transistor",
  "hasSponsorSignals": true,
  "recentEpisodes": [
    {
      "title": "Episode 42: Local Models",
      "pubDate": "2026-12-10",
      "duration": "42:15",
      "audioUrl": "https://media.transistor.fm/ep42.mp3",
      "transcriptUrl": "https://aiproduction.example.net/ep42.srt"
    }
  ]
}
```

## Quickstart: AI Agents (Apify MCP Server)
- Server URL: `https://mcp.apify.com/?actors=vimplement/podcast-rss-host-email-episode-scraper`

## Fair Pay-Per-Event Pricing
- **`$0.005` per extracted podcast** (`$5.00` per 1,000 podcasts — failed feeds and filtered-out shows are never charged)
- **`$0.001` Actor start fee**

## Official Global MCP Registry & Interactive Setup Hubs

Connect this Actor alongside all **20 Zero-Proxy Apify APIs** in seconds:

- **Official Global MCP Registry:** [`io.github.bergvictor/vimplement-mcp-toolkit`](https://registry.modelcontextprotocol.io/v0/servers?search=vimplement) — live listing in the official Model Context Protocol Registry.
- **Interactive MCP Config Generator:** [vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/) — 1-click copy configs for Claude Desktop, Cursor, VS Code, Windsurf, and n8n.
- **20 Free Importable n8n Workflows:** [vimplement-tools.pages.dev/n8n-templates/](https://vimplement-tools.pages.dev/n8n-templates/) — 1-click copy or download ready-to-import JSON templates (also on [GitHub](https://github.com/bergvictor/vimplement-mcp-toolkit)).
- **19 Free Live Browser Tools:** [vimplement-tools.pages.dev](https://vimplement-tools.pages.dev) — zero-signup browser checkers including our [Live Podcast RSS & Host Email Finder](https://vimplement-tools.pages.dev/podcast-email-finder/).
- **Done-For-You 48h Pipeline Setup (`$299` flat):** [Book a custom Slack / HubSpot / Clay / n8n setup](https://www.vimplement.com/en/book?need=weekly-workflow&service=aiAutomation) — live in 48 hours, fixed price, no retainers.

## More Fast Zero-Proxy APIs by vimplement (20 Total)
- [B2B Email Verifier: MX, SPF, DMARC & Provider Check](https://apify.com/vimplement/b2b-email-mx-smtp-deliverability-verifier) — Verify extracted podcast host emails before sending (`$3/1k`).
- [Website Contact, Ad Pixel & Tech Stack Enricher](https://apify.com/vimplement/website-contact-pixel-tech-enricher) — Enrich podcast websites with phones, socials, ad pixels & tech stack (`$5/1k`).
- [AI Search (GEO) & llms.txt Readiness Auditor](https://apify.com/vimplement/ai-search-geo-llms-txt-readiness-auditor) — Audit `GPTBot`/`ClaudeBot`, `/llms.txt`, sitemaps & Schema (`$5/1k`).
- [Website & Docs to LLM Markdown RAG Crawler](https://apify.com/vimplement/website-to-llm-markdown-rag-crawler) — Clean `llms.txt` & sitemap RAG Markdown chunks (`$2/1k`).
- [Norway Brreg B2B Company & CEO Registry Scraper](https://apify.com/vimplement/norway-brreg-company-lead-registry-scraper) — Official Norwegian companies, new startups & CEO roles (`$5/1k`).
- [Shopify Store Product, Price, Discount & Stock Scraper](https://apify.com/vimplement/shopify-store-product-catalog-monitor) — Fast DTC price, discount & stock monitor (`$1/1k`).
- [PDF & Document to Markdown](https://apify.com/vimplement/document-to-markdown) — OCR + clean document conversion.
- [Career Site Job Scraper](https://apify.com/vimplement/career-site-jobs) — Direct ATS career page job extractor.
- [Browse all 20 Zero-Proxy Apify APIs](https://apify.com/vimplement) — Podcast RSS, B2B lead gen, AI Search GEO, ATS jobs, SEC Form 13F/4/D, USASpending, SAM.gov, Federal Register, OpenFDA, EU TED & ClinicalTrials.
