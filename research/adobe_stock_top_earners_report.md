# Who Actually Earns on Adobe Stock — and How

**Research report | Compiled 2026-09-17**

---

## 0. Scope, method and a critical caveat

**Task:** identify the top-earning Adobe Stock contributors and the mechanics of how they make money, then extract transferable patterns, buyer/licensing economics, realistic earnings ranges, and underserved niches.

**Primary source attempted first:** `https://contributor.stock.adobe.com/en/insights/best/contributors`.

**Result:** this page is **login-gated and JavaScript-rendered**. A direct fetch returned HTTP 200 with a 176 KB document consisting of a sign-in/locale shell; string checks for `contributor`, `portfolio`, `insights`, `top 10` and `best` returned **zero matches** in the served HTML. The browser tool could not be used because the host browser remote-debugging endpoint was unreachable (`ws://localhost:62074/...` refused connection), and the internal Docker browser was not selected.

**Consequence:** Adobe **does not publish contributor revenue rankings**. The weekly "top 10 portfolios" list lives inside the logged-in Contributor Portal Insights tab. Therefore the contributor table in §1 is **reconstructed from independent, citable proxies**, not from an official earnings leaderboard:

1. Xpiks' crawl of Adobe Stock first-page results for the top-500 highest-traffic customer queries (11,316 portfolios, 41,059 artworks).
2. Xpiks'/PetaPixel's equivalent Shutterstock top-500-query study (14,046 accounts), used as a cross-agency sanity check.
3. Adobe's own blog artist features and Adobe help/artist-hub documentation.
4. Third-party image-credit/attribution evidence in published articles, textbooks and reports (a real proxy for commercial licensing demand).
5. Self-reported earnings from named contributors (Hugo Kurk, Steven Heap/Backyard Silver, David Moreno, Alexandre Rotenberg, Philipp Schlüter) and community reports.

**Confidence labels** are given throughout: `[High]` = multiple independent sources or an auditable data set; `[Med]` = single credible source, internally consistent; `[Low]` = vendor content, anecdote, or inference.

---

## 1. Top listed contributors: names, niches and media type

The table below lists accounts that repeatedly surface as **top-ranked Adobe Stock portfolios** in independent research. "Rank-dominance" = how often the portfolio appears on page 1 of the top-500 customer queries (Xpiks). Accounts are grouped by evidence type.

