---
name: building-educational-resources
description: "Use when building narrative-led educational resources."
version: 0.9.0
author: Vorpalhex, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [education, narrative, intent, research, architecture, learning]
    related_skills: [grounded-citations, claude-design]
---

# Building Educational Resources

Build resources that teach a connected mental model, not just an inventory of facts. Explain what people were trying to accomplish, why their choices made sense under their constraints, what they rejected, and where the resulting approach fails. Use narrative as the structure for reasoning, not as decoration or permission to invent evidence. A clearly labeled fictional case is welcome when it supplies the best causal teaching journey.

## When to Use

- Create or substantially revise educational briefs, explainers, tutorials, research websites, presentations, or technical onboarding material.
- Explain the evolution of a protocol, system, institution, scientific idea, or design decision.
- A reader says the information is good but disconnected, asks for a narrative, or asks why people made these choices.
- Prepare a senior engineering/architecture brief that must connect specifications to motivations and practical tradeoffs.
- Do not force a narrative onto a lookup, checklist, raw reference table, or concise factual answer explicitly requested in that form.

## Prerequisites

No packages, credentials, or fixed delivery platform are required. Use the available retrieval, file, and browser tools. Read existing project context and prior versions before revising. Load `grounded-citations` for externally sourced claims and the matching artifact skill when producing HTML, slides, or another designed medium; this skill supplies the teaching structure, not a parallel citation or rendering system.

## Core Standard: Learning Through a Narrative

The reader should finish able to explain the causal chain and apply it to a new situation. Knowing feature names or repeating the conclusion is insufficient.

**The narrative drives the learning; it is not evidence attached after a point.** Start with an actor or system trying to accomplish a concrete goal. Something happens, an attempted solution reveals a limit, and the consequences make the next concept necessary. Name and explain the concept at that moment of need, then let the next action use it.

    Someone needs something → encounters an obstacle → tries an approach
    → sees what it changes or breaks → makes a decision → faces its consequence

Use a real case when it supplies this continuity. Otherwise choose a clearly fictional, technically plausible service, journey or scenario. Maintain the same goal, actors, objects and accumulated decisions across scenes. A hypothetical MCP service evolving toward a delivery deadline can be a better teaching narrative than a chronology of committee comments.

Use Mary, Alice, Bob and Dave as the default fictional human names in lessons, with a maximum of three fictional people in the entire narrative—not three per scene. Prefer fewer; do not add people merely to use the available names. Keep each person's role consistent and reuse them across scenes. Do not rename real people in quotations, citations or historical evidence.

Outline the events and their causal connections before assigning feature names to sections. Transitions should read as 'because this happened, the team must now...' rather than 'next feature.' Do not keep the old topic outline and merely add a named character to every explanatory paragraph.

Public deliberations, quotations and historical intent support the decisions encountered in the story. Keep them in short asides or optional design-record notes unless the actual historical struggle is itself the compelling central narrative. Research explains why the real mechanism exists; it does not have to be the learner's plot.

Reinforcement can happen inside the story: an action uses the new mechanism, the observed hypothetical consequence corrects an expectation, or a later event reuses an earlier decision. Do not mechanically interrupt every scene with 'apply it' and a glossary recap. The story must still work as a connected account if the feature labels and research asides are removed.

## Floating-Concept Budget

Use a bounded working set of **new, not-yet-reinforced concepts in the actual lesson**. The opening refresher recalls assumed prerequisite knowledge; do not force it into the new-concept budget. Treat these limits as deliberate instructional design heuristics, not universal measured limits of human memory.

- **Middle-school and high-school writing level: maximum 3 floating concepts.**
- **College-level and above: maximum 5 floating concepts.**
- Use fewer for dense, unfamiliar or highly interdependent material. If the writing level is unspecified, infer it from the stated audience and subject; default to the more conservative budget when uncertain. Choose level by the requested treatment, not the reader's age alone.

