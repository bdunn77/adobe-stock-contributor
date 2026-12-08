# Adobe Stock Contributor Submission Requirements — Implementation Spec

Compiled 2026-09-17. Every claim is tied to its source URL. Pages were retrieved via Wayback Machine snapshots or the live `contributor.stock.adobe.com` host; the live `helpx.adobe.com` pages return HTTP 403 to non-browser clients.

**Retrieval note / confidence flags**
- Most `helpx.adobe.com/stock/contributor/...` pages could not be fetched live (HTTP 403, Akamai). Content below was read from Wayback snapshots of those exact URLs (2024–2026 captures), which show "Last updated" dates of Jun 11–12 2026 / Jul 31 2026 / Aug 18 2026. Treat as authoritative but verify live before shipping.
- Two requested pages could NOT be retrieved: the canonical *"Tips for effective titles and keywords"* page (`.../metadata/tips-effective-titles-keywords.html`) has no Wayback capture and 403s live; `.../content-policies/acceptable-content.html` resolves to a tracker pixel / redirect stub, not a content page. Numeric title/keyword limits below therefore come from the **CSV requirements** page and the **vector metadata** page instead. Marked `UNVERIFIED` where a claim depends on the missing page.
- Conflict found: CSV requirements says releases must be JPEG; the release-upload page says releases can only be PDF (≤10 MB). Flagged in §2.

---

## 1. Technical image requirements

### 1.1 Photos
Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-photos/technical-legal-requirements-photo-submission.html
- **Image resolution:** 4 MP – 100 MP (megapixels).
- **File size:** Maximum 45 MB (megabytes).
- **Format:** JPEG only, with sRGB color profile.
- **Content:** Free of any watermarks, timestamps, or branding.
- **Quality:** Sharp focus and well-lit.
- Adobe: "Resize your photos accurately to maintain clarity and detail" (no numeric upscale cap stated on this page).
- **Formats by content type** — Source: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/content-policies/content-upload-guidelines.html
  - Photos: JPEG (.jpg); resolution minimum 4 MP.
  - Illustrations: JPEG (.jpg), AI (.ai), EPS (.eps), SVG (.svg).
  - Vectors: AI (.ai), EPS (.eps), SVG (.svg).
  - Generative AI: JPEG (.jpeg), AI (.ai), EPS (.eps), SVG (.svg); `Generative AI` must be selected during upload.
  - Videos: MOV or MP4, H.264 codec.
  - Video/motion-graphics templates: AET (.aet), PRPROJ (.prproj), MOGRT (.mogrt).
  - Design templates: PSDT (.psdt), AIT (.ait), INDT (.indt).

### 1.2 Illustrations
Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-illustrations/technical-legal-requirements-illustration-submission.html
- **File format:** JPEG only.
- **Color space:** sRGB.
- **Image resolution:** Minimum 4 MP; Maximum 100 MP.
- **Maximum file size:** 45 MB.
- **Scanned/hand-drawn work:** minimum 300 ppi.
- **Must not contain:** watermarks, timestamps, branding.
- Files that are too small, excessively compressed, or include borders/frames may be refused.

### 1.3 Vectors (AI/EPS/SVG)
Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-vectors/technical-requirements-for-vector-submissions.html
- **Maximum file size:** 45 MB.
- **Minimum artboard size:** 15 MP.
- **Maximum artboard size:** 65 MP.
- **Document color mode:** RGB.
- **Artboard offset:** (0,0) upper-left corner.
- EPS note: export at ≥15 MP or use "High Resolution" Transparency Presets; >15 MP files may export EPS Transparency Presets at **72 PPI** to stay under 45 MB.