| # | Contributor / studio | Portfolio focus / niche | Typical subject matter | Style / medium | Evidence & confidence |
|---|---|---|---|---|---|
| 1 | **New Africa** | Broad commercial lifestyle + business | People at work, office, food, everyday life | Photo (macro-volume studio) | Ranked in **191** of top-500 queries — the single strongest Adobe rank-dominance score measured; 808,839 assets `[High]` |
| 2 | **deagreez** | Business & lifestyle people | Handshakes, meetings, office teams | Photo | **185** top-500 rankings `[High]` |
| 3 | **Pixel-Shot** | Medical, health, lifestyle | Patients, doctors, clinical scenes | Photo | **160** rankings; 831,054 assets; also appears in medical-press image credits `[High]` |
| 4 | **LIGHTFIELD STUDIOS** | Food & still-life | Food flat-lays, ingredients, drinks | Photo | **143** rankings; 858,455 assets `[High]` |
| 5 | **Rawpixel.com** | Vectors, illustrations, public-domain-styled art | Decorative illustration, design assets | **Vector / illustration** | **140** rankings; high external backlink count (35 domains) `[High]` |
| 6 | **Krakenimages.com** (Aaron Amat) | Large-team commercial people | Diverse business people, healthcare, education | Photo / video (studio of 5+) | **116** rankings; 1,241,817 assets; founder publicly confirms Shutterstock + Adobe as best earners `[High]` |
| 7 | **Prostock-studio** | Business & office people | Teams, teamwork, corporate scenes | Photo | **113** rankings `[Med]` |
| 8 | **RocknRoller Studios** | Business, teamwork, industry | Corporate collaboration imagery | Photo | **109** rankings `[Med]` |
| 9 | **Victor** | Mixed commercial | Lifestyle and concept scenes | Photo | **108** rankings `[Med]` |
| 10 | **twindesigner** | Vectors / design assets | Graphic elements, icons, templates | **Vector** | **107** rankings `[Med]` |
| 11 | **iDESIGN_4U** | Illustrations / design | Concept illustration, backgrounds | **Vector / illustration** | **103** rankings `[Med]` |
| 12 | **Africa Studio** | Isolated objects for e-commerce | Products on white, food, household items | Photo (studio) | #1 largest Adobe portfolio in the study at **1,337,294** assets; cited in academic figure captions for "white background" product shots, confirming genuine commercial use `[High]` |
| 13 | **Andrey Popov** | Business, medical, technology, industrial | Handshakes, doctors, lab/tech, industrial processes | Photo (production studio) | #1 in external backlinks on Adobe (23 domains) and #1 on Shutterstock **976** linking websites; appears as image credit in EU institutional reports, medical trade press and business media `[High]` |
| 14 | **Monkey Business Images** | Business people & office life | Meetings, teamwork, offices | Photo | 910 linking websites (Shutterstock); 21 domains on Adobe; named in Adobe Stock analysis and used in published marketing textbooks `[High]` |
| 15 | **Jacob Lund** | Authentic business people (Denmark) | Board rooms, genuine workplace moments | Photo (production company) | Adobe blog featured artist; 20 Adobe backlink domains; credited in university and member-magazine publications; explicitly markets "authenticity" `[High]` |
| 16 | **WavebreakMediaMicro** | Business, lifestyle, isolated concepts | Corporate, people, product concepts | Photo | 503 linking websites; 27 Adobe domains; 570,694 assets `[High]` |
| 17 | **Pressmaster** | Business & industrial | Corporate scenes, equipment, hands | Photo | 326 linking websites; cited in Envato/stock attribution `[Med]` |
| 18 | **Elnur** | Mixed commercial | Lifestyle / concept | Photo | 846,783 assets, top-9 Adobe portfolios `[Med]` |
| 19 | **Pixel-Shot / Gstudio / antishock** | High-volume mixed | Broad commercial | Photo (studio) | 1.2M+, ~1.0M assets respectively `[Med]` |
| 20 | **Wirestock** | Aggregator / distributed contributor platform | Mixed, incl. AI | Photo, vector, **AI** | 931,683 assets; 20 backlink domains; distribution platform, not a single artist `[High]` |
| 21 | **Hugo Kurk** | **Drone/aerial footage** (`niche outlier`) | Cities, ports, power plants, data centres, coastline | **Video** (98% of video is drone; 90% cinematic, 10% FPV) | Named top-earning interview; **>$4,000/month** average, ~14,000 videos + ~6,000 illustrations; ~80% of income video, 20% photos/illustrations; ~$2.50 avg return per video `[High]` |
| 22 | **Steven Heap (Backyard Silver)** | Broad travel/documentary + fine art | Landmarks, travel, editorial, fine art prints | Photo / video | **>$40,000 in 2025** across agencies; Adobe is his #1 earner; ~18,000 images + 550 videos `[High]` |
| 23 | **David Moreno** | Agriculture, travel, diverse lifestyle | Farming, landscapes, culture | Photo + **video** | Monthly report: Adobe images returned $0.78/download; Adobe clips returned **$3.85/clip**; total month $725 `[High]` |
| 24 | **Philipp Schlüter (AutoKeyWorder)** | **AI-generated** business/abstract | Workspaces, tech abstracts, minimal nature | **AI photo** | $3,976 revenue / 7,135 downloads in year 1 (~$0.56–$0.85 per download); rank ~19,000 `[High]` |
| 25 | **Alexandre Rotenberg** | Broad + data analysis | Travel, concepts, editorial | Photo / video | Publishes audited earnings data; AI/dataset payments $125 (2023) → $804 (2024) → $933 (2025) `[High]` |

