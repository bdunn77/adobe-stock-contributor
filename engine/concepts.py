"""Curated concept bank for Adobe Stock submission.

Each concept is derived from the demand research, NOT copied from any
contributor. Concepts are broad categories with prompt templates that render
unique, generic, trademark-free imagery.

Fields per concept:
  id            short slug used in filenames
  niche         human label
  category      Adobe Stock numeric category (1-21)
  content_type  "photo" (photo-realistic) or "illustration"
  aspect        default aspect ratio string accepted by Venice models
  keywords      base keyword list, most important first (max 49 enforced)
  title         human-readable title template
  prompts       one or more prompt templates; {variation} is expanded
  why           short rationale / demand evidence, for reporting

IMPORTANT: no concept may reference brands, real people, artists, logos,
public-domain assets, or 'in the style of' phrasing.
"""

from __future__ import annotations

# Adobe Stock category numbers
CATEGORIES = {
    1: "Animals",
    2: "Buildings and Architecture",
    3: "Business",
    4: "Drinks",
    5: "The Environment",
    6: "States of Mind",
    7: "Food",
    8: "Graphic Resources",
    9: "Hobbies and Leisure",
    10: "Industry",
    11: "Landscape",
    12: "Lifestyle",
    13: "People",
    14: "Plants and Flowers",
    15: "Culture and Religion",
    16: "Science",
    17: "Social Issues",
    18: "Sports",
    19: "Technology",
    20: "Transport",
    21: "Travel",
}