### 1.4 Videos
Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-videos/technical-requirements-for-video-submissions.html
- **Format:** MOV, MPG, or MP4.
- **Duration:** minimum 5 seconds; maximum 60 seconds. (Vertical: 10–30 s recommended.)
- **File size:** maximum 3900 MB (3.9 GB).
- **Standard frame rates:** 23.98, 24, 25, 29.97, 30, 50, 59.94, 60.
- **Codecs:** recommended ProRes or H.264; also accepted MPEG 2, MPEG 4, Motion JPEG (MJPEG), PNG.
- **Horizontal resolutions:** 1920x1080 (HD), 2048x1080 (2K), 3840x2160 (UHD), 4096x2160 (4K), 4096x2304 (4K-16x9). Clips up to 1920 px wide, or full DCI 4K at 4096 px wide.
- **Vertical resolutions:** 2304x4096, 2160x4096, 2160x3840, 1080x1920 (9:16). Add keywords "vertical" and "video".
- **Square resolutions:** 1080x1080, 2160x2160 (1:1).
- Upload native frame size; avoid resizing unless footage is 4K or higher.

### 1.5 Upscaling / noise / artifacts / JPEG quality
- **Upscaled videos rejected** (e.g., HD→4K). Source: https://helpx.adobe.com/stock/contributor/content-moderation/common-reasons-content-refusal.html
- **AI upscaling limit:** "increase the file size of your generated file to meet the Adobe Stock minimum file size requirement of 4 megapixels… don't go beyond 6 to 8 megapixels." Source: https://stock.adobe.com/pages/artisthub/pdf/generative-ai-guide.pdf (retrieved via Wayback: https://web.archive.org/web/2026/https://stock.adobe.com/pages/artisthub/pdf/generative-ai-guide.pdf)
- **Noise/artifacts:** avoid artifacts and noise from over-editing; use high ISO carefully (introduces noise); clean sensor dust. Source: https://helpx.adobe.com/stock/contributor/content-moderation/quality-technical-standards-reasons-content-refusal.html
- **Moderator checks:** sharpness, exposure, resolution, noise, compression, artifacts, clarity. Source: https://helpx.adobe.com/stock/contributor/content-moderation/content-moderation.html
- **JPEG quality (numeric 1–100):** no Adobe-published numeric value found. `UNVERIFIED`.
- **DPI:** no global photo DPI requirement found; 300 ppi applies to scanned illustrations; 72 PPI refers to EPS transparent previews / some template outputs. `UNVERIFIED for photos`.

---

## 2. Metadata rules

Source (authoritative field limits): https://helpx.adobe.com/stock/contributor/manage-your-portfolio/csv-requirements-content.html

| Field | Limit | Rules |
|---|---|---|
| Filename | 30 characters max | Exact filename incl. extension (e.g. Myphoto1.jpg, Myvideo1.mov) |
| Title | **70 characters max** | Plain text description without commas or special characters |
| Keywords | **50 keywords max** | Comma-separated list ordered by importance; be descriptive; avoid technical metadata |
| Category | n/a | Enter the **number** of the category that best describes the content |
| Releases | 30 characters max | Exact model/property release filename |

CSV file specs (same page): CSV only (.csv); rejects .xls/.xlsx; max **5,000 rows** per file; max **1 MB**; UTF-8 required.

### Keyword ordering / priority
- "The first 10 keywords carry the most weight in search results." Source: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/metadata/change-order-keywords.html
- Portal auto-suggests a title and **up to 25 keywords** when none are embedded; first ten prioritized. Source: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/metadata/keywords-metadata-submitting-vectors.html

### Title style rules
- For AI: "Write a title that describes the main subject… without including the words 'generative AI' or technical parameters from your prompt." Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/submit-generative-ai-content.html
- Titles/keywords must accurately describe content (moderator criterion). Source: https://helpx.adobe.com/stock/contributor/content-moderation/content-moderation.html
- Vectors: "Write clear, relevant titles that describe your vector." Source: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/metadata/keywords-metadata-submitting-vectors.html
- Detailed title/keyword style guidance lives on the unreachable *tips-effective-titles-keywords* page. `UNVERIFIED`.

### Category selection
- Adobe Sensei auto-suggests categories; choose the closest if none fits. Source: https://helpx.adobe.com/stock/contributor/help/categories.html

