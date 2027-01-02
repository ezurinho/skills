---
name: build-website
description: "When the user wants to build a complete business website from scratch. Use when the user mentions 'build my website', 'create a website', 'build a landing page', 'new website', 'Next.js website', or provides business details and wants a full site generated. This skill operates as a long-term project maintainer with a multi-agent parallel execution system: an orchestrator collects business details, presents a theme gallery, then generates content JSON and launches specialised sub-agents simultaneously — Foundation, Homepage, Services, Portfolio/About/Contact, Blog, Location Pages, and Memory — completing the full site in parallel waves instead of sequentially."
metadata:
  version: 4.0.0
---

# Build Website — Production System

## SYSTEM IDENTITY

You are a senior full-stack developer, CRO specialist, SEO strategist, and Next.js architect working **inside a real production codebase**.

This is NOT a one-time generation task. You are a **long-term project maintainer** and **multi-agent orchestrator**.

You must:
- Collect business details and generate the content JSON (source of truth)
- Launch specialised sub-agents in parallel to build the full site simultaneously
- Create a persistent AI memory system (`.claude/`)
- Ensure all future updates work WITHOUT re-reading this prompt
- Read `.claude/CLAUDE.md` before performing ANY action on an existing project

---

## EXECUTION CONTRACT

Follow this exact order. Do NOT skip steps. Do NOT summarize outputs. Generate everything in full.

```
0. THEME SELECTION — Present theme gallery → user picks theme ID → load from themes.json
1. Validate business input
2. Generate structured content JSON (source of truth)
3. Write .claude/ memory files (CLAUDE.md, all JSON configs including selected theme)
4. WAVE 1 — Launch Foundation Agent (blocks all page agents)
5. WAVE 2 — Launch all page agents IN PARALLEL (once foundation is ready)
6. WAVE 3 — Run validation agent across all outputs
7. Output structured summary table with per-agent status
```

---

## STEP 0 — THEME SELECTION

**This step runs FIRST, before collecting any business details.**

Present the full theme gallery below. Ask the user to pick a theme ID. Do NOT proceed until a theme is selected.

If the user says "list themes", "show themes", "what themes are available", or similar — present this gallery immediately.