# --------------------------------------------------------------------------- #
# Demand-priority niches. Highest expected demand-to-supply ratio first.
# --------------------------------------------------------------------------- #
CONCEPTS: list[dict] = [
    {
        "id": "abstract_dataviz_bg",
        "niche": "Abstract data-visualisation backgrounds",
        "category": 8,
        "content_type": "illustration",
        "aspect": "16:9",
        "title": "Abstract digital data visualisation background with soft gradient",
        "keywords": [
            "abstract background", "data visualization", "gradient", "digital",
            "technology", "network", "futuristic", "blue", "minimal", "copy space",
            "business intelligence", "connection", "glow", "modern", "wallpaper",
            "design element", "backdrop", "innovation", "analytics", "mesh",
        ],
        "prompts": [
            "Abstract digital background, soft glowing gradient mesh of deep blue and violet, subtle data-visualisation grid lines, smooth bokeh light points, wide empty copy space on the right, clean professional technology aesthetic, high detail, no text",
            "Abstract flowing gradient background, teal to indigo, faint geometric network of connected nodes, minimal, elegant, generous negative space, corporate technology backdrop, ultra clean, no text",
        ],
        "why": "Abstract/graphic-layer content is the top-performing AI category per multiple sources and requires no photorealism.",
    },
    {
        "id": "tech_network_3d",
        "niche": "Abstract AI/technology network renders",
        "category": 19,
        "content_type": "illustration",
        "aspect": "16:9",
        "title": "Futuristic abstract network of glowing connected nodes on dark background",
        "keywords": [
            "artificial intelligence", "network", "technology", "connection", "node",
            "abstract", "futuristic", "neon", "data", "automation", "machine learning",
            "digital", "innovation", "glow", "cyber", "communication", "internet",
            "science", "background", "copy space",
        ],
        "prompts": [
            "Abstract three-dimensional network of glowing nodes linked by thin light lines, deep navy background, cyan and magenta accent light, depth of field, clean futuristic technology render, wide composition with negative space, no text",
            "Digital sphere formed by thousands of tiny connected points, dark background, cool blue glow, minimalist tech aesthetic, high detail render, no text",
        ],
        "why": "Neon node/agent-network renders dominate download-sorted tech searches; generic glyphs avoid IP issues.",
    },
    {
        "id": "workspace_minimal",
        "niche": "Clean minimal workspace (no people)",
        "category": 3,
        "content_type": "photo",
        "aspect": "3:2",
        "title": "Minimal tidy home office desk with laptop and copy space",
        "keywords": [
            "home office", "workspace", "desk", "laptop", "remote work", "minimal",
            "clean", "productivity", "business", "freelance", "modern", "interior",
            "copy space", "work from home", "technology", "empty", "organized",
            "daylight", "wooden desk", "professional",
        ],
        "prompts": [
            "Photorealistic minimal home office desk beside a bright window, light wooden table, closed silver laptop, small potted plant, notebook, soft natural daylight, shallow depth of field, generous empty space on the left, no people, no text, no logos",
            "Photorealistic clean modern desk workspace, neutral grey wall, laptop, ceramic mug, minimal stationery, soft diffused daylight, tidy and uncluttered, wide composition with copy space, no people, no text, no branding",
        ],
        "why": "Business & workspace imagery was the single highest revenue share in a measured AI portfolio (38%).",
    },
    {
        "id": "meeting_room_empty",
        "niche": "Empty modern meeting rooms",
        "category": 2,
        "content_type": "photo",
        "aspect": "3:2",
        "title": "Empty modern meeting room with large table and natural light",
        "keywords": [
            "meeting room", "office interior", "boardroom", "empty", "business",
            "modern", "corporate", "conference", "architecture", "interior design",
            "table", "chairs", "window", "daylight", "professional", "workspace",
            "clean", "minimal", "copy space", "building",
        ],
        "prompts": [
            "Photorealistic empty modern meeting room, long light wooden conference table, ergonomic chairs, floor-to-ceiling windows with soft daylight, neutral palette, clean architectural interior, wide angle, no people, no text, no logos",
            "Photorealistic contemporary boardroom interior, glass wall, minimal furniture, warm indirect lighting, uncluttered, subtle reflections on polished floor, no people, no branding",
        ],
        "why": "Named top-performing business subject with repeat corporate licensing.",
    },
    {
        "id": "recycling_circular",
        "niche": "Recycling and circular economy",
        "category": 5,
        "content_type": "photo",
        "aspect": "3:2",
        "title": "Sorted recyclable materials in clear containers for circular economy",
        "keywords": [
            "recycling", "sustainability", "circular economy", "waste management",
            "environment", "sorting", "plastic", "glass", "paper", "green",
            "eco friendly", "reuse", "responsible", "clean", "industry",
            "separation", "container", "resources", "planet", "concept",
        ],
        "prompts": [
            "Photorealistic close view of neatly sorted recyclable materials in transparent labelled-free containers, clean studio lighting, muted green and grey palette, shallow depth of field, no people, no text, no logos",
            "Photorealistic recycling sorting facility interior, conveyor gently blurred in background, clean bright industrial lighting, calm neutral tones, wide composition, no people, no signage, no text",
        ],
        "why": "High-barrier, low-supply niche with structural ESG/policy demand.",
    },
    {
        "id": "green_energy_infra",
        "niche": "Sustainable energy infrastructure",
        "category": 10,
        "content_type": "photo",
        "aspect": "16:9",
        "title": "Rows of solar panels at a clean energy facility under blue sky",
        "keywords": [
            "solar panels", "renewable energy", "sustainability", "green energy",
            "power plant", "infrastructure", "climate", "environment", "electricity",
            "technology", "industry", "blue sky", "clean", "future", "energy transition",
            "landscape", "modern", "efficiency", "outdoors", "copy space",
        ],
        "prompts": [
            "Photorealistic wide view of long rows of solar panels on a grassy field under a clear blue sky, soft late-afternoon light, clean modern renewable energy facility, no people, no text, no logos",
            "Photorealistic clean energy infrastructure, modern wind turbines on rolling green hills at golden hour, calm atmosphere, wide landscape composition, no text, no branding",
        ],
        "why": "Named 2026 demand wave; access-limited supply defends against AI flooding.",
    },
    {
        "id": "macro_texture",
        "niche": "Sensory macro textures",
        "category": 8,
        "content_type": "illustration",
        "aspect": "3:2",
        "title": "Extreme macro texture of natural surface with soft light",
        "keywords": [
            "macro", "texture", "detail", "close up", "surface", "pattern",
            "background", "abstract", "material", "natural", "sensory", "wallpaper",
            "minimal", "design", "tactile", "organic", "light", "copy space",
            "high resolution", "graphic resource",
        ],
        "prompts": [
            "Extreme macro photograph of a natural textured surface, fine grain detail, soft directional light creating gentle shadows, warm neutral beige tones, abstract but realistic, full-frame texture, no text",
            "Extreme macro of layered organic material, delicate ridges and pores, soft diffused lighting, muted earthy palette, tactile abstract background, high detail, no text",
        ],
        "why": "Adobe's 2026 'All the Feels' trend is explicitly texture/macro/sensory; textures avoid the generic-food trap.",
    },
    {
        "id": "isolated_object",
        "niche": "Isolated objects with copy space",
        "category": 8,
        "content_type": "photo",
        "aspect": "1:1",
        "title": "Single isolated object on clean white background with copy space",
        "keywords": [
            "isolated", "white background", "cutout", "object", "studio", "copy space",
            "product", "minimal", "design element", "clean", "simple", "still life",
            "commercial", "mockup", "blank", "ecommerce", "presentation", "concept",
            "neutral", "high key",
        ],
        "prompts": [
            "Photorealistic studio photograph of a plain unmarked ceramic mug isolated on a seamless pure white background, soft even lighting, subtle shadow, generous empty space, no text, no logo, no label",
            "Photorealistic single plain natural wooden bowl isolated on seamless white, soft studio light, gentle contact shadow, high key, clean commercial composition, no branding, no text",
        ],
        "why": "Isolated products on white remain a durable, permanent-demand workhorse for e-commerce.",
    },
    {
        "id": "concept_teamwork_objects",
        "niche": "Conceptual teamwork without faces",
        "category": 3,
        "content_type": "photo",
        "aspect": "3:2",
        "title": "Team of hands joining together over a table in a bright office",
        "keywords": [
            "teamwork", "collaboration", "hands", "together", "partnership", "team",
            "business", "meeting", "support", "unity", "success", "cooperation",
            "community", "trust", "office", "agreement", "diversity", "motivation",
            "close up", "concept",
        ],
        "prompts": [
            "Photorealistic close view of several diverse hands coming together in a supportive stack over a light wooden table, bright office background softly blurred, warm natural light, no faces visible, no text, no jewellery logos",
            "Photorealistic view from above of diverse hands joined in a circle over a desk with notebooks, bright clean office, warm daylight, no faces visible, no text, no logos",
        ],
        "why": "Captures connection/teamwork demand while avoiding AI-face rejection and buyer trust issues.",
    },
    {
        "id": "finance_abstract",
        "niche": "Financial data abstract panels",
        "category": 3,
        "content_type": "illustration",
        "aspect": "16:9",
        "title": "Abstract financial growth chart background in cool clean tones",
        "keywords": [
            "finance", "growth", "chart", "financial data", "investment", "business",
            "analytics", "abstract", "graph", "economy", "market", "trend",
            "technology", "background", "modern", "corporate", "professional",
            "copy space", "minimal", "infographic",
        ],
        "prompts": [
            "Abstract financial growth concept, smooth rising line and soft bar shapes rendered in translucent glass style, deep blue and white palette, clean dark-to-light gradient background, wide copy space, no text, no numbers, no logos",
            "Abstract corporate finance background, subtle upward trend geometry, layered translucent panels, cool blue and silver, minimal and elegant, no text, no currency, no branding",
        ],
        "why": "Business/Finance is Adobe's highest buyer-intent category; abstract form avoids over-supplied corporate cliche.",
    },
    {
        "id": "healthy_aging",
        "niche": "Active aging lifestyle (no identifiable faces)",
        "category": 12,
        "content_type": "photo",
        "aspect": "3:2",
        "title": "Active older adult walking outdoors in soft morning light",
        "keywords": [
            "active aging", "senior", "elderly", "health", "wellness", "lifestyle",
            "outdoors", "walking", "retirement", "fitness", "independence", "care",
            "happy", "park", "morning", "nature", "exercise", "age", "people",
            "concept",
        ],
        "prompts": [
            "Photorealistic rear and side view of an active older adult walking along a park path in soft morning light, casual neutral clothing, face not visible, blurred green background, warm hopeful mood, no text, no logos",
            "Photorealistic silhouette of an older adult stretching outdoors at sunrise, clean sky background, calm and dignified, face not visible, no text, no branding",
        ],
        "why": "Silver economy / active aging named a 2026 demand wave with pharma, insurance and travel budgets.",
    },
    {
        "id": "seasonal_q4_corporate",
        "niche": "Seasonal year-end corporate",
        "category": 15,
        "content_type": "photo",
        "aspect": "3:2",
        "title": "Warm winter holiday workspace decoration with soft bokeh lights",
        "keywords": [
            "holiday", "winter", "season", "decoration", "workspace", "corporate",
            "year end", "celebration", "warm", "bokeh", "festive", "desk",
            "office", "copy space", "minimal", "cozy", "tradition", "new year",
            "greeting", "concept",
        ],
        "prompts": [
            "Photorealistic minimal winter holiday decoration on a clean desk, small evergreen sprig and warm bokeh string lights, soft neutral tones, generous copy space, cozy professional mood, no text, no logos",
            "Photorealistic seasonal year-end office corner, subtle warm fairy lights, evergreen branches, neutral palette, shallow depth of field, elegant and understated, no text, no branding",
        ],
        "why": "Q4 is the highest-spend window; Adobe recommends producing seasonal sets months ahead.",
    },
    {
        "id": "industrial_technical",
        "niche": "Industry-specific technical imagery",
        "category": 10,
        "content_type": "photo",
        "aspect": "16:9",
        "title": "Modern industrial production line with precise machinery detail",
        "keywords": [
            "industry", "manufacturing", "production line", "machinery", "factory",
            "technology", "automation", "engineering", "equipment", "industrial",
            "precision", "metal", "process", "modern", "plant", "business",
            "infrastructure", "clean", "detail", "background",
        ],
        "prompts": [
            "Photorealistic interior of a modern automated production line, precise metal machinery, brushed steel surfaces, cool industrial lighting, clean and organized, wide composition with depth, no people, no text, no logos",
            "Photorealistic technical detail of industrial equipment components, machined metal, soft directional light, shallow depth of field, neutral grey palette, no branding, no text",
        ],
        "why": "High-barrier technical imagery where supply is thin because it requires access and subject knowledge.",
    },
    {
        "id": "clinical_lab_environment",
        "niche": "Clinical / laboratory environment (no faces)",
        "category": 16,
        "content_type": "photo",
        "aspect": "3:2",
        "title": "Clean bright modern laboratory bench with scientific equipment",
        "keywords": [
            "laboratory", "science", "research", "medical", "clean", "equipment",
            "biotechnology", "experiment", "modern", "medicine", "healthcare",
            "technology", "glassware", "clinical", "interior", "professional",
            "sterile", "white", "detail", "background",
        ],
        "prompts": [
            "Photorealistic clean modern laboratory bench, unlabelled glassware and scientific instruments, bright neutral lighting, white and soft grey palette, no people, no text, no logos",
            "Photorealistic minimalist clinical laboratory interior, stainless steel surfaces, soft even lighting, orderly and bright, no people, no signage, no branding, no text",
        ],
        "why": "Credentialed, release-sensitive high-barrier niche with thin AI competition.",
    },
    {
        "id": "nature_minimal_calm",
        "niche": "Minimal calm nature backgrounds",
        "category": 11,
        "content_type": "photo",
        "aspect": "16:9",
        "title": "Minimal calm misty landscape with soft layered hills",
        "keywords": [
            "minimal", "landscape", "nature", "calm", "mist", "fog", "hills",
            "peaceful", "serene", "background", "morning", "soft light", "horizon",
            "copy space", "tranquil", "wellness", "outdoors", "scenery", "green",
            "atmosphere",
        ],
        "prompts": [
            "Photorealistic minimal landscape of soft layered hills fading into morning mist, muted green and grey palette, gentle gradient sky, serene and uncluttered, wide composition with copy space, no people, no text",
            "Photorealistic calm misty lake at dawn, smooth water, minimalist horizon, soft pastel tones, tranquil mood, wide negative space, no text, no branding",
        ],
        "why": "Wide buyer base for calm/wellness branding imagery; distinct minimal treatment avoids generic-landscape saturation.",
    },
    {
        "id": "surreal_concept",
        "niche": "Surreal conceptual imagery",
        "category": 8,
        "content_type": "illustration",
        "aspect": "1:1",
        "title": "Surreal conceptual image of floating spheres in a cloudy sky",
        "keywords": [
            "surreal", "concept", "dreamlike", "imagination", "creative", "abstract",
            "sky", "clouds", "floating", "sphere", "artistic", "fantasy", "minimal",
            "unexpected", "modern", "background", "design", "visual", "ideas",
            "playful",
        ],
        "prompts": [
            "Surreal conceptual scene of smooth matte spheres floating gently among soft clouds in a pastel sky, calm dreamlike atmosphere, clean composition, no text, no logos",
            "Surreal minimal image of a small house shape floating above soft clouds at pastel sunset, poetic and calm, clean simple composition, no text, no branding",
        ],
        "why": "Adobe's 2026 'Surreal Silliness' trend is AI-forward by definition.",
    },
    {
        "id": "vertical_social_lifestyle",
        "niche": "Vertical social-native lifestyle",
        "category": 12,
        "content_type": "photo",
        "aspect": "9:16",
        "title": "Vertical minimal city cafe table scene with copy space",
        "keywords": [
            "vertical", "social media", "lifestyle", "modern", "bright", "minimal",
            "cafe", "table", "copy space", "mobile", "story", "aesthetic", "clean",
            "coffee", "interior", "young", "trendy", "phone", "background", "urban",
        ],
        "prompts": [
            "Photorealistic vertical composition of a minimal cafe table by a window, plain ceramic cup, soft daylight, bright airy tones, large clean copy space at the top, no people, no text, no logos",
            "Photorealistic vertical lifestyle still life, modern bright interior, simple objects on a neutral surface, soft natural light, generous negative space, no people, no branding",
        ],
        "why": "Native 9:16 demand is growing for social-first briefs; cropping loses most pixels so native capture matters.",
    },
    {
        "id": "transport_infrastructure",
        "niche": "Transport and infrastructure",
        "category": 20,
        "content_type": "photo",
        "aspect": "16:9",
        "title": "Modern clean road junction with smooth traffic light trails",
        "keywords": [
            "transport", "infrastructure", "road", "traffic", "city", "highway",
            "modern", "urban", "connection", "mobility", "evening", "light trails",
            "architecture", "travel", "background", "copy space", "engineering",
            "public transport", "outdoors", "concept",
        ],
        "prompts": [
            "Photorealistic modern multi-level road junction at dusk, smooth long-exposure light trails, clean geometric concrete forms, cool blue and warm amber palette, wide composition with sky copy space, no text, no logos",
            "Photorealistic clean city bridge infrastructure at blue hour, symmetrical lines, calm atmosphere, wide angle, no people, no signage, no branding",
        ],
        "why": "Infrastructure imagery requires physical access; demand from civic/policy and travel buyers.",
    },
    {
        "id": "education_workspace",
        "niche": "Education and learning workspace",
        "category": 9,
        "content_type": "photo",
        "aspect": "3:2",
        "title": "Minimal study desk with open notebook and warm soft light",
        "keywords": [
            "education", "study", "learning", "desk", "notebook", "school",
            "knowledge", "workspace", "minimal", "copy space", "student", "academic",
            "books", "light", "concept", "background", "organized", "creative",
            "inspiration", "modern",
        ],
        "prompts": [
            "Photorealistic minimal study desk, plain open notebook, pencil, warm soft window light, neutral tones, tidy composition with copy space, no people, no text, no logos",
            "Photorealistic overhead view of a clean study setup, generic closed books, notebook, soft daylight, warm neutral palette, no readable text, no branding",
        ],
        "why": "Education remains an evergreen demand area with repeat licensing by publishers.",
    },
]


