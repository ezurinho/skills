# Performance & SEO

> **Version:** 1.0.0 | **Updated:** 2026-04-02 | **Category:** Frontend / Infrastructure

## When to Activate

- Optimising page load speed, interactivity, or visual stability
- Implementing lazy loading, code splitting, or resource hints
- Choosing a rendering strategy (SSR, SSG, ISR, CSR, streaming)
- Setting up performance budgets or monitoring
- Adding SEO metadata, structured data, or sitemap
- Improving Lighthouse scores or Core Web Vitals field data
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, or SerenaTech

## Core Rules (always enforce)

1. **Meet all three CWV thresholds.** LCP < 2.5s, INP < 200ms, CLS < 0.1. Measure at the 75th percentile of real-user data, not lab-only. ([web.dev](https://web.dev/articles/vitals))
2. **Preload the LCP resource.** Identify the LCP element (usually a hero image or heading). Preload it: `<link rel="preload" as="image" href="..." fetchpriority="high">`. Never lazy-load the LCP element. ([web.dev](https://web.dev/articles/optimize-lcp))
3. **Lazy-load everything below the fold.** Images: `loading="lazy"`. Routes: `React.lazy()` + Suspense. Components behind interaction: dynamic `import()`. ([web.dev](https://web.dev/articles/codelab-code-splitting))
4. **Set explicit dimensions on all media.** Every `<img>`, `<video>`, `<iframe>` must have `width` + `height` or `aspect-ratio` to prevent CLS. ([web.dev](https://web.dev/articles/optimize-cls))
5. **Use `fetchpriority` to signal importance.** `fetchpriority="high"` on LCP image/font. `fetchpriority="low"` on below-fold images and non-critical scripts. ([web.dev](https://web.dev/articles/fetch-priority))
6. **Minimise main-thread work for INP.** Break long tasks with `scheduler.yield()` or `setTimeout(0)`. Move heavy computation to Web Workers. Keep event handlers < 50ms. ([web.dev](https://web.dev/articles/optimize-inp))
7. **SSR or SSG by default.** Serve HTML from the server for every public page. CSR only for authenticated, app-like experiences behind login. Use streaming SSR for long pages. ([web.dev](https://web.dev/articles/rendering-on-the-web))
8. **Performance budget enforced in CI.** JS < 200KB gzipped, CSS < 50KB gzipped, total page < 1MB. Fail the build if budget is exceeded. ([web.dev](https://web.dev/articles/performance-budgets-101))
9. **Monitor with Real User Monitoring (RUM).** Use the `web-vitals` library to report LCP, INP, CLS from real users. Alert on regressions. Don't rely on lab-only tools. ([web.dev](https://web.dev/articles/vitals-measurement-getting-started))
10. **Every public page needs SEO metadata.** Unique `<title>`, `<meta name="description">`, canonical URL, Open Graph tags, and structured data (JSON-LD). ([Google Search Central](https://developers.google.com/search/docs/crawling-indexing))

## Rendering Strategy Decision Matrix

| Strategy | When to use | LCP | INP | SEO |
|---|---|---|---|---|
| **SSG** (Static Site Generation) | Content changes infrequently (blog, docs, marketing) | Best | Best | Best |
| **ISR** (Incremental Static Regen) | Content changes periodically (product pages, listings) | Great | Great | Great |
| **SSR** (Server-Side Rendering) | Content is personalised or real-time (dashboard, feed) | Good | OK | Good |
| **Streaming SSR** | Long pages with slow data sources | Good (early flush) | OK | Good |
| **CSR** (Client-Side Rendering) | Authenticated app-only (no SEO needed) | Poor | Varies | Poor |

Default: **SSG > ISR > SSR > CSR**. Only use CSR when you have no choice.

## Resource Loading Priority Map

| Resource | Priority | Technique |
|---|---|---|
| LCP image/font | Highest | `<link rel="preload" fetchpriority="high">` |
| Critical CSS | Highest | Inline in `<head>` or `<link rel="preload">` |
| Primary JS bundle | High | `<script>` (not defer for critical path) |
| API data for above-fold | High | `preconnect` + early fetch |
| Below-fold images | Low | `loading="lazy" fetchpriority="low"` |
| Third-party scripts | Low | `<script defer>` or `<script async>` |
| Analytics/tracking | Lowest | Load after `onload` event |

## Anti-Patterns (never do)

- Lazy-load the LCP image (delays the most important metric)
- Missing `width`/`height` on images (causes CLS)
- Long tasks > 50ms blocking main thread (kills INP)
- `document.write()` or synchronous `<script>` in `<head>`
- Uncompressed images (use WebP/AVIF, not raw JPEG/PNG)
- Render-blocking CSS for below-fold styles
- Client-side rendering for SEO-critical pages
- No canonical URL (causes duplicate content)
- Missing `<title>` or `<meta description>` on any page
- Lab-only performance testing (no RUM)
- No performance budget in CI (bundle grows silently)

## File Map

| What | File | Use for |
|---|---|---|
| Core Web Vitals | `templates/core-web-vitals.ts` | LCP, INP, CLS optimisation patterns |
| Loading strategy | `templates/loading-strategy.tsx` | Preload, lazy, code splitting, resource hints |
| SSR & rendering | `templates/ssr-rendering.ts` | SSR, SSG, ISR, streaming, hydration |
| RUM & budgets | `templates/rum-and-budgets.ts` | web-vitals setup, budgets, CI, alerting |
| SEO foundations | `templates/seo-foundations.tsx` | Metadata, structured data, sitemap, robots |
| Sources | `references/sources.md` | Official docs |
| Full example | `examples/optimised-page.tsx` | Page with all perf + SEO patterns applied |

## Quality Gate

Before shipping any page:

- [ ] LCP < 2.5s (lab + field)
- [ ] INP < 200ms (lab + field)
- [ ] CLS < 0.1 (lab + field)
- [ ] LCP resource preloaded with `fetchpriority="high"`
- [ ] Below-fold images lazy-loaded
- [ ] All images have `width`/`height` or `aspect-ratio`
- [ ] Images in WebP/AVIF format
- [ ] JS bundle < 200KB gzipped
- [ ] No long tasks > 50ms in critical path
- [ ] SSR/SSG for all SEO-critical pages
- [ ] Unique `<title>` and `<meta description>`
- [ ] Canonical URL set
- [ ] Open Graph + Twitter Card tags
- [ ] Structured data (JSON-LD) where applicable
- [ ] RUM reporting (web-vitals) active
- [ ] Performance budget enforced in CI

## Authoritative Sources

| Topic | Source |
|---|---|
| Core Web Vitals | [web.dev/articles/vitals](https://web.dev/articles/vitals) |
| LCP | [web.dev/articles/lcp](https://web.dev/articles/lcp) |
| Optimise LCP | [web.dev/articles/optimize-lcp](https://web.dev/articles/optimize-lcp) |
| INP | [web.dev/articles/inp](https://web.dev/articles/inp) |
| CLS | [web.dev/articles/cls](https://web.dev/articles/cls) |
| Top CWV improvements | [web.dev/articles/top-cwv](https://web.dev/articles/top-cwv) |
| Fetch Priority API | [web.dev/articles/fetch-priority](https://web.dev/articles/fetch-priority) |
| Preload critical assets | [web.dev/articles/preload-critical-assets](https://web.dev/articles/preload-critical-assets) |
| Preconnect | [web.dev/articles/preconnect-and-dns-prefetch](https://web.dev/articles/preconnect-and-dns-prefetch) |
| Resource hints | [web.dev/learn/performance/resource-hints](https://web.dev/learn/performance/resource-hints) |
| Code splitting (React) | [web.dev/articles/code-splitting-suspense](https://web.dev/articles/code-splitting-suspense) |
| Lazy loading images | [web.dev/lazy-loading](https://web.dev/lazy-loading) |
| Rendering on the web | [web.dev/articles/rendering-on-the-web](https://web.dev/articles/rendering-on-the-web) |
| Measuring web vitals | [web.dev/articles/vitals-measurement-getting-started](https://web.dev/articles/vitals-measurement-getting-started) |
| web-vitals library | [npmjs.com/package/web-vitals](https://www.npmjs.com/package/web-vitals) |
| Google crawling/indexing | [developers.google.com](https://developers.google.com/search/docs/crawling-indexing) |
| JavaScript SEO | [developers.google.com](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics) |
| Robots meta tags | [developers.google.com](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag) |
| Meta tags Google supports | [developers.google.com](https://developers.google.com/search/docs/crawling-indexing/special-tags) |
| CWV in Google Search | [developers.google.com](https://developers.google.com/search/docs/appearance/core-web-vitals) |

See `references/sources.md` for expanded notes.