A floating concept is a distinct abstraction, term, mechanism or relationship the learner must still hold unresolved to understand what follows. Count unfamiliar acronyms and important new relationships, not just bold words or bullet points. A five-bullet glossary containing ten unfamiliar ideas is over budget. A new heading, slide or page does not reset the count. Account for unresolved dependencies carried from earlier passages.

Before drafting each lesson beat, track: explicit prerequisite knowledge; concepts stabilized in earlier beats; carried floating concepts; newly introduced concepts; maximum simultaneous floating count; and the reinforcement that closes the beat. Put this authoring ledger in working notes, not necessarily the learner-facing artifact. Do not classify the lesson's genuinely new content as prerequisite knowledge merely to evade the budget. Audit the whole lesson, not just its opening.

**Introduce → relate → reinforce → proceed.** Before adding concepts beyond the limit, stabilize the current set with a concrete application, worked example, comparison, retrieval/prediction question with an explanation, or a recap that actively reconnects the ideas. Prefer reusing the same example and vocabulary. A short recap plus an applied contrast can be enough for a brief; a decorative summary or another list of names is not. Provide an explicit answer or explanation so self-study readers can correct themselves.

After a reinforcement checkpoint, an author may treat the set as an established chunk for planning the next beat. This is a pedagogical assumption, not proof of retention. Revisit the chunk when it becomes a dependency again. Do not disguise ten new concepts as one by assigning the bundle a heading: chunking is earned through explanation and use.

Sequence new lesson concepts by dependency and defer nonessential nomenclature to the reference layer. Reinforcement should reuse concepts before demanding another abstraction. Keep lesson diagrams within the same budget: unlabeled nodes and arrows can introduce concepts too. Dense optional references are lookup material, not an excuse to require ten new concepts in the main lesson. Separately keep the refresher within its five-minute time budget.

## Procedure

### 1. Establish the learner and the question

Identify audience knowledge, purpose, format, constraints, and the decision or task this resource should enable. Ask only when ambiguity materially changes the work; otherwise use provided context and reasonable defaults.

Write down two to four learning outcomes as observable abilities, such as explaining a tradeoff, diagnosing a failure, distinguishing two similar concepts, or selecting an approach for a new scenario. Identify the misconception the resource must correct. For senior audiences, make definitions compact and precise rather than omitting the conceptual refresher. Spend the rest of the resource on architectural boundaries, costs, failure modes, and exceptions.

Completion: the resource has a specific learner and a testable learning purpose, not merely a topic.

### Required opening: a five-minute conceptual re-introduction

Begin every learning module with a clearly marked **Concept refresher — five minutes or less**, before the update/history/decision narrative, unless the user explicitly requests its omission. Make it visible by default with a direct skip-to-main-narrative link; experienced readers should be able to reorient or skip without hunting through an appendix.

Re-establish the subject's purpose, base internal abstractions, essential nomenclature and how those pieces relate. Treat these as previously learned prerequisites, not a new mini-course. State what the reader is expected to recognize. If the refresher feels unfamiliar or overloaded, direct the reader to the preceding/foundational lesson before proceeding; link a suitable real prerequisite resource when available and never invent a prior module. Do not cram genuinely new lesson material into the refresher and call it recalled knowledge. Expand the principal acronym. Include one small worked example or simple relationship diagram when it reduces cognitive load. State a key boundary or non-goal that prevents the misconception addressed by the module. Define only terms needed for the ensuing narrative; move the exhaustive glossary to reference material.

For an MCP updates module, explain MCP's purpose; host versus client versus server; tools, resources and prompts; protocol messages versus transport; capability support versus authorization. Then connect the baseline model to the changes being taught. Do not teach an old initialization/session model as a timeless base concept when those are precisely the behaviors under review.

Aim for roughly 450–650 words or less, with fewer words when diagrams, dense terminology or an exercise consume processing time. Count reader-visible words programmatically and estimate reading time conservatively; include time to interpret diagrams. Label the time as an estimate, not a measured human completion time. Cut material or move detail to references if the whole refresher is unlikely to fit five minutes. A term dump without relationships is not a conceptual re-introduction.

