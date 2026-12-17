# Podcast Host Email, RSS Feed & Episode Scraper (n8n / MCP)

[![Watch 45s Live Demo on YouTube](https://img.youtube.com/vi/HSMdpsHGC-I/maxresdefault.jpg)](https://youtu.be/HSMdpsHGC-I)
> **Watch the live walkthrough:** [How to Scrape Podcast Host Emails & RSS Feeds Automatically (No Proxies | n8n + MCP Demo)](https://youtu.be/HSMdpsHGC-I)

Fast, **zero-proxy** Apple Podcasts & RSS feed extractor for **PR agencies, B2B guest-booking teams, podcast sponsors, AI audio/RAG pipelines, n8n / Make workflows, and MCP agents**. Discover shows by keyword or parse direct RSS URLs to extract verified `<itunes:owner>` host emails, active status, hosting platform, sponsor signals, MP3 audio URLs, and `<podcast:transcript>` links — priced at **`$5 / 1,000` podcasts** (`$0.005/podcast`, `$0/mo` minimum).

> **Try free & compare before you automate:**
> - **Free Live Browser Checker (zero signup):** [Free Podcast RSS & Host Email Finder](https://vimplement-tools.pages.dev/podcast-email-finder/)
> - **BOFU Comparison & Guide:** [B2B Lead Enrichment & RAG API Suite (vs Clay & Apollo)](https://vimplement-tools.pages.dev/b2b-lead-enrichment-rag-api/) · [Claude Code MCP Data APIs Guide](https://vimplement-tools.pages.dev/guides/claude-code-mcp-data-apis/)
> - **Ecosystem & Setup:** [22 Free Tools](https://vimplement-tools.pages.dev) · [22 MIT n8n Workflows](https://vimplement-tools.pages.dev/n8n-templates/) · [22 Live APIs](https://apify.com/vimplement) · [Done-For-You 48h Pipeline Setup (`$299` flat)](https://vimplement-tools.pages.dev/dfy-setup/?preset=b2b)

## Why Use This API vs Rephonic, Podchaser & Listen Notes

| Feature | This Actor (`vimplement`) | Rephonic | Podchaser Pro / API | Listen Notes API |
| --- | --- | --- | --- | --- |
| **Pricing** | **`$5 / 1,000` podcasts** (`$0.005/podcast`, `$0/mo`) | `$99–$299/mo` (seat & search caps) | Custom annual Pro (`~$2.5k+/yr`) or `~$30–$300+/mo` API | Tiered monthly API request plans |
| **Data Source** | **Live Apple Podcasts API + direct RSS XML** | Cached podcast outreach DB | Proprietary GraphQL DB | Cached podcast search index |
| **Host Emails (`<itunes:email>`)** | **Included (skips boilerplate/no-reply)** | Included in outreach plans | Tier / sales-gated | Included where indexed |
| **Pre-Billing Filters** | **`onlyWithEmail` + `onlyActiveDays` (filtered = `$0`)** | Monthly search quota applies | Request / seat credits apply | Billed per API request |
| **Audio & Transcripts** | **Up to 50 episodes, MP3/M4A & `<podcast:transcript>`** | Pitch & audience metrics focus | Metadata / paid add-ons | Transcripts on paid tiers |
| **MCP + n8n Native** | **Yes** (Official MCP Registry + MIT n8n workflows) | Web app / no native MCP | GraphQL API / no native MCP | REST API / no native MCP |

## 10-Second Claude Code / Cursor MCP Setup

Add this to Claude Desktop, Claude Code, Cursor, VS Code, or Windsurf (or generate multi-Actor configs at **[vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/)**):

```json
{
  "mcpServers": {
    "podcast-rss-scraper": {
      "type": "http",
      "url": "https://mcp.apify.com/?actors=vimplement/podcast-rss-host-email-episode-scraper",
      "headers": {
        "Authorization": "Bearer YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

- **n8n Synchronous Endpoint:** `POST https://api.apify.com/v2/acts/vimplement~podcast-rss-host-email-episode-scraper/run-sync-get-dataset-items`
- **Done-For-You 48h Podcast Outreach Pipeline (`$299` flat):** [Get active podcast leads + host emails wired into HubSpot, Clay, Slack, or n8n](https://vimplement-tools.pages.dev/dfy-setup/?preset=b2b) — `$0` retainer.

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

## Fair Pay-Per-Event Pricing
- **`$0.005` per extracted podcast** (`podcast-extracted` — `$5.00` per 1,000 podcasts; failed feeds and filtered-out shows are never charged)
- **`$0.001` Actor start fee**

## Official Global MCP Registry & Interactive Setup Hubs

Connect this Actor alongside all **22 Live APIs** in seconds:

- **Official Global MCP Registry (`v1.22.0`):** [`io.github.bergvictor/vimplement-mcp-toolkit`](https://registry.modelcontextprotocol.io/v0/servers?search=vimplement) — live listing in the official Model Context Protocol Registry.
- **Interactive MCP Config Generator:** [vimplement-tools.pages.dev/mcp-server/](https://vimplement-tools.pages.dev/mcp-server/) — 1-click copy configs for Claude Desktop, Claude Code, Cursor, VS Code, Windsurf, and n8n.
- **22 Free MIT n8n Workflows:** [vimplement-tools.pages.dev/n8n-templates/](https://vimplement-tools.pages.dev/n8n-templates/) — 1-click copy or download ready-to-import JSON templates (also on [GitHub](https://github.com/bergvictor/vimplement-mcp-toolkit)).
- **22 Free Live Browser Tools:** [vimplement-tools.pages.dev](https://vimplement-tools.pages.dev) — zero-signup live checkers including our [Free Podcast RSS & Host Email Finder](https://vimplement-tools.pages.dev/podcast-email-finder/).
- **Done-For-You 48h Pipeline Setup (`$299` flat):** [Book a custom Slack / HubSpot / Clay / n8n setup](https://vimplement-tools.pages.dev/dfy-setup/?preset=b2b) — live in 48 hours, fixed price, no retainers.

---

### More Fast Zero-Proxy APIs by Victor (`vimplement` — 22 Live APIs)
- [B2B Email Verifier: MX, SPF, DMARC & Provider Check](https://apify.com/vimplement/b2b-email-mx-smtp-deliverability-verifier) — Verify extracted podcast host emails before sending (`$3/1k`).
- [Website Contact, Ad Pixel & Tech Stack Enricher](https://apify.com/vimplement/website-contact-pixel-tech-enricher) — Enrich podcast websites with phones, socials, ad pixels & tech stack (`$5/1k`).
- [AI Search (GEO) & llms.txt Readiness Auditor](https://apify.com/vimplement/ai-search-geo-llms-txt-readiness-auditor) — Audit `GPTBot`/`ClaudeBot`, `/llms.txt`, sitemaps & Schema (`$5/1k`).
- [Website & Docs to LLM Markdown RAG Crawler](https://apify.com/vimplement/website-to-llm-markdown-rag-crawler) — Clean `llms.txt` & sitemap RAG Markdown chunks (`$2/1k`).
- [Norway Brreg B2B Company & CEO Registry Scraper](https://apify.com/vimplement/norway-brreg-company-lead-registry-scraper) — Official Norwegian companies, new startups & CEO roles (`$5/1k`).
- [Shopify Store Product, Price, Discount & Stock Scraper](https://apify.com/vimplement/shopify-store-product-catalog-monitor) — Fast DTC price, discount & stock monitor (`$1/1k`).
- [PDF & Document to Markdown](https://apify.com/vimplement/document-to-markdown) — OCR + clean document conversion.
- [Career Site Job Scraper](https://apify.com/vimplement/career-site-jobs) — Direct ATS career page job extractor.
- [Browse all 22 Zero-Proxy Apify APIs](https://apify.com/vimplement) — Podcast RSS, B2B lead gen, AI Search GEO, ATS jobs, SEC Form 13F/4/D, USASpending, SAM.gov, Federal Register, OpenFDA, EU TED & ClinicalTrials.
