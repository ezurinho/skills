---
name: analyse-review-consolidate
description: Process for general analysis. Use when investigating any mystery, whether a problem with a system or a question of theology.
user-invocable: true
---

We select a subfolder for the work. If no location is indicated, "docs/analysis/<name>" where name is determined from the session name, or from a clue in the prompt, or a couple of random words hyphenated together.

Subagents will be producing documents. Documents are written following the glfm skill if available, and stored in the selected subfolder.

The basic subagent flow is: explore -> analyse -> review -> consolidate

Keep main agent context minimal, use subagents for the work (do not fork). The consolidation can be performed by the last review agent.

Explore agents find context relevant to the issue. The results of the exploration are combined into a document providing the context and sources of context it believes is relevant, and which the analysis agent will be able to make use of.

The analysis agent investigates using context from the explore agent, though it can seek out more sources if required. It attempts to provide a theory for the mystery, backed up with evidence. If the mystery indicates a problem to solve, it can attempt to synthesize a solution. It creates a document presenting theory, evidence with reference to source material, proposed solutions, with argument for each. 

The skeptical reviewer validates the analysis and selects to either accept and pass to consolidate, or return for another analysis -> review loop. If, after three loops, convergence is not obtained, proceed to consolidate in any case raising the points of dispute. The review agent also produces a document.

On loop, the analysis agent has access to all documents so far, and can seek out further sources. Its goal is the same as the first analysis agent, and it will produce a document for review. This document can refer to the previous document, and should be clear about what has changed. As before it passes to a review agent (with all documents so far). The review agent will determine whether to loop again or to accept.

Once the review agent passes the analysis or three iterations are complete, a consolidated document is produced (the last review agent is probably best placed to do this, since it has the context already). This document is a stand alone document that brings together the final result. It does not refer to the other documents from this process. It does refer to primary sources, with quotes and references. It contains a list of source material that was used through the process. Its purpose is the same as the analysis document: presenting an understanding of the mystery with evidence, and presenting possible solutions with arguments. It finishes with areas of doubt, or under contention, with explanations as to why. It has next steps to take, to understand more deeply, or to solve, or other actions that are indicated by the analysis.