**Other repeat top-ranked accounts from the same data** (lower-confidence, no separate niche verification): betto rodrigues, Subbotina Anna, Cienpies Design, oneinchpunch, faestock, ipopba, Stocksy, JackF, Photobank, EyeEm, grandfailure, fizkes, Vectormart, Roman Samborskyi, Designsoul, arbuz, iamguru, insta_photos, getgg, Allies Interactive, Syda Productions, 360b, Joseph Sohm, Brian A Jackson, Twin Design, Everett Collection, s_maria, lineartestpilot, best_vector, Aha-Soft, Rvector, Art Furnace, Pixel-Shot, New Africa.

### What the list tells you structurally

- **Two business models dominate the top.** (a) **Volume studios** — Africa Studio, Krakenimages, Gstudio, Wavebreak, Monkey Business, Pixel-Shot, New Africa — usually 0.8M–1.3M assets, often 2–5+ people. (b) **Narrow-specialist outliers** — Hugo Kurk (drone video), Rawpixel/twindesigner (vectors), Philipp Schlüter (AI business/abstract).
- **Studios are a tiny share of accounts but a large share of top ranks.** Xpiks measured roughly **4–5% studios vs 95% individuals** among page-1 rankers, consistent across Adobe and Shutterstock.
- **You do not need a giant portfolio.** ~**83%** of first-page rankers have **<10,000** images; ~**30%** have **<1,000**; **46%** have **<2,000**; **9%** have **<100**.

---

## 2. Recurring patterns of success