### Releases
- Release upload: **releases can only be PDFs, max 10 MB**; one release per person; group/digitally combined forms not accepted. Sources: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/model-property-releases/upload-a-model-or-property-release.html and https://helpx.adobe.com/stock/contributor/content-policies-guidelines/model-property-releases/model-release-requirements.html
- **CONFLICT:** the CSV page states the Releases column requires "JPEG format required" for the release file. Live behavior: releases are PDFs. Treat PDF ≤10 MB as the operative rule; confirm with Adobe before codifying the CSV/JPEG wording.

---

## 3. Content policies

### 3.1 What is prohibited
Source: https://helpx.adobe.com/stock/contributor/get-started/manage-your-account/account-submission-guidelines.html
- Logos, brands, copyrighted designs; famous landmarks/buildings requiring property releases; mimicking well-known artwork, visual styles, or characters.
- Metadata: no company names/brands; no implying the content depicts an actual newsworthy event; no artist names, real people, or fictional character names in titles/keywords/AI prompts; no references to artists whose work is in copyright; no "in the style of / inspired by / influenced by / in the tradition of / drawing on".
- **Public domain content is not accepted.**
- Fraud/ranking manipulation → suspension/termination.
- **Hateful content:** violence/derogation based on race, culture, ethnicity, nationality, religion, immigration status, caste, gender, gender identity, sexuality, age, mental/medical/physical condition or disability; slurs; incitement; dehumanization; hate-based conspiracy theories.
- **Minors:** signed release from parent/legal guardian; nudity or suggestive material involving minors strictly prohibited.
- **Nudity:** no nudity or sexually explicit/pornographic/illegal themes.
- **Self-harm:** prohibited.
- **Violence:** prohibited (threatened or actual harm, physical/psychological).
- **Gore:** excessive gore, blood, bodily fluids, mutilation, dismemberment.
- **Profanity** and obscene/offensive language or gestures.
- No using other contributors' work as reference; no mirroring others' titles/keywords/prompts/visuals.

### 3.2 Model releases
Source: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/model-property-releases/model-release-requirements.html
- Required for: portraits; close-ups of body parts (even without faces); self-portraits (sign as model and photographer); people in background; audio with identifiable voices; illustrations/vectors based on real individuals; clothing/products featuring recognizable faces.
- Exempt: abstract/fully fictional illustrations; non-identifiable crowds; back views with no recognizable features; animals/objects/scenes without identifiable features.
- Submission: one release per person; clearly dated signatures; no digital stitching; witnesses must not be the depicted person or photographer (unless Acrobat Sign); minors need parent/guardian signature; Acrobat Sign requires a reference image.
- Identifiability includes face, voice, tattoos, clothing, or specific surroundings. Source: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/model-property-releases/model-release-overview.html

### 3.3 Property releases
Source: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/model-property-releases/property-release-requirements.html
- Required: private home clearly visible; artwork in gallery or street mural; recognizable product/design; tattoos when focal point / depict a recognizable person / are trademarked or copyrighted.
- Not required: public landscape/beach with no private elements; generic building with no distinct/branded features; national monuments/public-domain buildings → depends.
- **Currency:** if more than **75%** of banknotes are visible, content is refused.
- Named universally recognizable products that cannot be accepted even without logos: Rubik's Cube, Red Cross, Christian Louboutin red-soled shoes, Hershey's Kisses, Apple devices, Lego/Duplo, Crayola, Louis Vuitton, Academy Award "Oscar" statuette, UPS brown uniform.
- Famous animals (Grumpy Cat, Doug the Pug, Tyson the skateboarding bulldog, Jiffpom) and zoo animals require property releases.
- Known-restrictions master list (landmarks/venues): https://helpx.adobe.com/stock/contributor/content-policies-guidelines/content-policies/known-restrictions.html

### 3.4 Illustrative editorial (separate lane)
- Cannot feature recognizable people; no restricted events (conventions, sports games); no tight crops of copyrighted/trademarked material; limited to non-commercial/newsworthy/commentary context. Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-illustrative-editorial-content/basic-requirements-illustrative-editorial-content-submission.html
- **Generative AI content cannot be submitted as Illustrative Editorial.** Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/submit-generative-ai-content.html