Completion: the refresher reactivates the prerequisite mental model, identifies what needs to be familiar before continuing, and gives a route back to foundations when needed; the whole clearly labeled refresher fits the intended time budget. It is not required to independently teach every recalled concept from scratch.

### 2. Research both the contract and its intent

Retrieve actual authoritative material before describing what a system does: dated specifications, schemas, source, primary documents, or direct measurements as appropriate. Then investigate why: public meeting notes, proposal motivation/rationale, issue discussions, review threads and replies, alternatives considered, implementation reports, and later corrections.

For design histories, collect decision records with:

- Original problem and constraints.
- Participants, dates, and the scope of each person's claim.
- Options considered, strongest objection, and the response.
- Outcome: adopted, modified, rejected, deferred, or unresolved.
- Published/current behavior, separately from historical terminology.
- Exact supporting links and short verbatim excerpts when useful.

Read surrounding replies and the final disposition. A proposal abstract is not the whole deliberation; an early meeting summary may be only a provisional direction. Preserve disagreement and corrections rather than smoothing them into an inevitable success story.

Completion: each load-bearing account of intent has attributable evidence, or is explicitly an interpretation or unknown.

### 3. Build the story spine and test its thesis

Choose a central actor/system, goal, stakes, starting state and persistent artifact. Write a scene outline in which each event changes the situation and causes the next obstacle. Map the new concepts onto those needs only after the outline has a causal spine. If the background history does not produce a useful plot, choose a clearly labeled fictional case rather than forcing a committee chronology.

State the connecting argument in one or two sentences in authoring notes; it need not be the reader's opening. Test it against counterexamples and costly tradeoffs. A good thesis explains several choices while admitting where it is incomplete.

Separate these layers explicitly:

1. **Current fact or requirement:** what the authoritative source establishes.
2. **Stated intent:** what a named participant or official rationale says they sought.
3. **Contested reasoning:** an objection, competing goal, or alternative interpretation.
4. **Observed outcome:** what shipped or what evidence shows happened.
5. **Our synthesis/recommendation:** the author's causal interpretation or advice.

Never infer intent solely from an outcome. Do not write "the committee believed" from one person's comment. Name the speaker, date, context and evidentiary limit. If minutes record consensus, scope the claim to that meeting and decision; do not extend it to every later implementation detail.

Completion: the thesis is supported, qualified, and connected to the learner's question.

### 4. Draft the main learning path

Interweave explicit learning ahead of its application: introductory narrative → core learning fact/mechanism → more narrative using the newly explained fact → next obstacle. Open with the actor attempting the task so the need is concrete, then step out of the fiction to teach the rule before the characters apply it. Do not bury the mechanism in narrative or lead with a detached feature inventory. Preserve a continuous story across these interruptions; its consequences motivate the following scene. Keep dialogue sparse and purposeful.

For HTML learning briefs, visually distinguish narrative from core teaching. Use newspaper-style serif typesetting, measured line length and editorial paragraph rhythm for story passages; use restrained technical sans-serif typography, descriptive headings, sources and maturity labels for core learning blocks. Keep them in sequential reading order rather than side-by-side columns that make the sequence ambiguous, and preserve the distinction on mobile and in print. Supporting historical records remain optional. Visual differentiation does not replace clear wording that separates fiction, sourced requirements and recommendations.

For narrative prose, use long-form explanatory journalism craft: a concrete opening event, specific stakes, selective detail, varied sentence rhythm and transitions carried by action. Explain a mechanism precisely when the event makes it necessary. Keep the instructional beat ledger in authoring metadata; do not turn every beat into a heading, definition, recap and punchline. Use a few meaningful chapter breaks, and finish with a concrete consequence that returns to the opening problem. Avoid decorative suspense, inflated metaphors, invented reporting claims and a moral at the end of every paragraph.

Track continuity explicitly: which operation is unfinished, which identity/handle still exists, what the team already decided, what changed and what remains unresolved. The narrative must demonstrate the learned mechanism through action before introducing the next unfamiliar set. Topic headings may help navigation, but must not carry the plot on their own.