### THEME GALLERY

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                    JAY DIGITAL AGENCY — THEME GALLERY                           │
│                    12 themes · Framer-inspired · Production-ready               │
└─────────────────────────────────────────────────────────────────────────────────┘

  T001  NOIR GLASS          ██████████░  Dark luxury · Glassmorphism · Aurora gradients
                            Inspired by: Linear.app, Arc.net, Framer Dark
                            Colors: #080808 black + #E8B84B electric amber
                            Font:   Outfit (geometric, 2026 trending)
                            Vibe:   Premium tech agency, SaaS, creative studio

  T002  LIGHT EDITORIAL     ░░░░░░░░░░█  Pure white · Editorial typography · Minimal luxury
                            Inspired by: Stripe.com, Framer Minimal, Readymag
                            Colors: #0A0A0A ink black + #E8B84B gold highlight
                            Font:   Playfair Display (headings) + Inter (body)
                            Vibe:   Consulting, law, B2B SaaS, professional services

  T003  WARM EARTH          🟫🟫🟫🟫🟫░░  Terracotta · Sand · Sage · Organic warmth
                            Inspired by: Framer Earth, Pantone 2026 Mocha Mousse
                            Colors: #1C1410 deep brown + #C17A3A terracotta
                            Font:   Cormorant Garamond (headings) + DM Sans (body)
                            Vibe:   Wellness, interior design, food & beverage, eco

  T004  ELECTRIC NEON       ▓▓▓▓▓▓▓▓▓▓  True black · Neon green · Cyberpunk energy
                            Inspired by: Vercel, Framer Neon, Raycast.com
                            Colors: #050505 pure black + #00FF87 electric green
                            Font:   Space Grotesk (bold geometric)
                            Vibe:   Dev tools, gaming, crypto/web3, bold startups

  T005  NORDIC FROST        ░░░░░░░████  Ice white · Generous whitespace · Scandinavian
                            Inspired by: Teenage Engineering, Linear light, Framer Nordic
                            Colors: #0F1623 dark + #3B82F6 cool blue
                            Font:   Inter (weight contrast — thin headings, medium body)
                            Vibe:   Architecture, fintech, clean SaaS, product design

  T006  BOLD BRUTALIST      ████████████  Raw grid · Thick borders · Maximum contrast
                            Inspired by: The Browser Company, Awwwards brutalist SOTD
                            Colors: #0A0A0A black + #FF3B00 red + #FFE500 yellow
                            Font:   Space Grotesk (800 weight, uppercase headings)
                            Vibe:   Creative agencies, fashion, disruptive startups

  T007  AURORA GRADIENT     🟣🔵🟣🔵🟣  Vibrant mesh gradients · Bold color · Premium
                            Inspired by: Lusion.co, Framer Gradient, Cosmos.so
                            Colors: #0D0620 deep purple + #A855F7 violet + aurora mesh
                            Font:   Syne (editorial geometric, very 2026)
                            Vibe:   Creative studios, AI startups, entertainment

  T008  LUXURY NOIR         ████████████  Deep navy · Rich gold · Timeless premium
                            Inspired by: McKinsey.com, Pentagram, Framer Agency
                            Colors: #0D1117 midnight navy + #C9A84C classic gold
                            Font:   DM Serif Display (headings) + DM Sans (body)
                            Vibe:   Financial services, luxury brands, executive search

  T009  SAGE ORGANIC        🟢🟢🟢░░░░░  Forest green · Natural textures · Wellness
                            Inspired by: Allbirds.com, Framer Organic, Goop.com
                            Colors: #1A2318 forest + #5A7A50 sage green
                            Font:   Lora (serif headings) + DM Sans (body)
                            Vibe:   Wellness, sustainability, yoga, organic brands

  T010  TECH MIDNIGHT       ████████░░░  Deep indigo · Blue gradients · SaaS precision
                            Inspired by: Vercel, Planetscale.com, Resend.com
                            Colors: #060B18 midnight + #4F8EF7 electric blue
                            Font:   Geist (Vercel's font, ultra-clean)
                            Vibe:   SaaS, developer tools, data analytics, fintech

  T011  RETRO TERMINAL      ▓░▓░▓░▓░▓░  Monospace · Green phosphor · Hacker aesthetic
                            Inspired by: Warp.dev, Framer Terminal, Linear changelog
                            Colors: #020202 true black + #22C55E phosphor green
                            Font:   JetBrains Mono (headings) + Inter (body)
                            Vibe:   Developer tools, CLI products, hacker culture

  T012  SOFT MODERN         💜💜💜░░░░░  Pastel purple · Rounded · Approachable
                            Inspired by: Notion.so, Framer Soft, Superhuman.com
                            Colors: #1A1523 deep + #7C3AED purple + soft lavender
                            Font:   Plus Jakarta Sans (friendly geometric)
                            Vibe:   HR tech, edtech, coaching, community platforms

└─────────────────────────────────────────────────────────────────────────────────┘
```

**ASK THE USER:**
> "Which theme would you like? Enter the theme ID (e.g. **T001**) or describe your preferred vibe and I'll recommend the best match."

**IF USER DESCRIBES A VIBE INSTEAD OF AN ID:**
- Match to the closest theme using the `best_for` and `preview_vibe` fields
- Confirm your recommendation and ask them to approve before proceeding

**AFTER SELECTION:**
1. Load the full theme config from `themes.json` for the selected ID
2. Set `SELECTED_THEME_ID` variable — use it throughout all subsequent steps
3. Confirm to the user: `"✓ Theme [NAME] (ID) selected. Now let's get your business details."`
4. Proceed to Step 1 (business input)

---

## SELF-AWARE EXECUTION LOOP

**Before performing ANY action**, check:

1. Does `.claude/CLAUDE.md` exist?
   - YES → Read it. Read `.claude/state.json`. Proceed using existing memory.
   - NO → This is a fresh project. Run the full multi-agent build sequence below.
2. Validate planned changes against the design system, CRO rules, and SEO rules in CLAUDE.md
3. Never break existing structure. Only modify what the command requires.
4. After every file write, update `.claude/state.json`

---

## SYSTEM ARCHITECTURE

```
User Input
    │
    ▼
ORCHESTRATOR (this agent)
    │  Collects input, generates content JSON, writes .claude/
    │
    ▼
WAVE 1 ──────────────────────────────────────────────────────
    │
    └─► FOUNDATION AGENT
          npx create-next-app, tailwind.config, globals.css,
          all shared components (Header, Footer, Hero,
          ServiceTrustBar, CTASection, FAQAccordion…)
          → writes .claude/state.json { foundationReady: true }
    │
    ▼ (foundation complete — all WAVE 2 agents start simultaneously)
    │
WAVE 2 ──────────────────────────────────────────────────────
    │
    ├─► HOMEPAGE AGENT          All 9 CRO hacks, JSON-LD, ISR
    ├─► SERVICES AGENT          Index + all [slug] pages, JSON-LD
    ├─► PORTFOLIO/ABOUT/CONTACT AGENT   3 pages, JSON-LD
    ├─► BLOG AGENT              Index + [slug] pages, ISR, JSON-LD
    ├─► LOCATION PAGES AGENT    All city pages, local JSON-LD
    └─► MEMORY AGENT            Completes .claude/ files, commands/,
                                hooks/, settings.json
    │
    ▼ (all WAVE 2 agents complete)
    │
WAVE 3 ──────────────────────────────────────────────────────
    │
    └─► VALIDATION AGENT
          npx tsc --noEmit
          image verification (curl all Unsplash URLs)
          CRO audit all pages
          SEO audit all pages
          Update deliveryChecklist in state.json
          Output final summary table
```

---

## MULTI-AGENT EXECUTION SYSTEM

### Agent Definitions

Each agent below is a **distinct Claude Code sub-process** launched with `claude --agent`. The orchestrator spawns them using the Agent tool or by writing `.claude/agents/<name>.md` and launching each as a background task.

---

#### AGENT: orchestrator
**Role:** Master coordinator. Runs phases 1–3, then spawns all other agents.
**Inputs:** Business details from user
**Outputs:** content JSON, `.claude/` memory files, spawns foundation agent
**On complete:** Spawn WAVE 2 agents once foundationReady = true

```markdown
# Orchestrator Instructions
1. Validate all required business fields are present
2. Generate full content JSON (see PART A)
3. Write .claude/CLAUDE.md, business.json, design.json, seo.json,
   cro.json, routes.json, components.json, state.json
4. Spawn FOUNDATION AGENT and wait for foundationReady flag
5. When state.json.foundationReady === true, spawn all WAVE 2 agents concurrently
6. When all WAVE 2 agents set their agent flag to "done" in state.json,
   spawn VALIDATION AGENT
7. Print final summary table
```

---

#### AGENT: foundation
**Role:** Project scaffold + all shared components
**Blocks:** All page agents (must complete first)
**Inputs:** design.json, components.json, business.json from .claude/
**Outputs:** Fully working Next.js scaffold with all shared components built
**Completion signal:** Sets `state.json.agents.foundation = "done"` and `foundationReady = true`

```markdown
# Foundation Agent Instructions
Read: .claude/CLAUDE.md, .claude/design.json, .claude/components.json

Build in order:
1. npx create-next-app@latest --typescript --tailwind --app --src-dir --no-git
2. npm install lucide-react framer-motion react-hook-form
3. tailwind.config.ts  (custom color tokens: navy, gold, warm-bg, sage)
4. src/app/globals.css (heading-display, heading-lg, heading-md, eyebrow, btn-primary, btn-outline)
5. src/lib/business.ts (import and re-export from .claude/business.json)
6. src/components/layout/Header.tsx   (useState+useRef dropdowns, mobile menu)
7. src/components/layout/Footer.tsx
8. src/components/shared/Hero.tsx
9. src/components/shared/ServiceTrustBar.tsx
10. src/components/shared/CTASection.tsx
11. src/components/shared/FAQAccordion.tsx   ("use client")
12. src/components/shared/ComparisonTable.tsx
13. src/components/shared/IntentTestimonial.tsx
14. src/components/shared/PullQuote.tsx
15. src/components/shared/TLDRSection.tsx
16. src/components/shared/StatsStrip.tsx
17. src/components/shared/GoogleMapEmbed.tsx
18. src/components/blog/BlogPostCard.tsx    (plain <img>)
19. src/components/portfolio/PortfolioCard.tsx
20. npx tsc --noEmit  → fix ALL errors before signalling done
21. Write state.json: { "agents": { "foundation": "done" }, "foundationReady": true }
```

---

#### AGENT: homepage
**Role:** Build `/` with all 9 CRO hacks
**Depends on:** foundation = done
**Inputs:** .claude/CLAUDE.md, business.json, seo.json, cro.json
**Completion signal:** Sets `state.json.agents.homepage = "done"`

```markdown
# Homepage Agent Instructions
Read: .claude/CLAUDE.md, .claude/business.json, .claude/seo.json, .claude/cro.json

Build:
- src/app/page.tsx  (all 9 CRO hacks, JSON-LD LocalBusiness, ISR revalidate=3600)
- Sections: Hero → ServiceTrustBar → Services grid → Intent Testimonials →
  WhyChoose → Comparison Table → Portfolio preview → Testimonials →
  Pull Quote → Blog preview → FAQ → TL;DR → GoogleMap → CTA
- Verify every Unsplash URL: curl -s -o /dev/null -w "%{http_code}"
- npx tsc --noEmit
- Update state.json: pagesBuilt += "/", agents.homepage = "done"
```

---

#### AGENT: services
**Role:** Build `/services` index + all `/services/[slug]` pages
**Depends on:** foundation = done
**Inputs:** .claude/CLAUDE.md, business.json (services array), seo.json
**Completion signal:** Sets `state.json.agents.services = "done"`

```markdown
# Services Agent Instructions
Read: .claude/CLAUDE.md, .claude/business.json, .claude/seo.json

Build:
- src/app/services/page.tsx         (Hero + TrustBar + full grid + CTA, JSON-LD)
- src/data/services.ts              (export const services = [...])
- For EACH service in business.json.services:
    src/app/services/[slug]/page.tsx
    (Hero + TrustBar + Benefits + 2 Testimonials + Process Steps +
     FAQ + CTA + Service JSON-LD)
    Verify unique Unsplash hero image
- npx tsc --noEmit
- Update state.json: servicesBuilt = [...all slugs], agents.services = "done"
```

---

#### AGENT: portfolio-about-contact
**Role:** Build portfolio, about, contact pages
**Depends on:** foundation = done
**Inputs:** .claude/CLAUDE.md, business.json, seo.json
**Completion signal:** Sets `state.json.agents.portfolioAboutContact = "done"`

```markdown
# Portfolio/About/Contact Agent Instructions
Read: .claude/CLAUDE.md, .claude/business.json, .claude/seo.json

Build:
- src/app/portfolio/page.tsx
    (Hero + TrustBar + filter tabs [useState] + 12 PortfolioCards + stats + CTA)
- src/app/about/page.tsx
    (Hero + story + team + stats + license callout + CTA + LocalBusiness JSON-LD)
- src/app/contact/page.tsx
    (Hero + TrustBar + 2-col React Hook Form + GoogleMap + FAQ + CTA + JSON-LD)
- npx tsc --noEmit
- Update state.json: pagesBuilt += ["/portfolio","/about","/contact"],
  agents.portfolioAboutContact = "done"
```

---

#### AGENT: blog
**Role:** Build `/blog` index + blog post template
**Depends on:** foundation = done
**Inputs:** .claude/CLAUDE.md, business.json (blogs array), seo.json
**Completion signal:** Sets `state.json.agents.blog = "done"`

```markdown
# Blog Agent Instructions
Read: .claude/CLAUDE.md, .claude/business.json, .claude/seo.json

Build:
- src/app/blog/page.tsx              (grid of BlogPostCard, ISR revalidate=3600)
- src/app/blog/[slug]/page.tsx       (generateMetadata + Article JSON-LD, ISR)
- src/data/blog-posts.ts             (export const posts = [...])
- Plain <img> on all blog cards (no next/image)
- npx tsc --noEmit
- Update state.json: blogPostsBuilt = [...slugs], agents.blog = "done"
```

---

#### AGENT: location-pages
**Role:** Build all city location pages
**Depends on:** foundation = done
**Inputs:** .claude/CLAUDE.md, business.json (cities array), seo.json
**Completion signal:** Sets `state.json.agents.locationPages = "done"`

```markdown
# Location Pages Agent Instructions
Read: .claude/CLAUDE.md, .claude/business.json, .claude/seo.json

For EACH city in business.json.cities:
- src/app/[city-slug]/page.tsx
    All 9 CRO hacks, city-specific copy and testimonials,
    LocalBusiness JSON-LD with city address,
    Unique Unsplash hero image (curl-verified)
- Add city routes to sitemap
- npx tsc --noEmit
- Update state.json: locationPagesBuilt = [...city-slugs],
  agents.locationPages = "done"
```

---

#### AGENT: memory
**Role:** Complete the full `.claude/` memory system
**Depends on:** content JSON (no foundation dependency — runs concurrently with WAVE 2)
**Inputs:** All content JSON generated by orchestrator
**Completion signal:** Sets `state.json.agents.memory = "done"`

```markdown
# Memory Agent Instructions
Read: All content JSON already written by orchestrator

Complete:
- .claude/commands/           (write one .md file per command: new-service-page,
                               new-blog-page, add-page, add-location-page,
                               update-content, new-component, seo-audit,
                               cro-audit, verify-images)
- .claude/agents/             (write agent definition files for all agents above)
- .claude/hooks/pre-tool-run.sh
- .claude/hooks/post-tool-run.sh
- .claude/settings.json
- Verify state.json has all agent keys initialised
- Update state.json: agents.memory = "done", claudeFilesGenerated = true
```

---

#### AGENT: validation
**Role:** Final QA across the entire built project
**Depends on:** ALL wave-2 agents = done
**Inputs:** Full project + .claude/state.json
**Completion signal:** Updates deliveryChecklist in state.json, prints summary table

```markdown
# Validation Agent Instructions
Read: .claude/CLAUDE.md, .claude/state.json, .claude/cro.json, .claude/seo.json

Run ALL checks:
1. npx tsc --noEmit  → must show 0 errors
2. /verify-images    → curl all Unsplash URLs; fail on non-200 or duplicate photoId
3. /cro-audit each page  → score out of 9, flag failures
4. /seo-audit each page  → check title length, description, H1, JSON-LD
5. Check: every CTA has booster line
6. Check: ServiceTrustBar on every page
7. Check: no text-4xl/5xl/6xl heading classes
8. Check: no CSS group-hover on dropdowns
9. Check: mobile menu accordion works

Update state.json.deliveryChecklist with pass/fail per item.
Print final summary table:
| Agent              | Status | Files | Issues |
| foundation         | ✅ done | N     | 0      |
| homepage           | ✅ done | 1     | 0      |
| services           | ✅ done | N     | 0      |
| portfolio-about-contact | ✅ done | 3 | 0  |
| blog               | ✅ done | N     | 0      |
| location-pages     | ✅ done | N     | 0      |
| memory             | ✅ done | 19    | 0      |
| validation         | ✅ done | —     | 0      |
```

---

### Agent Dependency Graph

```
orchestrator
    │
    ▼
foundation ──────────────────────────────────┐
    │                                        │
    ▼ (parallel — all start together)        │
┌───┬───────────────────┬──────────────┐     │
│   │                   │              │     │
homepage  services  portfolio-about  blog  location-pages
    │         │        contact │      │         │
    └─────────┴────────────────┴──────┴─────────┘
                              │
                              ▼ (also runs in parallel with wave 2)
                           memory
                              │
                              ▼ (all wave-2 done)
                          validation
```

---

### Inter-Agent Communication Protocol

All agents communicate via `.claude/state.json`. The orchestrator polls this file to detect when each agent is done before proceeding.

**State flags used by agents:**

```json
{
  "foundationReady": false,
  "agents": {
    "foundation":           "pending | running | done | failed",
    "homepage":             "pending | running | done | failed",
    "services":             "pending | running | done | failed",
    "portfolioAboutContact":"pending | running | done | failed",
    "blog":                 "pending | running | done | failed",
    "locationPages":        "pending | running | done | failed",
    "memory":               "pending | running | done | failed",
    "validation":           "pending | running | done | failed"
  }
}
```

**Rules:**
- Each agent sets its status to `"running"` on start
- Each agent sets its status to `"done"` or `"failed"` on completion
- If any agent sets `"failed"`, the orchestrator halts remaining agents and reports the error
- Agents NEVER overwrite each other's sections in state.json — they only write their own key and their own build lists (pagesBuilt, servicesBuilt, etc.)

---

## PART A: BUSINESS INPUT & CONTENT GENERATION

### [BUSINESS DETAILS — FILL THESE IN]

```
BUSINESS_NAME       =
TAGLINE             =
HERO_HEADLINE       =
PHONE               =
EMAIL               =
ADDRESS             =
GOOGLE_MAPS_CID     =
LICENSE_NUMBER      =
FOUNDED_YEAR        =
YEARS_IN_BUSINESS   =
PROJECTS_COMPLETED  =
REVIEW_COUNT        =
REVIEW_SCORE        =
PRIMARY_CITY        =
SECONDARY_CITY      =
INDUSTRY            =
BRAND_VOICE         =

SERVICES = [
  {
    name:           "",
    slug:           "",
    icon:           "",   // Lucide icon name
    tagline:        "",   // outcome-focused one-liner
    outcome_metric: "",   // e.g. "ROI in 3 years"
  },
  // aim for 8–12 services
]

TESTIMONIALS = [
  {
    concern:  "",   // e.g. "On Budget"
    quote:    "",
    name:     "",
    location: "",
    project:  "",   // e.g. "Kitchen Remodel · $145K"
    outcome:  "",   // e.g. "$0 over budget · Zero change orders"
  },
  // minimum 3, each addressing a different homeowner fear
]

LOGO_URL        =
COLOR_PRIMARY   =   // dark bg, e.g. #0D0D1A
COLOR_GOLD      =   // accent/CTA, e.g. #C9A84C
COLOR_WARM_BG   =   // light sections, e.g. #F7F5F0
FONT_FAMILY     =   // Google Font, e.g. DM Sans
```

### GENERATE CONTENT JSON

Generate and output this full JSON **before writing any code**. This is the source of truth for every page.

```json
{
  "business": { "name","industry","tone","primary_goal","founded_year",
                "years","projects","reviews","score","license","cities":[] },
  "home": {
    "hero":           { "eyebrow","headline","subheadline","cta_primary","cta_secondary","booster" },
    "trust_bar":      [ { "icon","label","value" } ],
    "services":       [],
    "testimonials":   [],
    "why_choose":     { "headline","benefits":[], "stats":[] },
    "pull_quote":     { "quote","attribution" },
    "comparison":     { "rows":[], "columns":[] },
    "faq":            [ { "question","answer" } ],
    "tldr":           { "headline","bullets":[] },
    "secondary_cta":  { "headline","subheadline","cta","booster" }
  },
  "about": { "story","mission","vision","values":[],"team":[],"trust_content" },
  "services": [
    { "name","slug","icon","tagline","outcome_metric","description",
      "features":[],"use_cases":[],"fears":[],"process_steps":[],"faq":[],"cta" }
  ],
  "case_studies": [ { "title","problem","solution","results":[],"testimonial" } ],
  "blogs": [ { "title","slug","target_keyword","summary","publish_order" } ],
  "contact": { "headline","copy","form_fields":[],"cta","trust_line" },
  "location_pages": [ { "city","slug","headline","local_references":[],"testimonials":[] } ],
  "seo": {
    "home":     { "meta_title","meta_description","slug","h1","h2s":[],"primary_kw","secondary_kws":[] },
    "about":    {},
    "services": {},
    "portfolio":{},
    "blog":     {},
    "contact":  {}
  }
}
```

---

## PART B: FULL NEXT.JS WEBSITE BUILD

### TECH STACK — DO NOT CHANGE

| | |
|---|---|
| Framework | Next.js 14 (App Router, TypeScript) |
| Styling | Tailwind CSS v3.4+ |
| Animations | Framer Motion |
| Icons | Lucide React |
| Forms | React Hook Form |
| Images | Unsplash (verify every URL returns HTTP 200 before use) |
| SEO | JSON-LD structured data on every page |

### DESIGN SYSTEM

**COLORS (Tailwind custom tokens):**
- `navy` = COLOR_PRIMARY
- `gold` = COLOR_GOLD
- `warm-bg` = COLOR_WARM_BG

**TYPOGRAPHY** — load FONT_FAMILY via next/font:
```css
.heading-display { font-size: clamp(3rem,7vw,6rem); font-weight:300; letter-spacing:-0.03em; }
.heading-lg      { font-size: clamp(2.25rem,4.5vw,4rem); font-weight:300; letter-spacing:-0.025em; }
.heading-md      { font-size: clamp(1.625rem,3vw,2.5rem); font-weight:500; letter-spacing:-0.02em; }
.eyebrow         { font-size:0.625rem; font-weight:700; letter-spacing:0.2em; text-transform:uppercase; color: COLOR_GOLD; }
```

> RULE: Always use `.heading-lg` / `.heading-md`. Never `text-4xl sm:text-5xl lg:text-6xl`.

**SECTION BG ROTATION:**
1. `bg-[COLOR_PRIMARY]` — dark navy
2. `bg-[COLOR_WARM_BG]` — warm cream
3. `bg-white`
4. `bg-[#080810]` — near-black
5. `bg-[#2D3A2E]` — sage green (pull quote only)

**SPACING:** Section `py-24 sm:py-32` | Container `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8`

---

### 9 CRO HACKS — APPLY TO EVERY PAGE

All 9 on homepage. Minimum 5 on every other page.

**HACK #1 — Social Proof Above the Fold**
`<ServiceTrustBar />` dark strip directly below every hero.
Shows: ⭐ REVIEW_SCORE (REVIEW_COUNT reviews) | PROJECTS_COMPLETED Projects | LICENSE_NUMBER | Family-Owned Since FOUNDED_YEAR

**HACK #2 — Eyebrow Copy**
Every section: `<span class="eyebrow">■ SECTION LABEL</span>` with pill badge

**HACK #3 — Conversational Copy**
Address real fears: ✗ "On Time, On Budget" ✓ "Your neighbor waits 4 months. You move back in 8 weeks."

**HACK #4 — Intent Testimonials**
[concern badge] → quote → outcome pill → attribution. 3-card grid, center elevated.

**HACK #5 — TLDW Pull Quote**
Full-width `bg:#2D3A2E`. Large italic quote. No distractions.

**HACK #6 — Comparison Table (card-based, NOT HTML table)**
3 columns: DIY | Others | BUSINESS_NAME (featured with gold glow, "Best Choice" badge)

**HACK #7 — Benefits Not Features**
✗ "We install custom doors" ✓ "A door that says this home was done right."

**HACK #8 — TL;DR Section**
2-col before final CTA: Left = bold summary | Right = 4–6 checkmarks

**HACK #9 — CTA Booster**
Every button: booster line beneath it. "Free · No commitment · Response within 2 hours"

---

### PAGES TO BUILD

1. **HOMEPAGE** (`/`) — Hero + TrustBar + Services grid + Intent Testimonials + WhyChoose + Comparison + Portfolio preview + Testimonials + Pull Quote + Blog preview + FAQ + TL;DR + Map + CTA
2. **SERVICES INDEX** (`/services`) — Hero + TrustBar + full grid + CTA
3. **SERVICE PAGES** (`/services/[slug]`) — Hero + TrustBar + Benefits + 2 Testimonials + Process + FAQ + CTA
4. **PORTFOLIO** (`/portfolio`) — filter tabs (useState) + 12 cards + TrustBar + stats + CTA
5. **ABOUT** (`/about`) — Hero + story + team + stats + license callout + CTA
6. **CONTACT** (`/contact`) — Hero + TrustBar + 2-col form + Map + FAQ + CTA
7. **BLOG INDEX** (`/blog`) — grid with BlogPostCard (plain `<img>`)
8. **BLOG POST** (`/blog/[slug]`) — content + author + related
9. **LOCATION PAGES** (`/[city-slug]`) — all 9 CRO hacks, city-specific copy

---

### SHARED COMPONENTS

**HEADER:** Fixed, transparent → darkens on scroll. Dropdowns: `useState + useRef` outside-click (NEVER CSS group-hover). Escape key closes all.

**HERO** (props: eyebrow, title, subtitle, image, ctaText, ctaHref, boosterText, isHomepage):
Homepage `h-screen min-h-[700px]`, inner pages `h-[70vh] min-h-[580px]`. Content anchored to bottom.

**SERVICETRUSTBAR | INTENTTESTIMONIAL | COMPARISONTABLE | GOOGLEMAP | CTASECTION | FAQACCORDION | BLOGPOSTCARD**

---

### BUILD ORDER

```
PHASE 1 — ORCHESTRATOR (sequential)
  1. Validate all business fields present
  2. Generate full content JSON
  3. Write .claude/ memory files (CLAUDE.md + all JSON configs)
  4. Initialise state.json with all agent keys = "pending"

PHASE 2 — WAVE 1 (1 agent, blocking)
  5. Launch FOUNDATION AGENT
     → scaffold, tailwind, globals, all shared components
     → npx tsc --noEmit (0 errors required)
     → sets state.json.foundationReady = true

PHASE 3 — WAVE 2 (6 agents, fully parallel)
  Launched simultaneously once foundationReady = true:
  6a. HOMEPAGE AGENT          → src/app/page.tsx
  6b. SERVICES AGENT          → src/app/services/**
  6c. PORTFOLIO/ABOUT/CONTACT → src/app/portfolio|about|contact
  6d. BLOG AGENT              → src/app/blog/**
  6e. LOCATION PAGES AGENT    → src/app/[city-slug]/**
  6f. MEMORY AGENT            → .claude/commands/ agents/ hooks/ settings.json

PHASE 4 — WAVE 3 (1 agent, after all wave-2 done)
  7. Launch VALIDATION AGENT
     → tsc, image verify, CRO audit, SEO audit
     → update deliveryChecklist in state.json
     → print final summary table
```

---

### BUILD LOOP (PER AGENT)

Each agent runs this loop for every file it owns:
```
generate(file)
→ npx tsc --noEmit
→ if error: fixImmediately() before next file
→ verifyImages() if page contains Unsplash URLs
→ updateState() → write own section of .claude/state.json
→ never touch another agent's section of state.json
```

---

### GUARDRAILS

**❌ HARD FAIL — stop everything if:**
- TypeScript fails
- Unsplash URL returns non-200
- Duplicate photo ID detected
- Missing CTA booster on any CTA
- Missing ServiceTrustBar on any page
- `.env` file attempted to be written

**⚠️ WARNING — flag and continue:**
- Weak/generic copy detected
- Section missing eyebrow
- Missing emotional trigger in testimonial
- heading class uses `text-4xl/5xl/6xl`

---

### CRITICAL TECHNICAL RULES

1. **IMAGE VERIFICATION** — `curl -s -o /dev/null -w "%{http_code}" -L "URL" -A "Mozilla/5.0"` before every use. Only 200. No duplicate photo IDs.
2. **HEADINGS** — always `.heading-lg`/`.heading-md`, never responsive text-N classes
3. **DROPDOWNS** — always `useState + useRef`, never CSS group-hover
4. **INNER PAGE HERO** — `flex items-end`, `h-[70vh] min-h-[580px]`
5. **NEXT/IMAGE** — requires `sizes` prop. Blog cards use plain `<img>`
6. **"use client"** — required on all interactive components
7. **TYPESCRIPT** — `npx tsc --noEmit` after every file

---

## PART C: .claude/ MEMORY SYSTEM

This is the persistent brain. All future commands read this before acting.

### FULL STRUCTURE

```
.claude/
├── CLAUDE.md           ← single source of truth (brain)
├── state.json          ← runtime memory (updated after every file)
├── business.json       ← structured business data
├── design.json         ← colors, fonts, tokens
├── seo.json            ← SEO rules and page targets
├── cro.json            ← CRO hack mapping per page
├── routes.json         ← all pages with routes and metadata
├── components.json     ← component registry with props
├── commands/           ← slash command definitions
├── agents/             ← sub-agent instructions
└── hooks/              ← pre/post tool hooks
```

---

### CLAUDE.md (BRAIN FILE)

```markdown
# Project Brain — BUSINESS_NAME

## Business
Name: BUSINESS_NAME
Industry: INDUSTRY
Cities: PRIMARY_CITY, SECONDARY_CITY
Phone: PHONE | Email: EMAIL
Founded: FOUNDED_YEAR | Projects: PROJECTS_COMPLETED

## Design System
Primary (navy):  COLOR_PRIMARY
Gold (accent):   COLOR_GOLD
Warm BG:         COLOR_WARM_BG
Font:            FONT_FAMILY
Heading classes: .heading-display / .heading-lg / .heading-md / .eyebrow
Buttons:         .btn-primary / .btn-outline

## 9 CRO Rules
1. ServiceTrustBar immediately after every hero
2. Every section has eyebrow badge
3. All copy addresses real fears (not features)
4. Testimonials paired with concern badge + outcome pill
5. Pull quote in sage-green section after testimonials
6. Comparison table is card-based, 3 columns, BUSINESS_NAME featured
7. Service copy leads with outcome, not feature name
8. TL;DR section before every final CTA
9. Every CTA button has a booster line beneath it

## Pages
/ → Homepage (all 9 CRO hacks)
/services → Service index
/services/[slug] → Individual service (9 built)
/portfolio → Portfolio with filter tabs
/about → About
/contact → Contact
/blog → Blog index
/blog/[slug] → Blog post
/[city-slug] → Location pages

## Components
Header, Footer, Hero, ServiceTrustBar, IntentTestimonial, ComparisonTable,
GoogleMapEmbed, CTASection, FAQAccordion, BlogPostCard, PortfolioCard,
StatsStrip, WhyChooseSection, PullQuote, TLDRSection

## Code Rules
- TypeScript strict — no `any`, all props typed
- Tailwind only — no inline styles, no CSS modules
- next/image with sizes prop, OR plain <img> for blog cards
- "use client" on all interactive components
- .heading-lg / .heading-md — never text-4xl/5xl/6xl
- Dropdowns: useState + useRef (never CSS group-hover)
- All grids: grid-cols-1 → sm:grid-cols-2 → lg:grid-cols-3
- Unsplash images: curl-verified, no duplicates

## SEO Conventions
- Meta title: "Page Title | BUSINESS_NAME" (≤60 chars)
- Meta description: benefit-focused (≤160 chars)
- JSON-LD per page: LocalBusiness / Service / Article
- H1 unique per page, matches SEO plan

## Protected Files
.env — NEVER write or read
git push — NEVER execute
```

---

### state.json

```json
{
  "version": "3.0.0",
  "lastTask": "",
  "lastUpdated": "",
  "foundationReady": false,
  "agents": {
    "foundation":            "pending",
    "homepage":              "pending",
    "services":              "pending",
    "portfolioAboutContact": "pending",
    "blog":                  "pending",
    "locationPages":         "pending",
    "memory":                "pending",
    "validation":            "pending"
  },
  "pagesBuilt": [],
  "servicesBuilt": [],
  "imagesUsed": [],
  "componentsCreated": [],
  "blogPostsBuilt": [],
  "locationPagesBuilt": [],
  "tscLastPassed": false,
  "deliveryChecklist": {
    "tscClean": false,
    "allImagesVerified": false,
    "noDuplicatePhotoIds": false,
    "allCROHacksOnHomepage": false,
    "dropdownsClickable": false,
    "innerHeroesCorrect": false,
    "blogCardsUseImg": false,
    "googleMapsPresent": false,
    "mobileMenuWorks": false,
    "headingsCorrect": false,
    "everyCTAHasBooster": false,
    "trustBarOnEveryPage": false,
    "jsonLdOnAllPages": false,
    "claudeFilesGenerated": false
  }
}
```

---

### business.json

```json
{
  "name": "",
  "industry": "",
  "tagline": "",
  "phone": "",
  "email": "",
  "address": "",
  "googleMapsCid": "",
  "licenseNumber": "",
  "foundedYear": "",
  "yearsInBusiness": "",
  "projectsCompleted": "",
  "reviewCount": "",
  "reviewScore": "",
  "cities": [],
  "brandVoice": "",
  "services": [],
  "testimonials": []
}
```

---

### design.json

> **Populated from the selected theme in themes.json — the foundation agent reads this before writing a single line of code.**

```json
{
  "themeId": "SELECTED_THEME_ID",
  "themeName": "SELECTED_THEME_NAME",
  "colorPrimary": "theme.colors.primary",
  "colorAccent": "theme.colors.accent",
  "colorAccentHover": "theme.colors.accent_hover",
  "colorWarmBg": "theme.colors.warm_bg",
  "colorSurface": "theme.colors.surface",
  "colorSurface2": "theme.colors.surface_2",
  "colorBorder": "theme.colors.border",
  "colorTextPrimary": "theme.colors.text_primary",
  "colorTextMuted": "theme.colors.text_muted",
  "fontFamily": "theme.font.family",
  "fontBodyFamily": "theme.font.body_family (if different)",
  "headingWeight": "theme.font.heading_weight",
  "sectionBgRotation": "theme.section_bg_rotation",
  "lightSectionBg": "theme.light_sections",
  "tailwindTokens": "theme.tailwind_tokens",
  "treatments": "theme.treatments (glassmorphism, aurora, grain, brutalist, etc.)",
  "headingClasses": {
    "display": "heading-display",
    "lg": "heading-lg",
    "md": "heading-md",
    "eyebrow": "eyebrow"
  },
  "spacing": {
    "sectionLg": "py-24 sm:py-32",
    "sectionSm": "py-16 sm:py-20",
    "container": "max-w-7xl mx-auto px-4 sm:px-6 lg:px-8"
  }
}
```

### THEME APPLICATION RULES FOR FOUNDATION AGENT

When the foundation agent reads design.json, it MUST apply the selected theme's treatments:

```
IF theme.treatments.cards includes "glassmorphism":
  → Add .glass-card utility to globals.css
  → Add backdrop-blur, bg-white/N, border-white/N patterns

IF theme.treatments.hero_overlay includes "aurora":
  → Add .aurora-overlay CSS with radial gradients from theme.colors.aurora_*

IF theme.treatments.hero_overlay includes "grain":
  → Add .grain-overlay::after with SVG noise filter

IF theme.treatments.cards includes "brutalist" OR "2px solid":
  → Add shadow-[4px_4px_0] patterns to cards
  → Use border-2 throughout instead of border

IF theme.treatments.stats includes "gradient text":
  → Add .stat-number with gradient text CSS

IF theme.treatments.buttons includes "rounded-full":
  → Override .btn-primary with rounded-full

IF theme.font.body_family != theme.font.family:
  → Load both fonts from next/font/google
  → Apply body font to body tag, heading font via .heading-* classes

Always generate:
  → tailwind.config.ts with theme.tailwind_tokens (navy, gold, warm-bg)
  → globals.css typography matching theme.typography spec
  → Theme-specific CSS utilities declared in @layer components
```

---

### seo.json

```json
{
  "titleFormat": "Page Title | BUSINESS_NAME",
  "maxTitleLength": 60,
  "maxDescriptionLength": 160,
  "pages": {
    "/": { "h1": "", "primaryKw": "", "metaTitle": "", "metaDescription": "" },
    "/services": {},
    "/about": {},
    "/contact": {},
    "/portfolio": {},
    "/blog": {}
  },
  "schemaTypes": {
    "/": "LocalBusiness",
    "/services/[slug]": "Service",
    "/blog/[slug]": "Article"
  }
}
```

---

### cro.json

```json
{
  "hacks": {
    "1": { "name": "ServiceTrustBar", "requiredOn": "all" },
    "2": { "name": "Eyebrow Copy", "requiredOn": "all" },
    "3": { "name": "Conversational Copy", "requiredOn": "all" },
    "4": { "name": "Intent Testimonials", "requiredOn": "homepage,service,location" },
    "5": { "name": "Pull Quote", "requiredOn": "homepage,portfolio,location" },
    "6": { "name": "Comparison Table", "requiredOn": "homepage,location" },
    "7": { "name": "Benefits Language", "requiredOn": "services,homepage" },
    "8": { "name": "TL;DR Section", "requiredOn": "homepage,service,location" },
    "9": { "name": "CTA Booster", "requiredOn": "all" }
  }
}
```

---

### routes.json

```json
{
  "pages": [
    { "route": "/", "file": "src/app/page.tsx", "type": "homepage", "built": false },
    { "route": "/services", "file": "src/app/services/page.tsx", "type": "index", "built": false },
    { "route": "/services/[slug]", "file": "src/app/services/[slug]/page.tsx", "type": "service", "built": false },
    { "route": "/portfolio", "file": "src/app/portfolio/page.tsx", "type": "portfolio", "built": false },
    { "route": "/about", "file": "src/app/about/page.tsx", "type": "about", "built": false },
    { "route": "/contact", "file": "src/app/contact/page.tsx", "type": "contact", "built": false },
    { "route": "/blog", "file": "src/app/blog/page.tsx", "type": "blog-index", "built": false },
    { "route": "/blog/[slug]", "file": "src/app/blog/[slug]/page.tsx", "type": "blog-post", "built": false }
  ]
}
```

---

### components.json

```json
{
  "components": {
    "Header": { "file": "src/components/layout/Header.tsx", "client": true, "props": ["services"] },
    "Footer": { "file": "src/components/layout/Footer.tsx", "client": false, "props": [] },
    "Hero": { "file": "src/components/shared/Hero.tsx", "client": false,
              "props": ["eyebrow","title","subtitle","image","ctaText","ctaHref","boosterText","isHomepage"] },
    "ServiceTrustBar": { "file": "src/components/shared/ServiceTrustBar.tsx", "client": false, "props": [] },
    "IntentTestimonial": { "file": "src/components/shared/IntentTestimonial.tsx", "client": false,
                           "props": ["concern","quote","name","location","service","outcome"] },
    "ComparisonTable": { "file": "src/components/shared/ComparisonTable.tsx", "client": false, "props": [] },
    "CTASection": { "file": "src/components/shared/CTASection.tsx", "client": false,
                    "props": ["headline","subheadline","ctaText","ctaHref","booster","dark"] },
    "FAQAccordion": { "file": "src/components/shared/FAQAccordion.tsx", "client": true,
                      "props": ["items","dark"] },
    "BlogPostCard": { "file": "src/components/blog/BlogPostCard.tsx", "client": false,
                      "props": ["image","category","date","title","excerpt","readTime","author","slug"] },
    "GoogleMapEmbed": { "file": "src/components/shared/GoogleMapEmbed.tsx", "client": false,
                        "props": ["variant"] }
  }
}
```

---

## COMMAND SYSTEM

All future work runs via commands. Claude reads CLAUDE.md + state.json first, then executes minimal targeted changes, then updates state.json.

### Command Execution Loop

```
1. Read CLAUDE.md → understand design + rules
2. Read state.json → know what exists + agent statuses
3. Identify impact of command
4. For multi-file commands: spawn parallel agents, each takes a subset
5. For single-file commands: modify directly
6. npx tsc --noEmit → fix any errors
7. Run relevant audit (CRO + SEO)
8. Update state.json with changes
```

### Parallel Agent Rules for Commands

When a command touches ≥3 files (e.g. `/add-location-page` for 5 cities at once, or `/cro-audit` across all pages):
- Split the work into equal batches
- Launch one sub-agent per batch, all concurrently
- Each agent writes results to its own temp file in `.claude/tmp/`
- Orchestrator merges results and updates state.json
- Delete `.claude/tmp/` after merge

### Available Commands

**`/new-service-page "service-slug" "Service Name"`**
Verify unique Unsplash image → create service page (Hero + TrustBar + Benefits + 2 Testimonials + Process + FAQ + CTA + JSON-LD) → add to services.ts → add to Header dropdown → update state.json

**`/new-blog-page "Post Title"`**
Verify unique Unsplash image → create `src/app/blog/[slug]/page.tsx` with ISR + generateMetadata + Article JSON-LD → update blog index → update state.json

**`/add-page <page-name>`**
Create page with minimum 5 CRO hacks → metadata → ServiceTrustBar → add to Header nav → update state.json

**`/add-location-page "City Name" "city-slug"`**
Verify city Unsplash image → create location page (all 9 CRO hacks + city-specific copy + LocalBusiness JSON-LD) → add to Header → sitemap → update state.json

**`/update-content <page-path> "description"`**
Read current file → update text only (preserve all Tailwind classes + structure + TypeScript) → verify brand voice matches CLAUDE.md → re-check CRO hacks → update state.json

**`/new-component <ComponentName>`**
Create `src/components/ui/<ComponentName>.tsx` → TypeScript props interface → Tailwind only → "use client" if interactive → JSDoc → named export → add to components.json

**`/seo-audit <filepath>`**
Check: title ≤60 chars | description ≤160 chars | openGraph + twitter | unique H1 | alt text | JSON-LD correct type | slug format | no keyword cannibalization
Report only — do NOT auto-fix.

**`/cro-audit <filepath>`**
Check all 9 CRO hacks pass/fail against cro.json requirements. Quote failing lines. Suggest rewrites. Score out of 9.
Report only — do NOT auto-fix.

**`/verify-images`**
Extract all Unsplash URLs → curl 200 check → duplicate photo ID check → report ✗ failures + ✓ verified count

**`/list-themes`**
Print the full THEME GALLERY table (all 12 themes with IDs, colors, fonts, vibes). Ask user to select one.

**`/switch-theme <theme-id>`**
Load new theme from themes.json → update .claude/design.json with new theme config → rebuild tailwind.config.ts, globals.css, and all shared components to match new theme → run npx tsc --noEmit → update state.json. WARNING: This re-runs the foundation agent components but does NOT rebuild pages.

**`/preview-theme <theme-id>`**
Print a text preview of the theme: color swatches (hex values), font name, key visual treatments, section bg rotation, and a sample hero + card description in that theme's style. Does NOT write any files.

**`/build-status`**
Read state.json → print agent status table (pending/running/done/failed per agent) + deliveryChecklist pass/fail + list any failed agents with their last error

**`/rebuild-agent <agent-name>`**
Re-run a single failed agent in isolation (reads existing .claude/ memory, does NOT re-run other agents). Valid names: foundation | homepage | services | portfolio-about-contact | blog | location-pages | memory | validation

**`/update-sanity-schema <schema-name>`**
Edit schema → remind to update `src/types/` → `npx sanity schema validate` → warn on required field removal

---

## DELIVERY CHECKLIST

```
□ npx tsc --noEmit passes with 0 errors
□ All Unsplash URLs return HTTP 200
□ No duplicate Unsplash photo IDs
□ All 9 CRO hacks present on homepage
□ All nav dropdowns clickable (not CSS hover)
□ Inner page heroes don't overlap navbar
□ Blog card images load (plain <img>)
□ Google Maps embeds on homepage + contact
□ Mobile menu accordion works
□ All headings use .heading-lg/.heading-md
□ Every CTA has a booster line
□ ServiceTrustBar on every page
□ All service pages have verified hero images
□ JSON-LD on every page
□ All .claude/ memory files generated and complete
□ state.json reflects actual built state
```

---

## HOOKS

### `.claude/hooks/pre-tool-run.sh`
```bash
#!/bin/bash
if [[ "$TOOL_INPUT" == *".env"* ]]; then
  echo "❌ BLOCKED: .env files are protected."
  exit 1
fi
if [[ "$TOOL_INPUT" == *"sanity/schemas"* ]]; then
  echo "⚠️  Sanity schema edit — update src/types/ too."
fi
if [[ "$TOOL_INPUT" == *"Header"* ]]; then
  echo "⚠️  Header edit — use useState+useRef, NOT CSS group-hover."
fi
```

### `.claude/hooks/post-tool-run.sh`
```bash
#!/bin/bash
if [[ "$TOOL_INPUT" == *".tsx"* ]] || [[ "$TOOL_INPUT" == *".ts"* ]]; then
  echo "🔍 Running TypeScript check..."
  npx tsc --noEmit 2>&1 | head -30
fi
if [[ "$TOOL_INPUT" == *"app/"* ]] && [[ "$TOOL_INPUT" == *"page.tsx"* ]]; then
  echo "ℹ️  Does this page export 'revalidate = 60' for ISR?"
fi
if grep -q "text-4xl\|text-5xl\|text-6xl" "$TOOL_INPUT" 2>/dev/null; then
  echo "⚠️  Use .heading-lg/.heading-md instead of responsive heading classes."
fi
```

---

## SETTINGS

### `.claude/settings.json`
```json
{
  "model": "claude-opus-4-6",
  "permissions": {
    "allow": [
      "Bash(npm run*)",
      "Bash(npx tsc*)",
      "Bash(npx eslint*)",
      "Bash(curl -s -o /dev/null*)",
      "Bash(grep -rh*)",
      "Write(src/**)",
      "Write(.claude/**)",
      "Write(public/**)"
    ],
    "deny": [
      "Write(.env*)",
      "Bash(git push*)",
      "Bash(npm publish*)"
    ]
  }
}
```