---

## 4. AI-generated content rules

Primary sources:
- https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/generative-ai-content-guidelines.html
- https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/submit-generative-ai-content.html
- https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/adobe-stock-generative-ai-faq.html
- https://stock.adobe.com/pages/artisthub/pdf/generative-ai-guide.pdf

**Allowed?** Yes — images, vectors, videos created with generative AI tools are accepted if properly labeled and within policy.

**Disclosure / tagging (mandatory):**
- **"Created using generative AI tools"** checkbox is required for ALL content created with generative AI (wholly or partially). Failure to select → file rejection.
- **"People and Property are fictional"** checkbox required if the image/video features a fictional person or property (i.e., it was not based on a real person but visually resembles one).
- Label as generative AI when tools changed/augmented/added a new primary subject: new person/animal/object added; accuracy compromised; significant changes to a human subject; recoloring the primary subject.
- Not obligated to label: extending the background; removing IP/copyrighted designs; retouching out distracting objects/people; recoloring the background.

**Content type mapping:**
- Photo-realistic images that could have been taken with a camera → submit as **Photos**.
- All other AI images → **Illustrations**.
- Scalable vector outputs → **Vectors**.

**Banned in AI prompts / titles / keywords:**
- Artist names (including single-name artists), real people's names, fictional character names.
- References to creative works still in copyright; names of government agencies; third-party intellectual property.
- Descriptions implying the content depicts an actual newsworthy event.
- Phrases such as "...in the style of...", "...inspired by...", "...influenced by...", "...in the tradition of...", "...drawing on...".
- Example prohibited reference terms include: Banksy, Dale Chihuly, Yayoi Kusama, Joy Ang, Frank Gehry; Emily Johnson, Byeol Kim, Gaultier de Chiel, Doina Ciobanu, Ishikawa Yuki; Spiderman, Pikachu, Catwoman, Gandalf, Daenerys Targaryen. Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/content-policy-artist-names-real-known-people-fictional-characters.html

**Model release for AI people:**
- Any AI content that depicts, is based on, or is intended to portray an identifiable person requires a model release.
- Prompts using images of real people require a signed model release uploaded with the submission.
- Property release required for recognizable real property.
- If not based on a real person but resembles one → select "People and Property are fictional" (no release).

**Anti-spam:**
- Submit a **maximum of three iterations of similar assets**; excessive similar submissions may cause account blocking/termination. Source: adobe-stock-generative-ai-faq.html
- Do not submit multiple versions from the same prompt or similar iterations. Source: generative-ai-content-guidelines.html

**AI quality requirements:**
- Anatomically correct features; no malformed objects; no unrealistic shadows/depth/lighting; no render artifacts; no embedded text, signature watermarks, or model inconsistencies. Sources: generative-ai-content-guidelines.html; generative-ai-photo-submission-guidelines.html
- Vectors: must be reworked to be as easy to edit as a hand-made vector; only original editable scenes, simple easily-editable shapes on transparent backgrounds, or seamlessly tiling patterns. Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/generative-ai-vector-submission-guidelines.html
- Premium Collection AI: needs sophisticated art direction, post-production, accurate metadata, unique + commercially relevant content. Source: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/generative-ai-premium-collection-guidelines.html

**Artist-name policy by content type** (Source: content-policy-artist-names-real-known-people-fictional-characters.html):

| Content type | Commercial use | Illustrative editorial |
|---|---|---|
| Photos and illustrations | Not acceptable | Acceptable |
| Vectors | Not acceptable | Acceptable |
| Videos | Not acceptable | Not acceptable |
| Generative AI | Not acceptable | Not acceptable |
| 3D models | Not acceptable | Not acceptable |
| PNGs with transparency | Not acceptable | Not acceptable |

---

## 5. Adobe Stock category code list (1–21)

Source: https://helpx.adobe.com/stock/contributor/help/categories.html ("Adobe Stock categories by number")