For each important choice, answer:

- What was broken or expensive before?
- What were people trying to preserve or improve?
- Why not the obvious alternative?
- What objection changed the design, or remained valid despite the decision?
- What does the resulting approach guarantee, and what does it not guarantee?

Use named public exchanges and short quotations as supporting design evidence, not a mandatory interruption or the default plot. Prefer a precise disagreement over an ornamental quote endorsing the final result. Mark earlier origins when the review has a time window; distinguish proposal, merge, release, and retrieval dates.

Use examples and diagrams to reveal the mechanism. Label hypothetical examples and illustrative traces; never pass them off as measured executions. Keep analogies bounded and explain where they break. Include a meaningful counterexample to prevent overgeneralizing the thesis.

Keep historical quotations in supporting notes when they would interrupt the current scene. A scenario's fictional action may demonstrate a sourced mechanism, but must never be cited as proof of observed performance or deployment.

Completion: the main path is a causally connected story, not points followed by justifying anecdotes. Each scene stays within its 3- or 5-concept budget, including carried dependencies, and uses its concepts through action and consequences before advancing.

### 5. Give intent practical consequences

Connect the mental model to the reader's actual project, action, or decision. Tie each recommendation to a constraint or failure mode already explained. Separate recommendations from normative requirements.

Where useful, include a small transfer check: a new scenario, prediction, diagnostic question, or choice the reader can now reason through. Offer the explanation or answer separately. Do not add school-style quizzes to a staff brief unless they improve its purpose; an architectural counterfactual or acceptance test can serve the same role.

Completion: the reader can see how the explanation changes a real choice, not just recite the history.

### Term help for unfamiliar vocabulary

Mark only terms explicitly introduced as new learning in this lesson with a dashed underline. Select them from the lesson’s concept ledger, not a general unfamiliar-word glossary. Do not annotate assumed prerequisites, refresher vocabulary or core professional terminology (for senior auth engineers, principal, authentication, authorization, tokens, scopes and audience are assumed knowledge). Apply term help to the lesson’s teaching path, not unrelated appendices or quoted evidence. For interactive HTML, hovering or keyboard-focusing a term opens a popover containing a concise definition and a fresh illustrative example, different from all examples in the body. Keep examples hypothetical and do not add named characters to the narrative cast. Provide touch activation and outside-tap dismissal. Escape dismisses without stealing focus or immediately reopening under the same stationary pointer; moving away also dismisses. Keep the popover open while the pointer moves onto it so it can be read. Use accessible focusable triggers and associated tooltip semantics, constrain positioning to the viewport, and do not use the browser’s native title tooltip. Preserve citations, links, literal code and quoted evidence. Test hover, leave, Escape, keyboard focus, touch and narrow-screen bounds. Optional definitions support recall; they do not excuse concept flooding or replace the core explanation.

### 6. Separate teaching from reference

Keep the narrative on the main reading path. Put exhaustive feature inventories, maturity/status tables, wire contracts, API details, implementation matrices, and long bibliographies into clearly labeled appendices or expandable reference sections.

Reference material must remain findable and precise. Preserve distinctions such as released core versus Stable/Beta extension versus open proposal, or documented implementation versus measured deployment. Do not let narrative compression erase normative details.

Use `templates/narrative-brief.md` as a drafting scaffold when helpful; it is not a rigid output schema.

Completion: a reader can follow the argument without consulting every table, and an implementer can still locate exact details.

### Multiple complementary representations

Choose another representation only when it clarifies a specific learning obstacle. Relationships call for a diagram, order/timing for a sequence or stepped animation, lifecycle for a state machine, quantities for a graph backed by real data, and consequences for an interactive experiment. Prefer authored, inspectable diagrams and small deterministic models over searching for decorative pictures or adding video for variety. More media is not automatically better learning; do not invoke fixed visual/auditory learning styles.

