---
name: uworld-flowchart-logic
description: Convert a plain-text clinical topic, mechanism, or management pathway into a structured JSON flowchart specification (nodes, edges, layout type, colors, footnotes, primary sources) suitable for rendering as a UWorld-style algorithm. Trigger this skill whenever the user asks to "make a flowchart", "make an algorithm", "make a UWorld-style algorithm", "draw out the pathway/mechanism/management of X", "make a decision tree for X", or provides clinical content and wants it diagrammed. Also trigger when the user says "make this into a chart", "flowchart for [topic]", "algorithm for [topic]", "pathway/mechanism diagram", or pastes a UWorld-style figure and asks for a new one on a different topic. This skill is evidence-first: ALWAYS gather primary sources before drafting and verify every clinical claim afterward. Always run BEFORE uworld-flowchart-render.
---

# UWorld Flowchart Logic Skill

This skill is the **planning brain**. It turns clinical content into a structured JSON spec, and is **evidence-first**: every clinical claim must be tied to a primary source.

## Workflow

```
User topic ──► Step 0: Evidence gathering ──► Step 1-5: Draft spec
                                                        │
                              Step 6: Verification subagent ◄┘
                                          │
                                          ▼
                              uworld-flowchart-render ──► PNG
```

## Step 0: Evidence Gathering (MANDATORY — never skip)

