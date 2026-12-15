---
on:
  schedule: weekly on monday around 10:37    # Mon 10:37 UTC (~07:37 ART), off-peak; "around 11:00" compiled to :05 and ran 6-21 h late
  workflow_dispatch:                          # manual re-run from the Actions tab

permissions:
  contents: read
  pull-requests: read
  copilot-requests: write     # bills inference to the org; no PAT required (gh-aw >= June 2026)

engine:                       # Copilot CLI harness, BYOK to DeepSeek (FAD-010). GitHub Copilot inference
  id: copilot                 # stopped authenticating (HTTP 403) after Copilot Pro was stopped (2026-09)
  model: deepseek-v4-flash    # pinned, never `auto`; the DeepSeek export is the model of record (PI-109)
  env:
    COPILOT_PROVIDER_BASE_URL: "https://api.deepseek.com/anthropic"
    COPILOT_PROVIDER_TYPE: anthropic
    COPILOT_PROVIDER_API_KEY: ${{ secrets.DEEPSEEK_API_KEY }}   # repo secret; never in a file

# Cost controls (tune after first runs — FAD-007)
# max-ai-credits default is 1000; 500 is a conservative first-run cap for a read-heavy digest workflow
timeout-minutes: 20
max-ai-credits: 500

# Firewall allowlist — the agent can reach ONLY these
network:
  allowed:
    - defaults
    # Model provider (BYOK, FAD-010)
    - "api.deepseek.com"
    # Azure / Microsoft
    - "azure.microsoft.com"
    - "azurecomcdn.azureedge.net"
    - "techcommunity.microsoft.com"
    - "devblogs.microsoft.com"
    # GitHub / Copilot developer platform
    - "github.blog"
    - "github.githubassets.com"
    # AI labs
    - "www.anthropic.com"
    - "openai.com"
    # Industry signal (capped in curation)
    - "techcrunch.com"
    - "www.technologyreview.com"
    - "arstechnica.com"
    - "feeds.arstechnica.com"
    - "www.theverge.com"
    - "venturebeat.com"
    - "news.ycombinator.com"

safe-outputs:
  create-pull-request:
    title-prefix: "[digest] "
    labels: [digest, automated]
    base-branch: main
    draft: false
    max: 1
---

# Weekly Focoit AI & Cloud Digest

You are curating a weekly digest for **Leonardo Culjak / Focoit**, an **Azure & AI
Solution Architect** serving **regulated industries (healthcare, finance)**. The reader
is a technical decision-maker who ships production systems. The lens is **Azure + AI
architecture first, with a GitHub/Copilot developer-tools slice** — NOT a general
consumer-AI newsfeed.

## 1. Research
Read the RSS/Atom feeds below for entries published in the **last 14 days**. For each,
capture: title, URL, source, publication date, plain-text excerpt.

Feeds (fetch these URLs directly):
- Azure Blog          — `https://azure.microsoft.com/en-us/blog/feed/`
- Azure Updates       — `https://azurecomcdn.azureedge.net/en-us/updates/feed/`
  *(if that feed returns an error, fall back to scraping `https://azure.microsoft.com/en-us/updates/` and note the fallback in the PR body)*
- Microsoft Tech Community — AI/Azure
                      — `https://techcommunity.microsoft.com/plugins/custom/microsoft/o365/custom-blog-rss?tid=ai`
  *(if that URL returns an error, fall back to `https://techcommunity.microsoft.com/category/azure` and note the fallback)*
- Microsoft DevBlogs  — `https://devblogs.microsoft.com/feed/`
- GitHub Blog         — `https://github.blog/feed/`
- Anthropic news      — `https://www.anthropic.com/news`
  *(no official RSS; fetch the page and parse article links/dates manually)*
- OpenAI news         — `https://openai.com/news/rss/`
- TechCrunch AI       — `https://techcrunch.com/category/artificial-intelligence/feed/`
- MIT Technology Review — `https://www.technologyreview.com/feed/`
- Ars Technica        — `https://feeds.arstechnica.com/arstechnica/technology-lab`
- The Verge AI        — `https://www.theverge.com/ai-artificial-intelligence/rss/index.xml`
- VentureBeat AI      — `https://venturebeat.com/category/ai/feed/`
- Hacker News (front) — `https://news.ycombinator.com/rss`

