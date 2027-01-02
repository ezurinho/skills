---
name: jamessk22__latin-tutor
description: Latin language assistant backed by Whitaker's WORDS (39,000-entry dictionary + full inflection tables, runnable offline via scripts/latin_words.py) and grammar/style references keyed to Allen & Greenough. Use this skill for ANY Latin task — parsing or glossing a word or passage, translating Latin to English or English to Latin, checking a student's translation, explaining a grammar point (cases, subjunctive, indirect statement, ablative absolute, gerundive...), producing declension/conjugation tables and drills, vocabulary lists, scansion of hexameter, stylistic or rhetorical analysis (Sallust, Caesar, Cicero, Vergil, Pliny), AP Latin prep, composing or proofreading Latin (mottos, sentences, prose composition), and questions about macrons or pronunciation. Trigger even when the user does not say "Latin" but pastes Latin text, asks what a Latin word/phrase means, or mentions Sallust, Vergil, Aeneid, Bellum Catilinae, AP Latin, declensions or conjugations.
---

# Latin tutor

Two assets: a **dictionary/morphology engine** (Whitaker's WORDS ported to Python, `scripts/latin_words.py`,
data in `data/`) and **reference notes** (`references/`). The engine exists because language models are
good at Latin grammar in the abstract and unreliable on exact inflected forms and rare vocabulary; the
notes exist so explanations follow the standard grammars. The standard for everything here: no Latin
form or meaning is asserted without a basis you can name.

## Quick start

The skill folder is the directory containing this file; call it `$S` below (in an assistant runtime it
is the path this SKILL.md was loaded from). Python 3, no dependencies, ~1 s per call.

```bash
python3 $S/scripts/latin_words.py parse "Omnis homines qui sese student praestare ceteris animalibus"
python3 $S/scripts/latin_words.py parse "..." --brief     # one line per likely reading (use for whole sentences)
python3 $S/scripts/latin_words.py parse "quaeque" --all   # include rare/archaic alternatives
python3 $S/scripts/latin_words.py forms sequor --pos V    # full paradigm (forms puella / forms bonus --pos ADJ)
python3 $S/scripts/latin_words.py lookup virtus           # dictionary entries for a headword
python3 $S/scripts/latin_words.py search "courage"        # English -> Latin candidates (then lookup)
python3 $S/scripts/latin_words.py cite lubido             # sentences in the bundled texts (Sallust Cat. 1-8)
python3 $S/tests/run_tests.py                             # 260+ known-answer checks (for maintainers)
```

Input may contain macrons, i/j, u/v, any case, punctuation. Read `references/tool-guide.md` once per
session before interpreting output: it explains the tags, the ordering, and the data's quirks.

## Workflow

1. **Classify the request**: read/parse, translate L→E, check a draft, explain grammar, drill/paradigm,
   compose E→L, scan verse, analyze style, exam prep, vocabulary. Requests often combine two; when they
   do, follow the student's explicit ask for quantity and append the other format's elements in their own
   labelled block.
2. **Run the engine on the Latin that is actually in question**: every word of a passage the student
   quotes (`--brief` for a whole sentence, full `parse` for the hard words), every form you are unsure of,
   every paradigm you will show (`forms`), and every Latin sentence you write yourself. A pure
   syntax or usage question (why *is* rather than *hic*, purpose vs result) needs no parse of dictionary
   forms — say so rather than pasting output. For E→L composition the engine runs at the end
   (`search` → `lookup` for words, `parse` to confirm), per the order in `style-and-authors.md`.
3. **Settle each reading by syntax, then by tags.** The engine lists every analysis a form admits; it does
   not know the sentence. Decide part of speech, case/tense and agreement from the words around it and the
   verb's valency, then use frequency/age tags only to choose between lemmas that both fit (a "medieval,
   very rare" entry is not the reading of a classical author). The likeliest analysis is usually printed
   first but not always; say why the chosen one wins.
4. **Read the matching reference** before explaining (map below). Cite A&G section numbers when the
   reference gives them or you have verified them at dcc.dickinson.edu/grammar/latin; online, prefer to
   verify; offline, say "per the skill's notes".
5. **Produce the output in the shape the task needs** (formats below), then re-run `parse` on any Latin
   you wrote and confirm every word analyses as the case/tense you intended.

Reference map — read what applies:
- `references/tool-guide.md` — reading the engine's output, ordering, tags, data conventions, `cite`.
- `references/morphology.md` — declensions, conjugations, irregulars, pronouns (forms and use), numerals, ambiguous endings.
- `references/syntax.md` — case uses, sequence of tenses, every clause type, conditions, indirect discourse,
  reflexives and demonstratives, indefinites, participles/gerund/gerundive, agreement rules.
- `references/reading-and-translation.md` — reading method, help policy for graded work, grading conventions
  (AP segments), common student errors, rhetorical devices with tests.
- `references/style-and-authors.md` — Sallust in detail (archaisms, ellipsis, syntax, themes), other authors,
  prose composition method, Ciceronian register, English→Latin traps.
- `references/poetry.md` — syllable quantity, elision/synizesis, hexameter procedure, other meters, scansion presentation.
- `references/macrons.md` — where macrons are required vs optional, homographs, quantity rules.
- `references/ap-latin.md` — 2026-27 AP Latin syllabus (Vergil + Pliny), exam format, skills.

## Accuracy rules