Before writing any node, gather primary sources. Use the following source hierarchy (Omar's preferred order):

### Source Hierarchy (highest trust first)

1. **UpToDate / Cochrane / StatPearls** — tertiary clinical review syntheses.
   - WebFetch StatPearls article from NIH Bookshelf: `https://www.ncbi.nlm.nih.gov/books/NBK<id>/`
   - UpToDate generally not fetchable; use as a benchmark if user shares content
   - Cochrane Library: `https://www.cochranelibrary.com/cdsr/...`

2. **Specialty society guidelines** — authoritative for management algorithms.
   - ACC/AHA (cardiology), IDSA (infectious disease), ATA (thyroid), AASLD (hepatology), ACOG (OB/GYN), ATS (pulm/CC), KDIGO (nephrology), ASCO (oncology), ADA (diabetes), AAN (neurology), AAP (pediatrics), USPSTF (screening), GOLD (COPD), GINA (asthma)
   - Fetch from the society's published guideline PDF/page

3. **CDC / NIH / WHO / FDA** — public-health and regulatory references.
   - Vaccination schedules, PEP protocols, drug labels, outbreak guidance, screening recommendations

4. **PubMed primary literature (≤5 years)** — recent RCTs, meta-analyses, systematic reviews from NEJM/Lancet/JAMA/specialty journals.
   - Use the `mcp__plugin_bio-research_pubmed__search_articles` and `get_full_text_article` tools. Restrict to publication years within 5 of `today's date`.

### Search Steps

For each clinical decision point in the topic, perform at minimum:

1. **One StatPearls/Cochrane fetch** (if available) — establishes the canonical algorithm.
2. **One specialty-society guideline lookup** — confirms current management.
3. **PubMed search** for the topic — supplement with recent primary literature when guidelines are silent or out of date.
4. (If applicable) **CDC/FDA** for public-health protocols or drug indications.

Record each source in the `sources` array of the spec (see Step 5). Each source entry has `{id, type, citation, url, accessed}`.

Do NOT fabricate citations. If you cannot access a source, omit it rather than guess.

## Step 1: Classify the Layout Type

| Layout type | When to use |
|---|---|
| `vertical_linear` | Single chain of cause→effect with no branching |
| `decision_tree` | Yes/No or categorical branches that split into 2–4 children |
| `horizontal_decision` | Left-side vertical flow with side-output management arrows |
| `mechanism` | Drug/physiologic pathway with inhibitors (⊖), dashed edges, colored effect boxes |
| `multi_input_convergence` | Several parallel upstream paths converging on one or more end-effects |
| `cycle` | Closed loop where the last node feeds back to the first |
| `columnar_comparison` | 2–4 parallel columns with matched row structure across each |

Default: `decision_tree`.

## Step 2: Identify Nodes

Each node: `id` (snake_case), `text`, optional `bold`, `italic`, `fill`, `shape`, `column`, `row`, **`source`** (integer index into the top-level `sources` array, or array of indices if multiple sources support the claim).

### Authoring rules
- UWorld phrasing: short, declarative, clinically dense
- ↑/↓ arrows for increased/decreased
- Bullet multi-line content with `•`
- **Bold** the key term with `**word**`. NEVER span `**bold**` across `\n`.
- Italics for enzymes/organelles with `*name*`
- CAPS for connectors (`PLUS`, `OR`)

### Fill colors

| Name | Hex | Use for |
|---|---|---|
| `white` (default) | `#FFFFFF` | regular node |
| `blue` | `#DCE7EE` | key answer / favorable outcome / drug-corrected state |
| `salmon` | `#F8DDD7` | adverse outcome / RAAS-sympathetic / vicious cycle |
| `yellow` | `#FAF4D6` | intermediate or chronic state |
| `green` | `#E0EBD9` | favorable column in comparison |
| `gray` | `#E8E8E8` | excluded / inactive pathway |

## Step 3: Identify Edges

`from`, `to`, optional `label`, `style` (`solid` | `dashed`), `arrowhead` (`arrow` | `inhibitor` | `none`), `color` (`black` | `red`).

## Step 4: Footnotes and Abbreviations

`footnotes`: array of strings (e.g. `["*Use amox-clav when risk factors..."]`)
`abbreviations`: dict mapping abbr → full term. Every abbr used in any node MUST appear here.

## Step 5: Output the JSON Spec

Write to `<outputs>/<topic_slug>_spec.json`. **Mandatory** `sources` array — never empty.

### Schema

```json
{
  "title": "Evaluation of hyperthyroidism",
  "layout": "decision_tree",
  "sources": [
    {
      "id": 1,
      "type": "guideline",
      "citation": "Ross DS et al. 2016 American Thyroid Association Guidelines for Diagnosis and Management of Hyperthyroidism. Thyroid. 2016;26(10):1343-1421.",
      "url": "https://www.liebertpub.com/doi/10.1089/thy.2016.0229",
      "accessed": "2026-05-10"
    },
    {
      "id": 2,
      "type": "statpearls",
      "citation": "Mathew P, Rawla P. Hyperthyroidism. StatPearls. 2023.",
      "url": "https://www.ncbi.nlm.nih.gov/books/NBK537053/",
      "accessed": "2026-05-10"
    }
  ],
  "nodes": [
    {"id": "sx", "text": "**Clinical features**\n• Tremor, anxiety\n• Weight loss", "source": [1, 2]},
    {"id": "tsh", "text": "**Measure serum TSH** (± free T4)", "source": 1},
    {"id": "graves", "text": "**Graves disease**\n• ↑ TRAb / TSI", "fill": "blue", "source": 1}
  ],
  "edges": [
    {"from": "sx", "to": "tsh"},
    {"from": "tsh", "to": "graves", "label": "Low"}
  ],
  "footnotes": [],
  "abbreviations": {"TSH": "thyroid-stimulating hormone", "TRAb": "TSH receptor antibody"}
}
```

`source` types: `"guideline" | "statpearls" | "cochrane" | "uptodate" | "pubmed" | "cdc" | "nih" | "who" | "fda" | "textbook"`.

Also write a companion `<topic_slug>_evidence.md` listing every node with its supporting source(s) — makes the evidence trail human-readable.

## Step 6: Post-Draft Verification (MANDATORY — never skip)

Dispatch a verification subagent (general-purpose `Agent`) with this brief:

> "Cross-check every clinical claim in `<spec.json>` against its cited source. For each node, confirm: (a) the source's URL is real and resolves, (b) the claim is consistent with the cited source, (c) no claim is unsourced. Report claims that fail any check, including suspected hallucinated citations. Under 300 words."

Apply the subagent's findings before passing the spec to the renderer. If any citation is suspect, replace or remove it before rendering.

## Step 7: Hand Off to Renderer

After verification, invoke `uworld-flowchart-render` on the spec. The renderer emits a soft warning to stderr if `sources` is empty or any node lacks a `source` field — fix before delivering to the user.

## Quick Authoring Heuristics

1. Title verbs: `Management of …`, `Mechanism of …`, `Pathophysiology of …`, `Pathogenesis of …`, `Evaluation of …`, `Outpatient treatment of …`.
2. ≤4 bullets per box, ≤6–8 words per bullet.
3. Decision-tree: most-common branch left, time-critical (airway-first) branch left.
4. Mechanism: drug name labels the inhibitor edge, not a separate box. Use `color: "red"` for drug-action edges.
5. Cycle: clockwise; start node at top.
6. Bold markdown stays on ONE line. For multi-line bold: `**Toxic multinodular**\n**goiter**`.
7. **Never invent a citation.** If you can't find a source, ask the user before drafting that claim.
