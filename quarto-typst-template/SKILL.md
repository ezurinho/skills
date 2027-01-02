---
name: quarto-typst-template
description: Scaffold, customize, and debug Quarto custom format extensions that render to PDF with Typst (the `typst-template.typ` / `typst-show.typ` partials, `_extension.yml`, `<name>-typst` formats). Use this skill whenever the user mentions a "Quarto template", "Quarto format extension", "custom Quarto format", or "Quarto extension" together with Typst or Typst PDF — including requests to create a branded report/letter/memo/poster format, turn an existing Typst template into a Quarto format, add a YAML option (logo, colors, fonts, title page, header/footer) to an existing Typst extension, bundle fonts or @preview packages, add custom Markdown components (Lua filters turning `.badge` spans, `::: {.panel}` divs, or shortcodes into Typst function calls), or fix a Typst extension that fails to render. Also use it when the user is editing files under `_extensions/*/` that end in `.typ`, even if they don't say "extension".
---

# Quarto Typst format extensions

A Quarto Typst format extension is a folder under `_extensions/<name>/` that
supplies Pandoc template partials written in Typst. Quarto assembles those
partials into one `.typ` file, fills in document metadata, and compiles it
with its bundled Typst. Users select the format with `format: <name>-typst`.

The hard parts are almost never Typst layout itself. They are:
- getting YAML metadata into Typst without breaking syntax (Pandoc converts
  metadata to Typst *markup*, which matters a lot — see
  `references/metadata-mapping.md`);
- knowing which partial runs where, and what is defined at each point
  (see `references/partials.md`);
- the Typst version bundled with Quarto, which can differ from Typst docs or
  examples written for older/newer releases.

## Step 1: Check the environment