# Titles specific to each prompt variant, in the same order as ``prompts``.
# One shared concept title made every variant of a concept look identical in
# Adobe search, and did not describe what the variant actually shows.
VARIANT_TITLES: dict[str, list[str]] = {
    "abstract_dataviz_bg": [
        "Abstract blue and violet gradient mesh background with data grid lines",
        "Abstract teal to indigo gradient background with subtle node network",
    ],
    "tech_network_3d": [
        "Glowing cyan and magenta node network on dark navy background",
        "Digital sphere made of glowing connected blue points",
    ],
    "workspace_minimal": [
        "Minimal wooden desk by a window with closed laptop and plant",
        "Tidy grey desk workspace with laptop mug and stationery",
    ],
    "meeting_room_empty": [
        "Empty modern meeting room with long wooden table and bright windows",
        "Contemporary glass walled boardroom with minimal furniture",
    ],
    "recycling_circular": [
        "Sorted recyclable plastic glass and paper in clear containers",
        "Modern recycling sorting facility interior with conveyor belt",
    ],
    "green_energy_infra": [
        "Rows of solar panels on a green field under clear blue sky",
        "Wind turbines on rolling green hills at golden hour",
    ],
    "macro_texture": [
        "Extreme macro of natural beige surface with fine grain texture",
        "Macro close up of layered organic material with soft ridges",
    ],
    "isolated_object": [
        "Plain ceramic mug isolated on seamless white background",
        "Plain wooden bowl isolated on seamless white background",
    ],
    "concept_teamwork_objects": [
        "Diverse hands stacked together over a light wooden table",
        "Diverse hands joined in a circle over a desk with notebooks",
    ],
    "finance_abstract": [
        "Abstract glass finance chart with rising line in blue and white",
        "Abstract financial trend panels in cool blue and silver tones",
    ],
    "healthy_aging": [
        "Older adult walking on a park path seen from behind",
        "Silhouette of an older adult stretching outdoors at sunrise",
    ],
    "seasonal_q4_corporate": [
        "Minimal winter desk decoration with evergreen sprig and warm bokeh",
        "Year end office corner with warm fairy lights and evergreen branches",
    ],
    "industrial_technical": [
        "Modern automated production line with brushed steel machinery",
        "Close up technical detail of machined industrial metal components",
    ],
    "clinical_lab_environment": [
        "Clean laboratory bench with unlabelled glassware and instruments",
        "Minimalist clinical laboratory interior with stainless steel surfaces",
    ],
    "nature_minimal_calm": [
        "Minimal layered hills fading into soft morning mist",
        "Calm misty lake at dawn with minimal pastel horizon",
    ],
    "surreal_concept": [
        "Surreal matte spheres floating among soft clouds in a pastel sky",
        "Surreal small house floating above clouds at pastel sunset",
    ],
    "vertical_social_lifestyle": [
        "Vertical minimal cafe table by a window with a plain ceramic cup",
        "Vertical bright interior still life on a neutral surface",
    ],
    "transport_infrastructure": [
        "Modern multi level road junction at dusk with light trails",
        "Clean modern city bridge at blue hour with symmetrical lines",
    ],
    "education_workspace": [
        "Minimal study desk with open notebook and warm window light",
        "Overhead view of a clean study desk with closed books",
    ],
}