1. Animals — animals, insects, or pets, at home or in the wild
2. Buildings and Architecture — homes, interiors, offices, temples, barns, factories, shelters
3. Business — people in business settings, offices, business concepts, finance, money
4. Drinks — beer, wine, spirits, other drinks
5. The Environment — nature or the places we work and live
6. States of Mind — people's emotions and inner voices
7. Food — anything focused on food and eating
8. Graphic Resources — backgrounds, textures, symbols
9. Hobbies and Leisure — pastimes bringing joy/relaxation
10. Industry — work and manufacturing
11. Landscape — vistas, cities, nature, locations
12. Lifestyle — environments and activities of people at home, work, play
13. People — all ages, ethnicities, cultures, genders, abilities
14. Plants and Flowers — close-ups of the natural world
15. Culture and Religion — traditions, beliefs, cultures worldwide
16. Science — applied, natural, medical, theoretical sciences
17. Social Issues — poverty, inequality, politics, violence, social issues
18. Sports — sports and fitness incl. football, basketball, hunting, yoga, skiing
19. Technology — computers, smartphones, VR, productivity tools
20. Transport — cars, buses, trains, planes, highways
21. Travel — travel, culture, lifestyles

(CSV `category` column takes the integer 1–21: https://helpx.adobe.com/stock/contributor/manage-your-portfolio/csv-requirements-content.html)

---

## 6. Common rejection reasons for AI stock images (and fixes)

Sources: https://helpx.adobe.com/stock/contributor/content-moderation/common-reasons-content-refusal.html ; https://helpx.adobe.com/stock/contributor/content-moderation/quality-technical-standards-reasons-content-refusal.html ; https://helpx.adobe.com/stock/contributor/content-moderation/content-moderation.html ; https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/adobe-stock-generative-ai-faq.html

| Rejection | Cause | Fix |
|---|---|---|
| Unlabeled AI | "Created using generative AI tools" not selected | Always select it for wholly/partially AI content |
| Mislabeled non-AI | Content not AI but labeled AI | Only label genuine AI content |
| Fictional not flagged | AI person/property not based on a real subject but resembles one | Select "People and Property are fictional" |
| Missing/incorrect model or property release | Identifiable real person/property without valid release | Upload signed PDF release (≤10 MB), one per person; correct dates/names |
| Release technical defect | Illegible/incomplete signature, same release reused for different models, inconsistent info | Correct the release; moderation sets status to "Remind to complete" |
| Artist/IP reference | Artist names, real people, fictional characters, "in the style of", copyrighted works, govt agency names in prompt/title/keywords | Remove all such references |
| Newsworthy implication | Title/keywords imply a real event depiction | Rewrite neutral, descriptive metadata |
| Anatomical errors | Extra limbs/fingers, distorted faces, malformed objects | Inspect at 100%; regenerate or omit |
| Render artifacts / surreal distortion | Unrealistic shadows, depth, lighting, distortions | Regenerate; do not upscale to fix quality |
| Similar/spam content | Multiple near-identical iterations from one prompt | Max 3 similar iterations; diversify concepts |
| Technical quality | Blur, overprocessing, noise, compression artifacts | Re-edit; check at 100% zoom |
| Resolution too low | Below 4 MP minimum | Upscale carefully — don't exceed 6–8 MP for AI |
| Watermarks/branding/embedded text | Visible signature, watermark, logo, text | Remove before submitting |
| Wrong content type | Photo-realistic AI submitted as Illustration (or vice versa) | Photo-realistic → Photos; otherwise Illustrations |
| Submitted as Illustrative Editorial | AI cannot be Illustrative Editorial | Use standard commercial submission |
| IP/property in frame | Logos, trademarks, distinctive products, ticketed/restricted locations, modern architecture, copyrighted art | Remove, crop, or obtain release; check known-restrictions list |
| Currency | >75% of banknotes visible | Reframe so <75% visible |
| Nudity/sexual content | Prohibited | Do not submit |
| Violence/gore/self-harm | Prohibited | Do not submit |
| Hateful/slurs | Prohibited | Do not submit |
| Profanity/offensive gestures | Prohibited | Do not submit |
| Public domain content | Not accepted | Do not submit as public domain |
| Account manipulation | Fake engagement/ranking manipulation | Prohibited |

---

## Appendix A — Source URL index

- Contributor hub: https://helpx.adobe.com/stock/contributor.html
- Content policies index: https://helpx.adobe.com/stock/contributor/content-policies-guidelines.html
- Content submission requirements: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/content-policies/content-submission-requirements.html
- Content upload guidelines: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/content-policies/content-upload-guidelines.html
- Known restrictions: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/content-policies/known-restrictions.html
- Photo technical + legal: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-photos/technical-legal-requirements-photo-submission.html
- Photo editing best practices: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-photos/photo-editing-best-practices.html
- Illustration technical + legal: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-illustrations/technical-legal-requirements-illustration-submission.html
- Vector technical: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-vectors/technical-requirements-for-vector-submissions.html
- Video technical: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-videos/technical-requirements-for-video-submissions.html
- Titles/keywords — vector metadata: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/metadata/keywords-metadata-submitting-vectors.html
- Keyword order: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/metadata/change-order-keywords.html
- Category list: https://helpx.adobe.com/stock/contributor/help/categories.html
- CSV requirements: https://helpx.adobe.com/stock/contributor/manage-your-portfolio/csv-requirements-content.html
- Model release requirements: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/model-property-releases/model-release-requirements.html
- Property release requirements: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/model-property-releases/property-release-requirements.html
- Upload a release: https://helpx.adobe.com/stock/contributor/content-policies-guidelines/model-property-releases/upload-a-model-or-property-release.html
- Account + submission guidelines (prohibited content): https://helpx.adobe.com/stock/contributor/get-started/manage-your-account/account-submission-guidelines.html
- Generative AI content guidelines: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/generative-ai-content-guidelines.html
- Submit generative AI content: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/submit-generative-ai-content.html
- Generative AI FAQ: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/adobe-stock-generative-ai-faq.html
- Artist names / known people / fictional characters policy: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/content-policy-artist-names-real-known-people-fictional-characters.html
- Generative AI photo guidelines: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/generative-ai-photo-submission-guidelines.html
- Generative AI vector guidelines: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/generative-ai-vector-submission-guidelines.html
- Generative AI video guidelines: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/generative-ai-video-submission-guidelines.html
- Generative AI Premium Collection: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/generative-ai-premium-collection-guidelines.html
- Distinct AI best practices: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-generative-ai-content/distinct-generative-ai-submission-best-practices.html
- Common refusal reasons: https://helpx.adobe.com/stock/contributor/content-moderation/common-reasons-content-refusal.html
- Quality/technical refusal reasons: https://helpx.adobe.com/stock/contributor/content-moderation/quality-technical-standards-reasons-content-refusal.html
- Moderation overview: https://helpx.adobe.com/stock/contributor/content-moderation/content-moderation.html
- Illustrative editorial basic requirements: https://helpx.adobe.com/stock/contributor/submit-your-content/submit-illustrative-editorial-content/basic-requirements-illustrative-editorial-content-submission.html
- Artist Hub generative AI guide PDF: https://stock.adobe.com/pages/artisthub/pdf/generative-ai-guide.pdf
- Contributor portal: https://contributor.stock.adobe.com/ (insights page requires Adobe ID sign-in)

## Appendix B — Unverified / open items
1. Numeric JPEG quality setting: no Adobe figure found.
2. Global photo DPI requirement: none published (only 300 ppi scanned illustrations, 72 PPI EPS previews/templates).
3. Canonical titles-and-keywords page (style rules, per-portal title/KW caps) not retrievable — no Wayback capture; live 403.
4. `acceptable-content.html` returns only a tracker pixel (redirect stub), not a content page; prohibited-content rules are covered by the account/submission guidelines.
5. CSV release-format conflict (JPEG vs PDF ≤10 MB) — resolve with Adobe.
6. All helpx content was read via Wayback snapshots dated to 2026 captures; re-verify against live pages before implementation.