Place the representation at the point of need, after the mechanism is explained. Reuse the prose’s names, identifiers, colors and terminology. A useful pattern is read → predict → manipulate/step → compare with an explicit explanation. Count genuinely new concepts in visuals against the same concept budget. Clearly label simulated states and selected branches as illustrative, not executions, measured performance or exhaustive protocol guarantees. Show uncertainty and alternative outcomes rather than making races falsely deterministic.

Keep essential explanations in text. Provide keyboard-operable controls, labels and non-color status distinctions, a static equivalent when scripts are unavailable, and a useful print view. Avoid autoplay, unnecessary motion and remote dependencies. Test every modeled state/transition, not just the opening screenshot.

Quality limitation: an agent can inspect an image or sampled video frames, but this does not reliably establish technical accuracy, temporal completeness, pedagogical effectiveness or suitability for the learner. A polished visual can confidently teach a false model. Evaluate technical semantics against sources, reader interpretation with the intended-reader sub-agent, and rendering/accessibility through artifact tests as separate checks. Do not claim a successful render proves learning. Fold visual reader review into the same maximum-two-pass budget, not a separate unlimited loop.

Use external photos/video when real observation is necessary. Specify the learning purpose, inspect the relevant segment (including meaningful transitions), verify provenance/licensing, and disclose unreviewed portions. A transcript or thumbnail alone cannot establish visual quality. Omit unverified media rather than padding a resource. Preserve a short authoring note on these quality limits and the representation’s tested boundaries.

### Reader-perspective sub-agent review — maximum two passes

Before final delivery, invoke an independent sub-agent as the intended reader. State the reader’s age or professional level, assumed knowledge, unfamiliar subject matter, learning goal and the exact current artifact to read. For example: a staff engineer fluent in distributed systems and ordinary auth but new to these MCP revisions; or an eleven-year-old encountering algebra for the first time. The agent must read the resource itself without author explanations or external research that could silently fill its gaps. It may inspect the visible reference layer and term help, but must distinguish required main-path explanations from optional lookup.

Request a list of genuine reader questions: for each, give the passage/anchor, the question in the reader’s voice, the missing connection or ambiguity, and whether it blocks the stated learning goal. Ask for unclear mechanisms, prerequisites, transitions, inconsistent terminology, evidence/status distinctions and unsupported leaps—not generic editorial wishes or an invitation to expand the scope. Return an empty list if there are no substantive questions. This is a simulated reader, not evidence of human comprehension.

The parent evaluates each question against the intended scope and authoritative sources, then fixes the original teaching text so the reader no longer needs to ask it. Explain at the point of need, preserve narrative continuity and concept budgets, and do not merely append an FAQ or hide essential clarification in a tooltip. Correct actual misunderstandings in the text; do not invent facts to satisfy a reviewer. Record the questions, edits and any genuinely out-of-scope or unresolved items in authoring notes.

One pass means one sub-agent invocation followed by the parent’s fixes. Run at least one pass when sub-agents are available; optionally run one further pass on the revised artifact. Never exceed two invoke-and-fix cycles for a resource revision, spawn parallel reviewers to evade the cap, or continue looping until approval. After the last fixes, run normal artifact checks without another reviewer. If a material issue remains after two passes, disclose it rather than claiming approval. If sub-agents are unavailable, disclose the skipped review rather than impersonating independent feedback.

### 7. Build and exercise the artifact

Produce the requested working artifact, not a description of one. For a throwaway website, prefer self-contained HTML/CSS with minimal JavaScript, local assets, semantic navigation, responsive layout and print support. Follow the relevant design skill rather than copying one layout into every resource.

Use the user's designated project/output location. Preserve the previous version when making a substantial revision; state which file is the current entry point. Avoid unnecessary frameworks, hosting, telemetry or publication.

With `browser_exec` when available, open the actual artifact, inspect screenshots and test navigation, reference disclosure, filters and print behavior. Check that anchor navigation reveals collapsed ancestors. Validate citations, internal links and script syntax. Test the primary desktop and mobile layouts; tables may scroll inside wrappers without overflowing the page. Distinguish testing a print handler from verifying an exported PDF.

Completion: the artifact exists, its important interactions have been exercised, and verification limits are recorded honestly.