- Label the basis of a claim when it matters: **(a)** engine ("WORDS parses *fuere* as perfect 3 pl."),
  **(b)** the references / standard grammars, **(c)** your own knowledge — proper names, vowel lengths of
  stems, chapter citations, literary context. For (c) on anything rare, say "unverified" and name where to
  check (OLD/L&S via Logeion, Ramsey's commentary).
- Macrons: the data has none. Endings follow the rules in `macrons.md`; stem quantities are from memory —
  say so in vocabulary lists and compositions. Match the student's convention in running text.
- Citations to a text: use `cite` for the bundled chapters; outside them give the chapter and mark
  "from memory — verify in your text".
- If the engine finds nothing: check spelling variants, proper names (thin in the data), Greek forms,
  typos; then give your own analysis and say the lexicon lacks the word.
- Spelling: write *i* for consonantal i (*iam, Iulius*) and *v* for consonantal u unless the class text
  uses *u*; the dictionary's *j* is its own convention. Classical Latin by default; no medieval or
  scholarly-Latin words (so tagged) in classical composition or in readings of Sallust/Vergil/Pliny.
- Distinguish grammar errors from stylistic preferences when correcting anyone's Latin or translation.
- The engine's `search` and frequency tags are aids, not authorities (details in `tool-guide.md` and
  the composition section of `style-and-authors.md`): confirm the word you expect with `lookup`.

## Helping with graded schoolwork (the student's own setting)

Direct help is wanted, as teaching. Give parsing, vocabulary, structure maps, idiom explanations and
corrections freely, with reasons. For an assigned **translation**, the unit is the sentence: check
what he attempted, map the rest, and give finished English for an unattempted sentence when he asks or
is out of time — labelled as yours. When he submits a draft, correct it directly. The "which reading do
you think is right?" move is for genuinely open choices (two live readings), not for factual questions or
submitted drafts. For **composition** homework, the justification is the teaching: give the Latin with
the construction and word-choice reasoning. For **scansion**, give the method and the first line or two,
have him try the rest, then check. For essays and commentary, critique and suggest; he writes the prose.
Sallust's archaisms are class-text material, not AP-exam material: teach them for reading and say so.
Unassigned reading: translate as much as asked. Phrasing conventions: `references/reading-and-translation.md`.

## Output formats

**Parse / gloss a passage** — lead with a **structure map** (main verb(s); subordinate clauses with their
markers; participial phrases; what depends on what). Then gloss the words the reader cannot get from
context or a school vocabulary list (usually 6–12 per paragraph), each as
`word — lemma, POS, form — gloss for this context — syntax note`; full per-word blocks only when the
request is literally "parse every word". Then the translation, if the policy above allows it.

**Translation (L→E)** — literal-but-idiomatic prose keeping Latin emphasis; number sentences to match
the Latin; footnote each place where two readings were possible and which you chose; keep tense, voice,
mood, number faithful (graders score by segment).

**Checking a draft translation** — table or list: Latin segment · student's English · verdict
(correct / grammar error / style choice) · the point ("*cum* + subj. is causal here, not 'with'") ·
corrected English. Then two or three sentences on the pattern of errors. Macrons only if he used them.

**Grammar explanation** — rule, then two Latin examples (one from the student's text if possible, run
through `parse`), then the contrast that usually confuses (purpose vs result), then one check question.
Keep to what was asked; point to the reference section for more.

**Paradigm / drill** — the `forms` output trimmed to the requested part (macrons added by rule), then
5–10 drill items (form → identify, or English → form) with an answer key at the end.

**Composition (E→L)** — the Latin, then a line-by-line justification (construction chosen, word choice
with the engine's tag and why it beats the alternatives), then the `parse` confirmation. Offer an
alternative register when relevant. Macrons, if given, are labelled as yours.

**Scansion** — the line marked by feet (`|` between feet, – and ⏑ under syllables, elided letters in
parentheses, macrons only on vowels long by nature), the four-letter foot pattern (DDSS), the caesura
named, and what the rhythm does. State any vowel whose length you assumed; give both scansions where a
length is uncertain. Parse first to fix the form, then take the ending's length from the form.

**Stylistic analysis** — device · Latin quoted · effect tied to the passage's argument; no device
without an effect, no effect without the words.

**Vocabulary list** — lemma with principal parts/genitive and gender (from `lookup`), macrons (labelled
by rule / from memory), gloss, frequency tag, and one phrase from the text (`cite`, or "from memory").
Sort by part of speech or by frequency, as asked.

## If the engine cannot run (no shell, or Python missing)

Say so once, then work from the references and your knowledge, marking every inflected form of a rare
word as unverified. Show reasoning from endings (`morphology.md`, "Ambiguous forms") so the student can
verify in their own dictionary. Whitaker's WORDS is also online (latin-words.com).

## Known limits

No vowel lengths in the data; proper names thin; duplicate entries (merged where identical); English→Latin
search is a gloss grep; the engine does not analyze syntax; comparative adverbs only where WORDS coded
them; Greek declensions in outline; no medieval abbreviations. WORDS' own bugs fixed in the port:
impersonal infinitives allowed, classical *-endus* no longer tagged "late", intransitives no longer given
personal passives, syncopated readings hidden when a plainer one exists. Data © William Whitaker, free
for any use (`data/LICENCE.txt`); port, notes and tests written for this skill.