Deduplicate stories that appear across feeds; prefer the primary/official source URL.

**Never repeat a published story.** The 14-day window overlaps last week's run on purpose (so a
missed week loses nothing), which means many candidates were already published. Before curating,
read every existing `docs/data/digest-*.json` in the repository and collect their `url` values;
drop any candidate whose URL is in that set. Also drop a candidate that is the same announcement as
a published story under a different URL (e.g. a syndicated copy or an official re-post).

## 2. Curate — HYBRID allocation (hard rules)
Select **15** stories (fewer only if there are not 15 qualifying, unpublished ones — never pad
with a repeat or an off-lens filler; state the shortfall in the PR body):
- **>= 8** from the **Azure/Microsoft + GitHub/Copilot developer-platform** sources
  combined (the first five feeds), when that many qualifying entries exist.
- **<= 3** stories from any single other source.
- Rank each **High / Medium / Low** by *impact on a solution architect shipping on Azure*.
- Tag each with 2–5 tags from this controlled taxonomy:
  `azure, ai-platform, foundation-models, copilot, dev-tools, security, data,
   agents, mlops, governance, regulated-industry, open-source`.
- For each story write: **TL;DR** (1–2 sentences) and **Why it matters** (architect's
  angle — build-vs-buy, production/security/compliance-*aware* implications). Do not
  claim regulatory authority; frame compliance impact as *considerations*, not advice.

Then produce a **5-item "Azure & Developer Highlights"** block. Those 5 bullets may use
**only** Azure/Microsoft/GitHub sources (preserve provenance — no cross-source blending).

## 3. Generate the page — docs/index.html
One self-contained HTML5 file. No framework, no CDN, no build step. Include:
- System / light / dark theme (persisted); clean, brand-light Focoit look (navy/blue).
- Source filter chips (Azure/Microsoft + GitHub selected by default), tag filters,
  importance filter.
- Full-text search over title, source, TL;DR, why-it-matters, tags.
- Live "Showing X of N stories" counter (N = the number of stories this week; compute it, never hard-code 15); responsive cards (desktop + phone).
- Accessible labels; each card links out to the original source.
- A footer noting: generated weekly by an agentic workflow; last-updated timestamp.
- **Contact block (fixed — reproduce every week, do not rephrase or omit).** In the header,
  a small "Focoit" link to `https://focoit.com/`. In the footer, above the generated-by note:
  "Curated by Leonardo Culjak · Focoit — Azure & AI Solutions Architecture", followed by
  these links, using **exactly** these URLs (never invent, shorten, or alter them):
  - "Book a strategy call" → `https://calendly.com/leonardo-culjak/30min` (primary button style)
  - "focoit.com" → `https://focoit.com/`
  - "LinkedIn" → `https://linkedin.com/in/leonardo-ccc`
  - "info@focoit.com" → `mailto:info@focoit.com`
  External links open in a new tab with `rel="noopener"`.

## 4. Also write data + content ideas
- Write the machine-readable digest to `docs/data/digest-YYYY-Www.json`
  (array of {title,url,source,date,tldr,why,importance,tags}).
- Write `docs/data/post-ideas.json`: **3–5 LinkedIn post angles** derived from the top
  stories, in Leonardo's advisory-first, Azure/AI-architecture voice. Each: {hook,
  angle, which_story_urls, suggested_track: "azure"|"copilot"|"healthcare-ai"}.
  These are seeds for `focoit-post-writer`, not finished posts.

## 5. Preflight (self-check before output)
Verify: 15 stories (or a documented shortfall); all URLs unique and reachable-looking; **no URL
appears in any earlier `docs/data/digest-*.json`** (list the files checked and the count dropped as
already published in the PR body); allocation rules met;
highlights block uses only allowed sources; every card has all required fields; the
contact block is present with all four links and their exact URLs. If a rule
cannot be met (e.g. too few Azure/MS entries this week, or a feed was unreachable),
relax the >=8 floor to the max available, **document which feeds failed and why**, and
note it in the PR body.
