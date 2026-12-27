# PDF Generation

> **Version:** 1.0.0 | **Updated:** 2026-04-06 | **Category:** Document Output

## When to Activate

- Building invoices, quotes, reports, certificates, tickets, statements, or downloadable export packs
- Creating branded PDF templates with logos, typography, and theme color systems
- Injecting dynamic customer, billing, order, analytics, or compliance data into documents
- Offering browser download, email attachment, or server export flows
- Rendering HTML/CSS layouts that must print cleanly to PDF
- Working on SKOUTEX, ExtraNinety, SuperNinety, DIAN, SerenaTech, or Piscilimp

## Core Rules (always enforce)

1. **Choose the renderer deliberately.** Use `pdf-lib` for low-level drawing and filling existing PDFs, use `@react-pdf/renderer` for component-driven documents, and use Puppeteer plus print CSS when browser layout fidelity matters. ([PDF-LIB](https://pdf-lib.js.org/), [React-pdf](https://react-pdf.org/), [Puppeteer Page.pdf](https://pptr.dev/api/puppeteer.page.pdf))
2. **Normalize document data before rendering.** Build a typed view model with preformatted currency, dates, totals, and labels. Never bind raw API responses directly inside PDF layout code.
3. **Brand is configuration, not duplication.** Logos, page chrome, colors, and fonts come from a theme object or token layer, not hardcoded per document variant.
4. **Page size and margins are part of the contract.** Declare `A4`, `Letter`, or custom dimensions explicitly and keep header/footer spacing stable. ([MDN @page](https://developer.mozilla.org/en-US/docs/Web/CSS/@page), [Puppeteer PDFOptions](https://pptr.dev/api/puppeteer.pdfoptions))
5. **Plan pagination.** Repeat headers, protect totals/signatures, and prevent accidental row splits using `wrap={false}`, CSS `break-*`, or manual overflow checks. ([React-pdf](https://react-pdf.org/), [MDN break-inside](https://developer.mozilla.org/en-US/docs/Web/CSS/break-inside))
6. **Keep assets deterministic.** Prefer local or trusted assets, preload fonts/images, and avoid flaky remote fetches during export.
7. **Browser download flows must clean up memory.** Use `Blob`, `URL.createObjectURL()`, `a[download]`, and `URL.revokeObjectURL()` correctly. ([MDN Blob](https://developer.mozilla.org/en-US/docs/Web/API/Blob), [MDN createObjectURL](https://developer.mozilla.org/en-US/docs/Web/API/URL/createObjectURL_static), [MDN download](https://developer.mozilla.org/en-US/docs/Web/API/HTMLAnchorElement/download))
8. **Server-side generation is the default for sensitive or heavy PDFs.** Do not force the browser to build privileged, large, or audited documents from raw internal data.
9. **Print-to-PDF needs print-specific CSS.** Use `@media print`, `@page`, `break-inside`, and exact color controls when brand fidelity matters. ([MDN Printing](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_media_queries/Printing), [MDN print-color-adjust](https://developer.mozilla.org/en-US/docs/Web/CSS/print-color-adjust))
10. **Validate with real data extremes.** Test long names, many rows, multi-page tables, empty states, and brand/theme variants before shipping.

## Render Paths

| Path | Best for | Stack |
|---|---|---|
| Programmatic PDF | Existing forms, certificates, receipts, page-by-page drawing | `pdf-lib` |
| Component PDF | Invoices, reports, proposals, reusable document UIs | `@react-pdf/renderer` |
| Print-to-PDF | HTML/CSS layouts, browser-accurate branding, print-ready views | Puppeteer + print CSS |

## Anti-Patterns (never do)

- Mixing raw API reads with page coordinates deep inside render code
- Creating one-off document forks for each customer brand
- Reusing screen CSS and hoping print preview behaves
- Loading logos or fonts from unstable third-party URLs at export time
- Generating admin-only PDFs entirely in the browser
- Letting totals, signatures, or legal text split across pages accidentally
- Returning unnamed downloads like `download.pdf` with no document metadata
- Signing off on a template that only worked with one short happy-path payload

## File Map

| What | File | Use for |
|---|---|---|
| Programmatic template | `templates/pdf-lib-template.ts` | Drawing branded pages and filling existing PDFs |
| Component document | `templates/react-pdf-document.tsx` | React-driven document layout, headers, tables, footers |
| Print CSS | `templates/print-ready-layout.css` | `@page`, print margins, page-break control, color fidelity |
| Browser download | `templates/download-flow.ts` | Blob download, filenames, cleanup, API export flow |
| Server rendering | `templates/server-pdf-render.ts` | Puppeteer PDF export for HTML/CSS documents |
| Sources | `references/sources.md` | Official docs for libraries, print CSS, and browser APIs |
| Full example | `examples/branded-invoice-pdf.tsx` | End-to-end branded invoice using shared document view data |

## Quality Gate

Before shipping any PDF export:

- [ ] Renderer choice matches document complexity and deployment constraints
- [ ] Dynamic data is normalized into a stable document view model
- [ ] Logo, colors, fonts, and filenames come from a brand-aware config
- [ ] Page size, margins, and header/footer spacing are explicit
- [ ] Tables, totals, signatures, and legal text survive multi-page output
- [ ] Browser downloads set the correct MIME type and revoke object URLs
- [ ] Sensitive or large exports render on the server where appropriate
- [ ] Print CSS is tested in preview/PDF output, not just screen mode
- [ ] Long-content and empty-state payloads have been verified
- [ ] Example output matches the shipped template path

## Authoritative Sources

| Topic | Source |
|---|---|
| Programmatic PDF generation | [PDF-LIB](https://pdf-lib.js.org/) |
| React-based documents | [React-pdf](https://react-pdf.org/) |
| Server print-to-PDF | [Puppeteer Page.pdf()](https://pptr.dev/api/puppeteer.page.pdf) |
| PDF print options | [Puppeteer PDFOptions](https://pptr.dev/api/puppeteer.pdfoptions) |
| Print styles | [MDN Printing](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_media_queries/Printing) |
| Page size and margins | [MDN @page](https://developer.mozilla.org/en-US/docs/Web/CSS/@page) |
| Download API | [MDN HTMLAnchorElement.download](https://developer.mozilla.org/en-US/docs/Web/API/HTMLAnchorElement/download) |
| Object URLs | [MDN URL.createObjectURL()](https://developer.mozilla.org/en-US/docs/Web/API/URL/createObjectURL_static) |
| Blob construction | [MDN Blob](https://developer.mozilla.org/en-US/docs/Web/API/Blob) |
| Print dialog | [MDN Window.print()](https://developer.mozilla.org/en-US/docs/Web/API/Window/print) |

See `references/sources.md` for expanded notes and renderer-selection guidance.