## Pitfalls

- **Conflating recall with instruction:** do not turn the refresher into a concept-budgeted introductory course while leaving the new lesson unaudited. Recall established prerequisites; teach unfamiliar material in the right lesson.
- **Concept flooding:** count the simultaneous unresolved working set, not the number of terms per paragraph. Section boundaries, labels, dense diagrams and glossary tables do not magically stabilize concepts.
- **False stabilization:** naming a recap or showing a definition is not evidence that a person learned it. Design meaningful reinforcement; distinguish the author's planned checkpoint from observed learner understanding.
- **Inventory disguised as education:** a catalog can be accurate yet teach no mental model. Reorganize around problems and decisions, not just polish transitions.
- **Point-first pseudo-narrative:** 'here is the concept; here is a story to justify it' reverses the teaching mechanism. Make the event create the need to understand the concept.
- **Character-name wallpaper:** adding a fictional engineer to independent feature examples does not create a narrative. Preserve a goal, state changes and causal transitions across scenes.
- **Confusing fiction with evidence:** fictional actors, dialogue and scenario outcomes are allowed when clearly labeled. Do not fabricate quotations, motives or decisions for real people, or present hypothetical tests, logs, performance numbers or successful deployments as real execution.
- **Retrospective inevitability:** an accepted design may have real losers and valid unresolved objections. Include them.
- **Treating all sources alike:** historical comments explain reasoning; current specifications define current behavior. Adoption evidence answers a different question again.
- **Intent without constraints:** explaining what people wanted without why alternatives were inadequate produces biography, not useful design understanding.
- **Analogy substituting for mechanism:** explain the actual process and failure modes, then use the analogy to reinforce it.
- **Reference overload:** putting every exception up front destroys the learning sequence; omitting them entirely destroys usefulness. Layer the artifact.
- **Narrative bloat:** do not append an entire essay above an unchanged wall of tables. Recompose and move detail off the main path.
- **False learning verification:** checking that HTML renders does not prove a person understood it. Test artifact behavior and audit the teaching outcomes separately.

## Verification

Before delivery, check both dimensions:

**Learning audit**
- A clearly marked conceptual refresher precedes the main narrative, covering purpose, base abstractions and essential nomenclature in an estimated five minutes or less, with a skip link and a checked word/time budget.
- The actual lesson opens on an actor/system trying to achieve a goal, not a point followed by its justification.
- Each scene changes the situation and makes the next scene necessary; the causal story survives removing concept labels and research asides.
- The same service/task/artifact persists across scenes, and prior decisions constrain later actions.
- Real public deliberations support the encountered tradeoffs; fictional events and observed evidence are explicitly separated.
- The writing level selects a 3-concept (middle/high school) or 5-concept (college+) maximum; each beat accounts for carried concepts, new concepts and its reinforcement checkpoint.
- The actual lesson, including diagrams and applied conclusions, respects that budget; the prerequisite refresher is separately checked for clarity and time, not capped as new instruction.
- The whole lesson has been audited; no burst of ten unfamiliar terms is hidden in a list, disguised as prerequisite recall, or labeled as one chunk.
- Major sections causally connect rather than merely share a topic.
- Intent is attributable; synthesis is labeled; uncertainty remains visible.
- Important alternatives, objections, compromises and remaining gaps are explained.
- Examples teach a mechanism and do not overclaim analogy or evidence.
- The conclusion enables the intended decision or task and addresses the initial misconception.
- The reader has enough reasoning to handle at least one meaningful new case.

**Evidence and artifact audit**
- Sources support the precise claims, quotations and dates attributed to them.
- Draft/provisional reasoning is not represented as adopted/current behavior.
- Inventory and exact contracts remain accessible without dominating the main path.
- Citation/anchor validation, relevant syntax checks and browser interactions pass, or blockers are disclosed.
- Prior versions are preserved where appropriate; the final path is unambiguous.

Finish with a short report: artifact path, substantive improvement, what was verified, and any real remaining limitation. Do not replay the research process.
