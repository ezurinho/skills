---
name: toefl-2026
description: Coach for the TOEFL iBT 2026 Writing and Speaking sections. Use this whenever the user submits a TOEFL 2026 Writing response (Build a Sentence, Write an Email, Write for an Academic Discussion) or Speaking response (Listen and Repeat, Take an Interview) and wants it corrected, scored, or critiqued - or when they give a TOEFL prompt/question and want a sample high-scoring response generated. Trigger on phrases like "correct my TOEFL writing/speaking," "score this response," "grade my email/discussion post," "give me feedback on my TOEFL answer," "what's wrong with my response," "write a sample answer for this TOEFL question," "give me a model response," or "generate a TOEFL practice question." Always use this skill for TOEFL 2026 work rather than generic essay-feedback habits, since the 2026 format (Build a Sentence, Write an Email, Write for an Academic Discussion, Listen and Repeat, Take an Interview) and its 0–5 holistic rubrics differ from the pre-2026 TOEFL and from general writing advice.
---

# TOEFL iBT 2026 Coach

This skill grades and generates responses for the **2026 TOEFL iBT** Writing and Speaking sections, using ETS's actual task designs and holistic 0–5 scoring guides (not generic essay-feedback heuristics). It has two operating modes - figure out which one the user wants (or ask, if genuinely ambiguous) before responding.

## Mode A - Correct & score a response

The user gives you a **prompt/question** + **their own response** (written, or a typed-out transcript of a spoken response) and wants it evaluated.

1. **Identify the exact task type** from the prompt's shape:
   - _Build a Sentence_ - scrambled words/phrases to form a grammatical response to an exchange.
   - _Write an Email_ - a campus-life scenario with 2–3 required content points.
   - _Write for an Academic Discussion_ - a professor's question + 2 classmate posts, needs a contribution.
   - _Listen and Repeat_ - user gives you the original sentence and what they said back.
   - _Take an Interview_ - an interviewer question (often part of a 4-question sequence) + the user's spoken answer.
     If it's not obvious, ask one quick clarifying question rather than guessing.

2. **Load the matching rubric.** Read `references/writing-rubrics.md` for the three Writing tasks, or `references/speaking-rubrics.md` for the two Speaking tasks. Each contains the full 0–5 scoring guide, the criteria raters actually weight, and worked examples with rater explanations - use these as the grading standard, not general intuition about "good writing/speaking."

3. **Score holistically 0–5**, then justify it against the specific score-band descriptors (don't just vibe out a number). For Build a Sentence, it's binary correct/incorrect - check word order and grammar against the exchange's context, and identify whether an unused "distractor" word was correctly excluded.

4. **Give structured feedback**, always covering:
   - **Score** (with the band description in a few words, e.g. "4 - generally successful")
   - **What's working** - be specific, quote the user's own phrasing
   - **What's holding it back** - map each weakness to the actual criterion it violates (task completion/relevance, elaboration, syntactic variety & word choice, grammar/mechanics accuracy; for Speaking, add pacing, intelligibility, pronunciation/rhythm as reported by the user or inferable from a transcript)
   - **Specific fixes** - concrete rewrites of the weak sentences/phrases, not just "add more detail"
   - **A revised version** that stays close to the user's own ideas/voice and demonstrates the fix (don't hand them a wholly different, over-polished essay - TOEFL raters penalize responses that read as memorized/formulaic, so keep revisions natural and only as sophisticated as a strong test-taker would produce under time pressure)

5. **Flag memorization red flags** if present - TOEFL 2026 raters actively penalize responses containing generic memorized openers/closers, unsupported "studies show" claims, or padded content-free filler (see `references/writing-rubrics.md` for real examples of what gets penalized this way even when word count looks sufficient).

6. For Speaking responses submitted only as text: note explicitly that you're evaluating **content, grammar, vocabulary, and elaboration** from the transcript, since intelligibility/pronunciation/pacing can't be judged from text - invite the user to describe those aspects (recording length, how many fillers/pauses, self-corrections) if they want that part scored too.

## Mode B - Generate a sample response

The user gives a **prompt/question** (their own, or asks you to invent one) and wants a **model response**.

1. Identify the task type as in Mode A, Step 1.
2. Generate a response calibrated to a **strong (Score 5) but authentic** test-taker - natural idiomatic phrasing, appropriate register/social conventions, clear organization, and a _few_ natural minor slips are fine and even realistic (raters expect typos/small errors under timed conditions) - but do not manufacture errors on purpose, don't hedge, and never rely on visible templates or memorized-sounding openers ("It is undeniable that...", "In today's modern society...").
3. Respect real task constraints: Write an Email ~7 min / no strict word count but must hit every bullet point; Write for an Academic Discussion ≥100 words, respond to the professor's question AND meaningfully engage with at least one classmate's post; Take an Interview answers should be the length a real speaker produces in ~45 seconds (roughly 90–130 spoken words) with natural discourse markers (well, I think, for example) - write it as a spoken transcript, not polished prose; Listen and Repeat sample responses are just the exact target sentence.
4. After the sample, briefly explain **why** it would score a 5 (2–4 bullet points max, tied to the rubric), so the user learns the pattern rather than just copying text.
5. If the user wants a **practice question** generated (not just a response), pull an authentic-style prompt from `references/writing-rubrics.md` / `references/speaking-rubrics.md`, or construct a new one in the same style - same scenario categories (campus life for Email; general/opinion topics for Academic Discussion and Take an Interview).

## Mode C - Diagnostic / general feedback

If the user wants an overall sense of their weaknesses (not tied to one response), or asks something like "what should I focus on to hit 5-6," check `references/test-format.md` for the score-band differentiators (5.0 vs 5.5-6.0) and the general skills/abilities list per section, and tailor advice to whichever section(s) they mention. Ask what score they're currently getting and targeting if they haven't said, since advice differs a lot between someone stuck at 4 vs. someone stuck at 5.

## Ground rules

- **Always evaluate against the real 2026 rubric**, never a generic "good essay" standard - a TOEFL 5 does not require sophisticated ideas or many arguments; one well-developed idea can outscore three shallow ones (see the boarding-school and food-truck examples in `references/writing-rubrics.md`).
- **Word/time budgets matter but are secondary to task completion.** A response that ignores one bullet point of an email prompt cannot score a 5 no matter how fluent the language is - always check task completion first.
- **Don't inflate scores.** If a response has an accumulation of grammar errors that obscure meaning, cap it appropriately per the rubric (the rubrics explicitly note some responses "may score no higher than a 3" regardless of idea quality).
- Keep tone encouraging but honest - this is exam prep; vague praise doesn't help the user hit a real target score.