# --------------------------------------------------------------------------- #
# Variation axes.
#
# Each concept has only two hand-written prompts, so re-running the same concept
# in a later batch used to reproduce the same image AND the same title. Each
# axis below composes a distinct scene instead: the concept's ``scene`` sentence
# combined with one subject and one treatment. Subjects cycle fastest, so
# variation 1..N are always different subject/treatment pairs and 3 x 3 = 9
# genuinely different images can be planned per concept.
#
# Entry shape:  "subjects":    [[prompt phrase, title phrase], ...]
#               "treatments":  [[prompt clause, title clause], ...]
# --------------------------------------------------------------------------- #
VARIATION_AXES: dict[str, dict] = {
    "abstract_dataviz_bg": {
        "scene": "An abstract technology background for a presentation or website hero, wide composition with a calm uncluttered surface",
        "subjects": [
            ["a soft gradient mesh of deep blue fading to violet", "deep blue to violet gradient mesh"],
            ["fine glowing network nodes linked by thin light lines", "glowing node network linked by light lines"],
            ["concentric flowing wave bands in cool teal and indigo", "flowing teal and indigo wave bands"],
        ],
        "treatments": [
            ["Keep a wide empty area on the right for copy space", "with copy space on the right"],
            ["Keep it minimal and evenly lit with generous negative space", "with generous negative space"],
            ["Let the edges fall softly out of focus for a calm backdrop", "with softly blurred edges"],
        ],
    },
    "tech_network_3d": {
        "scene": "A three dimensional digital technology visual for a dark presentation background",
        "subjects": [
            ["a glowing cyan and magenta node network", "glowing cyan and magenta node network"],
            ["a digital sphere made of glowing connected blue points", "digital sphere of glowing blue points"],
            ["stacked translucent data layers linked by threads of light", "stacked translucent data layers"],
        ],
        "treatments": [
            ["Centre it in dark empty space with a clean silhouette", "in dark space"],
            ["View it from a slightly low angle with depth of field", "from a low angle"],
            ["Place it above a subtle grid floor that fades into darkness", "over a fading grid floor"],
        ],
    },
    "workspace_minimal": {
        "scene": "A tidy modern home office desk photographed as an interior stock photo",
        "subjects": [
            ["a closed laptop, a small potted plant and a ceramic mug", "desk with laptop plant and mug"],
            ["an open notebook and a metal pen cup", "desk with open notebook and pen cup"],
            ["a single desk lamp and a folded notebook", "desk with a lamp and folded notebook"],
        ],
        "treatments": [
            ["Photograph it beside a large window in soft daylight", "beside a window in soft daylight"],
            ["Light it warmly from the side in the early morning", "in warm morning side light"],
            ["Keep it uncluttered and shot from a slight angle", "uncluttered from a slight angle"],
        ],
    },
    "meeting_room_empty": {
        "scene": "An empty modern meeting room photographed as an architectural interior",
        "subjects": [
            ["a long wooden table with a row of plain chairs", "meeting room with a long wooden table"],
            ["a glass walled boardroom with minimal grey furniture", "glass walled boardroom with grey furniture"],
            ["a small round table with two chairs by a bright window", "small round table by a bright window"],
        ],
        "treatments": [
            ["Take it from the doorway in bright daylight", "in bright daylight"],
            ["Let warm late afternoon light fall across the table", "in warm late afternoon light"],
            ["Keep it empty and symmetrical with clean lines", "empty and symmetrical with clean lines"],
        ],
    },
    "recycling_circular": {
        "scene": "A clean recycling and circular economy scene for a sustainability article",
        "subjects": [
            ["clear containers of sorted plastic, glass and paper", "sorted plastic glass and paper containers"],
            ["a clean sorting facility with a conveyor belt", "recycling sorting facility with a conveyor belt"],
            ["compressed bales of cardboard and metal in a bright yard", "compressed cardboard and metal bales"],
        ],
        "treatments": [
            ["Light it brightly and evenly so it looks orderly", "in bright even light"],
            ["Use cool daylight and keep the background clean", "in cool daylight"],
            ["Frame it close so the material texture is visible", "framed close on the material texture"],
        ],
    },
    "green_energy_infra": {
        "scene": "A renewable energy infrastructure scene for an environment or business article",
        "subjects": [
            ["rows of solar panels across a green field", "rows of solar panels on a green field"],
            ["wind turbines on rolling green hills", "wind turbines on rolling green hills"],
            ["a solar array on a modern flat rooftop", "solar array on a modern flat rooftop"],
        ],
        "treatments": [
            ["Under a clear blue sky at midday", "under a clear blue sky"],
            ["In warm golden hour light with long shadows", "in golden hour light"],
            ["With a softly hazy horizon and a calm mood", "with a softly hazy horizon"],
        ],
    },
    "macro_texture": {
        "scene": "An extreme macro texture study used as a natural background or design layer",
        "subjects": [
            ["the fine grain of a natural beige surface", "fine grain of a natural beige surface"],
            ["layered organic ridges in muted stone tones", "layered organic ridges in stone tones"],
            ["woven fibres of undyed natural fabric", "woven fibres of undyed natural fabric"],
        ],
        "treatments": [
            ["Rake the light from the side to reveal the relief", "in raking side light"],
            ["Keep the light flat and even with shallow focus", "in flat even light with shallow focus"],
            ["Shoot from directly above in warm neutral tones", "from above in warm neutral tones"],
        ],
    },
    "isolated_object": {
        "scene": "A single plain object photographed as an isolated studio product shot with generous copy space",
        "subjects": [
            ["a plain ceramic mug", "plain ceramic mug"],
            ["a plain wooden bowl", "plain wooden bowl"],
            ["a plain glass vase", "plain glass vase"],
        ],
        "treatments": [
            ["Light it with soft even studio light on a seamless white background", "isolated on a seamless white background"],
            ["Put it on a seamless light grey background with one soft shadow", "isolated on a light grey background"],
            ["Use a gentle top light on a seamless white background", "isolated on white with soft top light"],
        ],
    },
    "concept_teamwork_objects": {
        "scene": "A teamwork concept image showing only hands and objects, with no faces visible",
        "subjects": [
            ["several pairs of hands stacked together", "hands stacked together"],
            ["several pairs of hands joined in a circle", "hands joined in a circle"],
            ["hands passing a plain clipboard across a table", "hands passing a clipboard"],
        ],
        "treatments": [
            ["Over a light wooden table", "over a light wooden table"],
            ["Over a desk with notebooks and pens", "over a desk with notebooks"],
            ["Against a plain bright background", "against a plain bright background"],
        ],
    },
    "finance_abstract": {
        "scene": "An abstract financial growth visual for a business or investment article",
        "subjects": [
            ["a rising line chart on translucent glass panels", "rising line chart on glass panels"],
            ["stacked abstract trend columns in cool tones", "abstract trend columns in cool tones"],
            ["a soft curve of light rising over layered planes", "curve of light rising over layered planes"],
        ],
        "treatments": [
            ["In blue and white with a clean minimal finish", "in blue and white"],
            ["In silver and deep blue with soft reflections", "in silver and deep blue"],
            ["In teal and grey with generous empty space", "in teal and grey with empty space"],
        ],
    },
    "healthy_aging": {
        "scene": "An active ageing lifestyle photo showing movement and independence without a visible face",
        "subjects": [
            ["an older adult walking on a park path", "older adult walking on a park path"],
            ["an older adult stretching outdoors at sunrise", "older adult stretching at sunrise"],
            ["an older adult cycling slowly along a coastal path", "older adult cycling on a coastal path"],
        ],
        "treatments": [
            ["Photograph from behind so no face is visible", "seen from behind"],
            ["Show a soft distant silhouette", "as a soft distant silhouette"],
            ["Keep a distance and use warm natural light", "at a distance in warm natural light"],
        ],
    },
    "seasonal_q4_corporate": {
        "scene": "A neutral winter seasonal scene for a corporate or greeting card design, with no text or branding",
        "subjects": [
            ["a minimal desk arrangement with an evergreen sprig", "minimal winter desk with an evergreen sprig"],
            ["a small decorated evergreen tree on a plain desk", "small evergreen tree on a plain desk"],
            ["wrapped plain parcel boxes on a neutral table", "wrapped plain parcels on a neutral table"],
        ],
        "treatments": [
            ["With warm bokeh lights in the background", "lit by warm bokeh lights"],
            ["In soft cool daylight with clean shadows", "in soft cool daylight"],
            ["Against a plain neutral background", "against a neutral background"],
        ],
    },
    "industrial_technical": {
        "scene": "An industrial engineering scene for a manufacturing or technology article, with no logos or text",
        "subjects": [
            ["a modern automated production line", "modern automated production line"],
            ["a close detail of machined metal components", "machined metal components in close detail"],
            ["a row of precision valves on brushed steel pipework", "precision valves on brushed steel pipework"],
        ],
        "treatments": [
            ["In cool even factory light", "in cool even factory light"],
            ["With warm task lighting and shallow focus", "with warm task lighting"],
            ["Kept clean and symmetrical", "clean and symmetrical"],
        ],
    },
    "clinical_lab_environment": {
        "scene": "A clean clinical laboratory environment for a science or healthcare article, with no labels or text",
        "subjects": [
            ["a laboratory bench with unlabelled glassware", "laboratory bench with unlabelled glassware"],
            ["a minimalist clinical interior with steel surfaces", "minimalist clinical interior with steel surfaces"],
            ["a rack of plain sample tubes beside a microscope", "plain sample tubes beside a microscope"],
        ],
        "treatments": [
            ["In bright neutral light with a spotless finish", "in bright neutral light"],
            ["In cool white light with soft reflections", "in cool white light"],
            ["Framed closely with shallow depth of field", "framed closely with shallow focus"],
        ],
    },
    "nature_minimal_calm": {
        "scene": "A calm minimal landscape for a wellness or meditation background",
        "subjects": [
            ["layered hills fading into mist", "layered hills fading into mist"],
            ["a calm lake at dawn with a pastel horizon", "calm lake at dawn with a pastel horizon"],
            ["a single bare tree on a wide empty plain", "single bare tree on a wide empty plain"],
        ],
        "treatments": [
            ["In soft morning mist with muted tones", "in soft morning haze"],
            ["At first light with a pale gradient sky", "at first light"],
            ["With a near monochrome palette and minimal detail", "in a near monochrome palette"],
        ],
    },
    "surreal_concept": {
        "scene": "A surreal conceptual image with soft light and clean shapes, for creative or abstract articles",
        "subjects": [
            ["matte spheres floating among soft clouds", "matte spheres floating among soft clouds"],
            ["a small plain house floating above the clouds", "small plain house floating above clouds"],
            ["a straight staircase rising into open sky", "staircase rising into open sky"],
        ],
        "treatments": [
            ["In a pastel sky at sunset", "in a pastel sunset sky"],
            ["Under a calm gradient blue sky", "under a calm gradient sky"],
            ["With soft diffused light and gentle shadows", "in soft diffused light"],
        ],
    },
    "vertical_social_lifestyle": {
        "scene": "A bright lifestyle still life composed vertically for social media, with generous space above",
        "subjects": [
            ["a minimal cafe table by a window with a plain cup", "cafe table by a window with a cup"],
            ["a bright interior still life on a neutral surface", "bright interior still life on a neutral surface"],
            ["a plain tote bag and sunglasses on a light table", "plain tote bag and sunglasses on a light table"],
        ],
        "treatments": [
            ["Lit by soft window light from the left", "in soft window light from the left"],
            ["Kept minimal with warm neutral tones", "in warm neutral tones"],
            ["With clean shadows and a calm mood", "with clean shadows"],
        ],
    },
    "transport_infrastructure": {
        "scene": "A modern transport infrastructure scene for a city or logistics article",
        "subjects": [
            ["a modern multi level road junction with light trails", "multi level road junction with light trails"],
            ["a clean modern city bridge with symmetrical lines", "modern city bridge with symmetrical lines"],
            ["a quiet elevated railway line curving through a city", "elevated railway line curving through a city"],
        ],
        "treatments": [
            ["At dusk with cool blue tones", "at dusk in cool blue tones"],
            ["At blue hour with warm lamps coming on", "at blue hour with warm lamps"],
            ["In clean daylight with strong geometry", "in clean daylight with strong geometry"],
        ],
    },
    "education_workspace": {
        "scene": "A calm study or learning workspace photographed as an interior stock photo",
        "subjects": [
            ["a minimal study desk with an open notebook", "minimal study desk with an open notebook"],
            ["an overhead view of a clean desk with closed books", "overhead view of a desk with closed books"],
            ["a stack of plain books beside a simple desk lamp", "stack of plain books beside a desk lamp"],
        ],
        "treatments": [
            ["In warm window light from the side", "in warm window light"],
            ["In soft even daylight with clean shadows", "in soft even daylight"],
            ["Kept tidy and uncluttered in neutral tones", "tidy and uncluttered in neutral tones"],
        ],
    },
}


def variation_axes(concept_id: str) -> dict:
    """The scene/subject/treatment axes that make a concept's images unique."""
    return VARIATION_AXES.get(concept_id) or {}


def get_concept(concept_id: str) -> dict:
    for c in CONCEPTS:
        if c["id"] == concept_id:
            return c
    raise KeyError(f"Unknown concept id: {concept_id}")


def list_concept_ids() -> list[str]:
    return [c["id"] for c in CONCEPTS]