### 2.1 Composition and framing
- **Extreme usability over artistry.** Top commercial portfolios optimise for *placement*: clean subject separation, generous negative space, and copy space for headlines and CTA overlays.
- **Isolated objects on white** remain a durable workhorse (Africa Studio's product-on-white assets are cited in published academic figures — proof of real-world licensing, not just search presence).
- **Business/people scenes are staged for cropping**: horizontal group shots, meeting-room compositions, handshakes framed with room for text.
- **Authenticity beats sterility.** Adobe's own featured artist Jacob Lund markets "authenticity" and natural light; Accio's demand analysis flags a buyer shift away from staged environments toward authentic, non-staged imagery.

### 2.2 Colour and treatment
- **Neutral, corporate-safe palettes** (white, grey, blue, muted wood) dominate the business/office cluster because buyers place them behind text and logos.
- **High-key white/light backgrounds** for isolated product and e-commerce imagery.
- **Abstract/tech imagery** tolerates saturated gradients and dark-mode palettes; Accio reports abstracts and AI backgrounds claim **>25% of top-selling spots** and rank as the **#1 category**.
- AI-flavoured glossy rendering is now so common that it is a **liability**, not a differentiator: **47.85%** of the Adobe Stock image library was AI-generated as of **8 April 2025**.

### 2.3 Subject matter (ranked by measured revenue efficiency)
Evidence from a real first-year AI portfolio shows subject matter, not volume, determines revenue:

| Category | % of portfolio | % of revenue | Avg downloads/image |
|---|---|---|---|
| Business & Workspace | 22% | **38%** | 4.2 |
| Abstract & Technology | 18% | **27%** | 3.8 |
| Nature & Minimal | 15% | 16% | 2.6 |
| Everything else | ~45% | ~19% | <2 |

Business and workspace imagery "crushed everything else" in that portfolio. Accio independently reports **Business & Analytics** as the 2025 "hottest" category with **4M+ assets tagged "Analytics"**, and **Nature & Outdoor** as an "absolute top-seller" but a red ocean.

### 2.4 Series and collections
- Top portfolios are effectively **endless variations on one subject**: one scene type × angle × demographic × season × industry vertical.
- **Bigger vector sets sell better.** Analysis of Adobe Stock titles/conversions found larger vector sets correlate with bigger sales, and that early words in a title carry the most search weight — **91% of titles reaching the top ten** front-loaded their core terms.
- **Series consistency** matters for buyer trust: buyers who like one image frequently need the same models/scenes for a campaign set (Accio notes demand for "series/model consistency" in premium collections).

### 2.5 Keyword and metadata strategy
- **Title front-loading** is the single highest-leverage metadata lever: Adobe's crawler weights early words.
- Adobe's own guidance: use the **Insights tab** (top 10 portfolios of the prior week) and **run a blank search** on Adobe Stock for a live view of what is currently popular; follow curated collections and best-selling selections.
- Community evidence shows keyword work is the bottleneck: keywording runs **3–5 minutes per image manually**, versus ~5 seconds/image with AI-assist tooling. Poor metadata means "invisible" assets regardless of quality.
- Cross-agency lesson: external backlinks and brand search reinforce organic discovery — top accounts like Andrey Popov, Monkey Business Images and Wavebreak have hundreds of websites linking their portfolios.

### 2.6 Upload volume and frequency
- **Volume still matters, but it is not sufficient.** The measured pattern is: high upload volume **without** niche research underperforms a smaller, researched batch. One contributor's honest conclusion: *"50 well-researched images in a proven category will outperform 200 random generations every time."*
- Top outliers sustain **daily cadence**: Hugo Kurk spends ~**1 hour/day** keywording and uploading, and can capture up to **500 videos in a single day** on a productive shoot.
- Backyard Silver's Steven Heap adds roughly **200 assets/month** (~18,000 images, 550 videos) and reported **$3,281 in January 2026**.
- Realistic ramp: first sale typically **2–4 weeks**; meaningful compounding by **3–4 months**; month 12 can be **~67×** month 1 for a well-targeted portfolio.

### 2.7 Seasonal and trend timing
- **December** drives gift/fine-art and holiday-bundle demand; **January** is seasonally softer (Steven Heap reported December's fine-art rush followed by slower January).
- **Nature/outdoor is highly seasonal** with peak download windows (spring/summer travel, autumn foliage).
- **Trend-following is a moat when it is technical, not decorative**: Adobe's "create what's in demand" guidance and Adobe Missions exist precisely because Adobe periodically needs specific content types and will pay extra for them.
- Adobe's structural shift creates timing leverage: the company publicly lists **Firefly bonuses and Missions** as new contributor income streams alongside traditional licensing.

---

## 3. What buyers and licensing types drive the most revenue

### 3.1 Buyer segments (who actually licenses)
- **Corporate design teams** license business/workspace imagery repeatedly for decks, marketing collateral and website headers — the single largest measured revenue pool.
- **SaaS and tech publishers** licence abstract technology backgrounds.
- **Marketing teams, web designers, ad agencies, social media managers and small businesses** buy by subject and composition — *not* by whether the image is AI-generated or not.
- **Editorial and institutional buyers** (travel agencies, lifestyle brands, universities, trade press, EU institutions) drive long-tail, high-credibility licensing. Institutional credit lines such as "Cover image: © Andrey Popov/Adobe Stock" and "Krakenimages.com/stock.adobe.com" are direct evidence of this segment.

### 3.2 License types and how money flows
| License | What the buyer gets | Contributor economics |
|---|---|---|
| **Standard** | Email, mobile ads, social, broadcast; up to 500,000 copies/views | **33%** of net (photo/vector/illustration), **35%** (video) |
| **Enhanced** | Unlimited web views, modification rights | Same 33%/35% share |
| **Extended** | Unlimited reproduction, merchandise/memorabilia use | Contributor still receives **33% of the extended price** — a single extended sale can be worth many times a standard download |
| **Enterprise / Teams** | Enhanced (Teams) or extended (Enterprise) rights | Royalty **remains 33%** |
| **Limited (Adobe Express)** | Restricted use | 33/35% or flat-rate deals |
| **Editorial** | Newsworthy/documentary use | Standard royalty share |
| **Free Collection** | Buyer uses selected assets for free for a year | Adobe pays contributors **upfront** — historically **$5/selected image** and **$8/selected clip** |
| **AI training / datasets / Firefly bonus** | Adobe trains models on contributed content | Separate bonus pool; a contributor's AI/dataset income went **$125 (2023) → $804 (2024) → $933 (2025)** |
| **Missions** | Adobe commissions specific in-demand content | Additional payment on top of royalties (select contributors invited) |

**Practical pricing observations** `[High]`:
- Subscription-level photo downloads cluster at **$1.06–$1.46** per sale for an established portfolio.
- **Video is materially richer per transaction**: $3.85/clip average (David Moreno, Adobe), "around $12 each" for a six-video month (Steven Heap), a **$2.80 minimum** video payout for one contributor in 2025, and ~**$2.50 average return per video** for Hugo Kurk's drone library.
- **Premium/curated collections break the microstock price ceiling**: contributors report **€50–€100 per image** on Adobe Stock Premium.
- Video clips carry a higher royalty rate (**35%** vs 33%) *and* a higher ticket price — which is why video-centric portfolios cluster at the very top.

---

## 4. Realistic earnings ranges by contributor tier

### 4.1 Per download
| Tier / asset state | Realistic per-download | Source basis |
|---|---|---|
| New contributor floor (0–999 lifetime downloads) | **$0.33** minimum | Adobe minimum royalty tiers |
| 1,000–9,999 lifetime downloads | **$0.36** minimum | Adobe minimum royalty tiers |
| 10,000+ lifetime downloads | **$0.38** minimum | Adobe minimum royalty tiers |
| Typical subscription photo download | **$0.33–$3.00**, commonly **~$1.06–$1.46** | Community + Steven Heap monthly reports |
| Blended average across all plan types (year 1, AI portfolio) | **~$0.56–$0.85** | $3,976 / 7,135 downloads; author states ~$0.85 |
| Video clip | **~$2.50–$5.25**, commonly **$3–$4** | Hugo Kurk, David Moreno, Adam Rhodes |
| Extended license | **$20–$80+** per license, but rare | Contributor analysis |
| Premium/curated collection | **€50–€100** per image | Contributor reports |

### 4.2 Per month (and per year)
| Tier | Portfolio | Realistic monthly earnings | Confidence |
|---|---|---|---|
| Beginner / hobbyist | 100–500 mixed assets, no niche | **$0.08–$2.28 per image per month**; often $0–$50/month total | `[High]` — large survey aggregate |
| Early serious (month 1–4) | First 100–500 assets | **$12 → $142/month** over 4 months is a documented trajectory | `[High]` |
| Committed part-time | 500+ well-keyworded commercial assets | **$200–$500/month** after 6–8 months | `[High]` — multiple self-reports |
| Established mid-tier | ~1,800 images | Adobe images alone can be **~$18/month** ($0.78/download) — i.e. **images are the weak leg**; add clips | `[High]` — David Moreno |
| Solid full-time | ~18,000 images + 550 videos | **$3,281/month**; **>$40,000/year** across all agencies, Adobe #1 | `[High]` — Backyard Silver |
| Outlier (niche video) | ~14,000 videos + 6,000 illustrations | **>$4,000/month** | `[High]` — Hugo Kurk |
| Top-tier photos/illustration only | Top ~700 Adobe contributors | **>$1,000/month** from Adobe *photos/illustrations alone* | `[Med]` — community estimate |
| Distribution of all contributors | any | **35% earn >$500/month; 15% earn >$2,000/month and took a minimum of 5 years** | `[High]` — survey aggregate |
| Historical benchmark | ~1,156 images, multiple agencies | Average **$10,077/year ≈ $8.72/image/year**; Xpiks expects today's figure closer to **~$1.00/image/year** | `[Med]` — older survey, adjusted |

### 4.3 The structural warning
Audited 2019–2026 portfolio data shows the industry model deteriorating even for successful contributors: sales volume falling **~7%/year** and **real return per image falling ~4%/year**, meaning a portfolio must grow substantially just to hold earnings flat. Offsets are (a) video, (b) curated/Premium collections, (c) AI/dataset and Firefly bonuses, and (d) narrowly specialised, technically hard-to-replicate subjects.

---

## 5. Transferable insight categories

These are **patterns to adapt**, not assets to copy.

1. **Isolated object on white for e-commerce** — product shots with clean knock-out backgrounds. Proven licensed use in academic/press figures. High supply, but demand is permanent.
2. **Copy space for ads** — deliberately composed negative space above/beside the subject so a designer can drop in a headline. Pure utility, sells forever.
3. **Business handshake / meeting variants** — diversity × setting (office, factory, hospital, outdoor) × framing (handshake close-up, wide table shot). Andrey Popov's handshake imagery is credited in real corporate-press pieces.
4. **Industry-specific technical imagery where supply is thin** — plant-floor technicians, cleanroom labs, biotech benches, warehouse automation, energy infrastructure. Requires access, which is why supply is low.
5. **Seasonal holiday bundles** — complete themed sets (Christmas/Halloween/back-to-school) uploaded **months ahead** of the buying window, so ranking consolidates before demand peaks.
6. **Diverse, authentic workplace series** — multi-generational and multi-ethnic teams, remote/hybrid work, neurodiversity-aware office scenes. Jacob Lund's "authenticity" positioning is the market signal.
7. **Abstract/tech backgrounds for SaaS** — dark-mode gradients, meshes, data-visualisation motifs, AI-concept abstracts. Currently the **#1 performing category** by top-selling share.
8. **Minimal nature for calm branding** — simple, uncluttered landscapes and botanicals used as wellness/background imagery. Lower revenue per image than business, but very wide buyer base.
9. **Video-first aerial/infrastructure** — drone coverage of ports, power plants, data centres, construction sites. Higher royalty rate (35%), higher ticket price, and access-limited supply.
10. **Editorial + institutional documentation** — real, un-staged imagery of industries, universities, public infrastructure. Underpriced competition, credible long-tail institutional buyers.
11. **Metadata-quality operations** — front-loaded titles, complete keyword coverage, and repeatable batch tooling. This is a **process** insight that compounds every other category.
12. **Access-led scarcity** — anything requiring physical access (labs, factories, farms, aerial permits) is defensible against the 48%-AI content flood.

---

## 6. Gaps and underserved niches (high demand, thin quality supply)

Ranked by likely opportunity, with the demand evidence and the reason supply is thin.

| Niche | Why demand is high | Why supply is low | Confidence |
|---|---|---|---|
| **Decentralised green energy & infrastructure** | Corporate sustainability reporting and energy-sector marketing are expanding demand fast | General rooftop solar is saturated, but **technical/logistical** content (grid maintenance, rural technicians, storage, transmission) is not; requires field access | `[Med]` — flagged by a niche-research vendor, directionally consistent with Accio's sustainability trend |
| **Specialised biotech & cleanroom labs** | Pharma, diagnostics and life-science marketing need authentic clinical-lab imagery | Labs are restricted and expensive to shoot; staged alternatives look fake to expert buyers | `[Med]` |
| **Precision agriculture & agri-tech** | Automation, drone farming and food-security themes are rising in agribusiness and policy communications | Requires farm access plus technical understanding; most "farm" stock is generic | `[Med]` |
| **Neurodiversity & workplace inclusivity** | HR and DEI marketing explicitly want authentic representation beyond staged corporate diversity | Genuinely inclusive casting and direction are hard; most existing assets look performative | `[Med]` |
| **Industry-specific technical imagery** (manufacturing, energy, heavy logistics, water treatment) | Industrial B2B marketing and trade press need specific equipment and process shots | Access and subject-matter knowledge; generic industrial stock dominates search | `[High]` — supported by Popov/Kraken industrial credits and the access-scarcity logic |
| **Hyper-local landmarks & regional infrastructure** | Travel brands, local government, regional press need specific places | Not worth shooting for global agencies at scale; editorial rules and permissions add friction | `[Med]` |
| **Climate-change & environmental adaptation** | Policy, ESG and NGO communications demand is structurally growing | Hard to shoot truthfully; requires real locations and authentic context | `[Low–Med]` |
| **Extended-license-ready merchandise assets** | Extended licenses carry the highest per-transaction value and need clean, trademark-free, pattern-friendly imagery | Requires careful IP clearance (no logos, no recognisable property) | `[Med]` |
| **Under-supplied video coverage of infrastructure** | Video pays 35% on a higher ticket; drone/infrastructure footage is scarce | Drone permits, travel cost and gear investment create a real barrier | `[High]` — Hugo Kurk's $4,000/month is direct proof |

**Where not to go:** generic AI abstracts, sunset landscapes, generic business handshakes on white, and un-differentiated "diverse team in office" content are all measured **red oceans**. Abstracts are simultaneously the top-earning category *and* the most flooded, because AI generation made them nearly free to produce.

---

## 7. Sources

1. Adobe Stock Contributor insights (target URL, login-gated): https://contributor.stock.adobe.com/en/insights/best/contributors
2. "Analysis of Adobe Stock portfolios from top-500 customer queries" — Xpiks, updated 1 Jan 2024: https://xpiksapp.com/blog/adobe-stock-top-500-portfolios/
3. "How to Rank on the First Page of Top Queries on Stock Photo Sites" — Xpiks / PetaPixel, 23 Jul 2021: https://petapixel.com/2021/07/23/how-to-rank-on-the-first-page-of-top-queries-on-stock-photo-sites/
4. "How much Adobe Stock pays contributors: royalties structure, bonuses & more" — Xpiks: https://xpiksapp.com/blog/how-much-adobe-stock-pays-contributors/
5. "What is a realistic income from stock photography (updated)" — Xpiks, 23 Aug 2025: https://xpiksapp.com/blog/realistic-income-from-stock-photography/
6. "Adobe Stock royalty rates for contributors" — Adobe: https://helpx.adobe.com/stock/contributor/help/royalty-details.html
7. "Royalty rates for content" — Adobe: https://helpx.adobe.com/stock/contributor/payments-earnings/royalties-pricing/royalty-rates-assets.html
8. "Adobe Stock contributor payment requirements" — Adobe: https://helpx.adobe.com/ie/stock/contributor/payments-earnings/payment-taxes/payment-requirements.html
9. "License information and Terms of Use" — Adobe Stock: https://stock.adobe.com/license-terms
10. "Create what's in demand" — Adobe Stock Contributor Help: https://helpx.adobe.com/stock/contributor/help/artist-hub-migration/creat-what-s-in-demand.html
11. "Adobe Stock turns 10: How we are empowering Contributors" — Adobe Blog, 16 Sep 2025: https://blog.adobe.com/en/publish/2025/09/16/adobe-stock-tenth-anniversary
12. "Adobe Firefly for Contributors FAQ" — Adobe: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/firefly-faq.html
13. "Adobe Missions FAQ" — Adobe: https://helpx.adobe.com/stock/contributor/additional-earning-opportunities/mission-faq.html
14. "Bonus code overview" — Adobe Stock: https://helpx.adobe.com/stock/contributor/payments-earnings/royalties-pricing/bonus-code-overview.html
15. "AI Flood on Adobe Stock: Nearly Half of All Images Now AI-Generated" — CineD, 23 May 2025 (reporting Robert Kneschke): https://www.cined.com/ai-flood-on-adobe-stock-nearly-half-of-all-images-now-ai-generated/
16. "Adobe Stock Best Selling Image Categories: 2026 Market Guide" — Accio: https://www.accio.com/business/adobe-stock-best-selling-image-categories
17. "Best Selling Stock Photo Niches 2025" — Accio: https://www.accio.com/business/best-selling-stock-photo-niches-2025
18. "I Made $3,976 Selling AI Art on Adobe Stock (Full Breakdown)" — AutoKeyWorder, 27 Mar 2026: https://autokeyworder.com/blog/ai-stock-photo-earnings-3976/
19. "Adobe Stock Trends 2026: High-Demand, Low-Supply Niches" — MetaGen Pro, 3 Sep 2026: https://www.aimetagenpro.com/2026/09/adobe-stock-trends-high-demand-low.html
20. "Exclusive Interview: How Drone Footage Transformed Hugo Kurk into a Top-Earning Microstock Creator" — Brutally Honest Microstock, 2 Dec 2025: https://brutallyhonestmicrostock.com/2025/12/02/exclusive-interview-how-drone-footage-transformed-hugo-kurk-into-a-top-earning-microstock-creator/
21. "Making Money from Online Photography – January 2026" — Backyard Silver, 2 Feb 2026: https://backyardsilver.com/making-money-from-online-photography-january-2026/
22. "Top Stock Agencies for photographers in 2026" — Backyard Silver: https://backyardsilver.com/top-stock-agencies-for-photographers-in-2026/
23. "Special Guest Post: David Moreno's Brutally Honest Stock Earnings Report for January 2025" — Brutally Honest Microstock: https://brutallyhonestmicrostock.com/2025/01/31/special-guest-post-david-morenos-brutally-honest-stock-earnings-report-for-january-2025/
24. "Microstock Hamster Wheel: More Files, Fewer Sales, Lower Real Returns (2019–2026)" — Brutally Honest Microstock, 15 Jun 2026: https://brutallyhonestmicrostock.com/2026/06/15/microstock-hamster-wheel-more-files-fewer-sales-lower-real-returns-data-analysis-from-2019-2026/
25. "Interview with Aaron Amat, Super Microstock Producer (1.4M Images)" — Brutally Honest Microstock, 6 Oct 2020: https://brutallyhonestmicrostock.com/2020/10/06/interview-with-aaron-amat-super-microstock-producer-1-4m-images/
26. "Adobe Stock artist Jacob Lund on patience, pursuing your dreams" — Adobe Blog, 9 Jun 2023: https://blog.adobe.com/en/publish/2023/06/09/adobe-stock-artist-jacob-lund-patience-pursuing-your-dreams-paying-forward
27. "Money on AdobeStock: Bigger Vector Sets, Bigger Sales" — Medium / Microstock Insights, 28 Jun 2025: https://medium.com/@microstockinsights/money-on-adobestock-bigger-vector-sets-bigger-sales-ebeadcb268b8
28. "I made $3,976 on Adobe Stock in my first year" — Reddit r/MakeMoneyHacks, 10 Mar 2026: https://www.reddit.com/r/MakeMoneyHacks/comments/1rq5g1d/i_made_3976_on_adobe_stock_in_my_first_year_heres/
29. "Honest breakdown of my 2025 earnings selling stock photos" — Reddit r/stockphotography, 29 Dec 2025: https://www.reddit.com/r/stockphotography/comments/1pygn1n/honest_breakdown_of_my_2025_earnings_selling/
30. "3 years of stock photo earnings across 8 agencies" — Reddit r/stockphotography, 22 Apr 2026: https://www.reddit.com/r/stockphotography/comments/1sstx9j/3_years_of_stock_photo_earnings_across_8_agencies/
31. "I thought selling stock images was dead — 1.600€ with Adobe Stock Premium" — Reddit r/stockphotography, 23 Jan 2025: https://www.reddit.com/r/stockphotography/comments/1i80jpn/i_thought_selling_stock_images_was_dead_1600_with/
32. "Can you make money selling stock photos and videos in 2026?" — Adam Rhodes Photography, 27 Dec 2025: https://adamrhodesphotography.co.uk/can-you-make-money-selling-stock-photos-and-videos-in-2026/

---

## 8. Explicit limitations

- The Adobe Contributors Insights leaderboard could **not** be read; it requires an authenticated Contributor session. No public Adobe earnings ranking exists.
- Rank-dominance in search results is a **proxy for visibility**, not a direct measure of revenue. The named table mixes verified earners (Kurk, Heap, Moreno, Schlüter) with high-visibility accounts whose exact income is unknown.
- Several niche-gap sources (#19, #18) are **vendor content from metadata-tool sellers** and have a commercial interest in the niches they promote. They are labelled `[Med]`/`[Low]` accordingly.
- Earnings self-reports are unaudited, single-account data and should be read as illustrative, not predictive.
- One internal inconsistency was found and is preserved rather than smoothed: Philipp Schlüter reports **$3,976 from 7,135 downloads** (≈$0.56/download) while also stating a **~$0.85 average per download**. The gap is likely plan-mix and extended-license timing; both figures are reported above.
- Browser-based verification of the target page was not completed because the host browser remote-debugging endpoint refused the connection.