Run `scripts/check_env.sh` (from this skill's directory). It reports the
installed Quarto version and the bundled Typst version. Then:

- If Quarto is missing, stop and tell the user how to install it
  (https://quarto.org/docs/get-started/) — every later step depends on it.
- If you hit a missing feature or an error that looks version-related,
  run `scripts/check_env.sh --latest` to compare against the latest Quarto
  release, and suggest upgrading if it's behind.
- Note the Typst version. Write Typst code for *that* version. Typst still makes breaking changes between minor releases,
  so if you're unsure whether a function/argument exists, check
  https://typst.app/docs/ (and its changelog) rather than relying on memory,
  and prefer compiling a tiny test with `quarto typst compile` over guessing.

## Step 2: Figure out the task

- **New format** → Step 3 (scaffold), then Step 4.
- **Existing extension** (customize or debug) → read `_extension.yml` and all
  `.typ` files in the extension first, then go to Step 4 or Step 5. Don't
  re-scaffold over an existing extension.
- **Converting an existing Typst template** (a `.typ` file, a Typst Universe
  template, or a design) → scaffold, then replace `typst-template.typ` with
  the user's template function and rewrite `typst-show.typ` to map metadata
  to that function's parameters.

## Step 3: Scaffold with the Quarto CLI

Always start a new format from `quarto create` so the structure and
`quarto-required` match the installed version:

```bash
quarto create extension format:typst <name> --no-open --no-prompt
```

Run it from the directory where the new folder should be created. `<name>`
should be lowercase with hyphens (it becomes the format name
`<name>-typst`). This creates:

```
<name>/
├── README.md
├── template.qmd                      # example doc, uses format: <name>-typst
└── _extensions/<name>/
    ├── _extension.yml
    ├── typst-template.typ            # defines the template function (e.g. `article`)
    └── typst-show.typ                # `#show: doc => article(...)` mapping metadata → args
```

If the user wants the extension inside an existing project instead, scaffold
in a temp directory and move `_extensions/<name>/` into the project's
`_extensions/` folder.

You don't need to render the untouched scaffold. If your first render
fails with an error you can't trace to your edits, check the scaffold
then (for example, re-create it in a temp directory and render it).

## Step 4: Build or customize the format

Work in this order; it keeps each piece testable:

1. **Design the YAML interface first.** Decide which options users set in the
   document front matter (e.g. `org-name`, `accent-color`, `logo`,
   `confidential: true`). Reuse Quarto's standard option names where they fit
   (`title`, `subtitle`, `author`, `date`, `abstract`, `papersize`, `margin`,
   `mainfont`, `fontsize`, `toc`, `section-numbering`, `page-numbering`,
   `lang`, `logo`, `brand`) — they already work with Quarto tooling and users
   know them. Don't reuse Quarto/Pandoc option names for custom meanings
   (`to`, `from`, `format`, `output`, `template`…) — they're consumed as
   options and never reach the template.
2. **Write the Typst function** in `typst-template.typ`: named parameters with
   sensible defaults, `set`/`show` rules, title block, header/footer, then the
   `doc` body. Rename `article` if it makes the format clearer, and update the
   call in `typst-show.typ` to match.
3. **Map metadata to arguments** in `typst-show.typ`, wrapping every optional
   argument in `$if(...)$ ... $endif$` so the function's own default applies
   when the user omits it. When adding or changing options, read
   `references/metadata-mapping.md` sections 2–3 first (how metadata
   becomes Typst markup, and tested patterns for strings, colors, lengths
   and booleans) — they cover the escaping pitfalls behind most render
   failures. Read section 4 only for authors/lists, 5 for brand.yml, 6 for
   literal `$` in partials. Small edits that don't touch option mapping
   don't need it.
4. **Set defaults in `_extension.yml`** under `contributes.formats.typst`.
   Any key there acts as a default that document front matter overrides —
   both built-in options and your custom ones (example in
   `references/partials.md`).
5. **Bundle resources.** Fonts: any font the format names that isn't
   bundled with Quarto/Typst (Libertinus Serif, New Computer Modern,
   DejaVu Sans Mono) must ship with the extension, or other machines
   silently fall back to a different font. It may *look* fine on the
   machine you're on because the font is installed there. Put the files
   (plus the font's license, e.g. `OFL.txt`) in `_extensions/<name>/fonts/`
   and set `font-paths: fonts` (resolved relative to the extension);
   `scripts/verify.sh` checks portability in Step 5. Images
   referenced by the template (logos etc.): list them under
   `format-resources` so they're copied next to the document at render time.
   `@preview` Typst packages: run `quarto call typst-gather` from the
   directory containing `_extensions/` — it downloads them to
   `_extensions/<name>/typst/packages/` so rendering works offline.
6. **Override built-in partials only when needed.** `page.typ`, `notes.typ`,
   `biblio.typ`, `definitions.typ`, `numbering.typ` can be replaced by adding
   a same-named file to `template-partials`. Start from Quarto's own copy
   (see `references/partials.md` for where to find it) rather than writing
   from scratch, since other Quarto features depend on definitions in them.
7. **Custom Markdown syntax** (styled spans like `[Done]{.badge}`, divs like
   `::: {.panel}`, shortcodes): Typst can't see unknown classes, so this
   needs a Lua filter that emits Typst calls. Read
   `references/lua-components.md` and copy `scripts/typst-utils.lua` into
   the extension. Wrap each element's own content (`wrap_span`/`wrap_div`)
   so Pandoc escapes it; anything turned into a Lua string (attributes,
   kwargs) is raw text and must be escaped. If the same documents also
   render to HTML, check that your class names don't clash with Bootstrap
   (`.badge` becomes invisible in HTML).
8. **Update `template.qmd`** so it exercises every option and component you
   added, including awkward input (`#`, `[`, `$`, quotes in text; options
   left unset), and update `README.md` (install command, option table). The
   example document doubles as your test.

For a new extension, follow `references/code-style.md` (file headers,
doc comments, naming). When editing an existing one, match its style. If
the format is growing past a few hundred lines, see "Scaling up" in
`references/partials.md`. For a complete `_extension.yml` example (fonts,
resources, option defaults), see "Example `_extension.yml`" there.

## Step 5: Render, verify, debug

Run the verify script. It does every check in one call and prints a short
report, so use it rather than running the steps one by one:

```bash
<skill-dir>/scripts/verify.sh template.qmd   # add --ext _extensions/<name> if there are several
```

It also renders a minimal doc (only `title` and the format), because wrong
`$if$` guards usually break only when a value is missing. Read the PDF
text and font lines it prints: a template that silently ignores an option
still exits 0.

On failure, the error line refers to the generated `template.typ`; find
which partial produced it and fix it there. For a Typst-only problem,
iterate with `quarto typst compile template.typ`, then port the fix back.
`references/debugging.md` maps error messages to causes.

When done, summarize for the user: the files created/changed, the YAML
options the format supports (with defaults), and how to use it — either
`format: <name>-typst` in the same project, or for sharing,
`quarto use template <github-org>/<repo>` / `quarto add <github-org>/<repo>`.

## Reference files

- `references/metadata-mapping.md` — Pandoc template syntax and tested
  patterns for passing YAML values into Typst. **Read before editing
  `typst-show.typ`.**
- `references/partials.md` — how Quarto assembles the final `.typ` file,
  the built-in partials, and what is in scope where (including brand.yml
  variables).
- `references/lua-components.md`: Lua filters that turn custom spans,
  divs and shortcodes into Typst calls, including escaping, render-time
  values, and patterns for larger extensions.
- `references/code-style.md`: file headers, doc comments and naming for
  Typst partials and Lua modules.
- `references/debugging.md`: error message → cause → fix table.
- `scripts/check_env.sh`: Quarto/Typst versions (`--latest` also checks
  the newest Quarto release).
- `scripts/verify.sh`: render + PDF text, fonts, portability and
  minimal-doc checks in one report.
- `scripts/typst-utils.lua`: tested Lua helpers (escaping, value
  conversion, attribute allowlists, span/div wrappers) to copy into
  `_extensions/<name>/_modules/`.
