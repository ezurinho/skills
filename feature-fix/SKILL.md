---
name: feature-fix
description: Feature-Fix process. Used for implementing features or fixes to a codebase.
user-invocable: true
---

# Feature/Fix Process

## Preliminaries

We select a subfolder for the work. If no location is indicated, "./docs/impl/<name>" where name is determined from the session name, or from a clue in the prompt, or a couple of random words hyphenated together.

Subagents will be producing documents. Documents are written following the glfm skill if available, and stored in the selected subfolder.

A formal specification may exist; this specification may have been produced by an analysis phase. The documents generated in this process are not formal specifications - they are vital to the correct and good implementation, but they are not timeless as specifications are; they are coupled to this phase. 

## Version control (branch + incremental commits)

The feature-fix runs on its own branch so that every green checkpoint is committed and nothing valuable lives only in the working tree. Unstaged working-tree changes are one stray `git checkout`/`git restore`/`git reset` away from being lost; the defence is not filesystem isolation but committing each milestone as it lands.

- **Branch, not a nested worktree (default).** Create a `feature-fix/<name>` branch off the current (parent) branch, in the current working tree. Worktrees earn their keep isolating parallel, long-lived *investigations* that each need an independent working tree; a feature-fix is a focused, largely *sequential* sub-task (implement -> review -> implement), and the parallel agents within it (recon/review) are read-only and do not build. A separate worktree duplicates the whole working tree and rebuilds all build artifacts from scratch (splitting the build cache and slowing the many build/test cycles a feature-fix runs), so reserve it for the rare case where you must keep working in the parent tree *concurrently* with a long-running feature-fix. Either way, the commit discipline below is identical.
- **Commit at each milestone of the process, on the feature-fix branch:**
  - **After planning** - once the plan-final is written and the user has approved any resolved spec/requirement flaws, commit the planning documents.
  - **After each implementation agent completes** - as soon as its build and tests are green, commit (the code plus its impl-notes). This is the load-bearing safety point: a reviewed, green implementation must never sit only in the working tree through the review and cleanup stages.
  - **After the final review** - commit the final-review document and any pre-commit cleanup.
- **The final commit is user-gated and squashed to the parent branch.** When the final review is positive and the user signs off, squash the feature-fix branch's commits into a single commit on the parent branch it was started from (e.g. `git merge --squash feature-fix/<name>` from the parent, then one commit). The parent branch gets one clean commit per feature-fix; the granular checkpoints remain on the feature-fix branch for provenance.
- Never commit to the parent branch mid-process; never leave a green, reviewed implementation unstaged.

## When to use

This process will be used when the requirements are clear - i.e. we have a specification. We understand the feature we are trying to build, or the bug we are trying to fix, and we know, at a specification level, what needs to be done. If we do not yet understand what we are trying to do then we should suggest to the user that we discover that before moving to implementation.

If the specification is informal, and the feature is simple, feel free to proceed. But likewise, if the feature or fix is not simple, and a formal specification is necessary, suggest this to the user before moving forward.

To keep context in the main agent low, delegate to subagents (do not fork).

## Broad guidelines for planning / implementation

We deal a lot with asynchronous systems. State representation is very important.

Given a component (an object or other entity with an interface), model it as a state machine. Use sum types for explicit representation of states. DO NOT represent multiple states as a product type with fields that may or may not be present. 

This hold for all levels of the system (a component will have subcomponents that have their own state machines).

Events (messages, method calls, etc - entry or interaction with a component) - the dynamic part of the system. 

Enumerate the states and the events that can occur, and what should happen given a particular state.

When an event occurs, match against the current state. Explicitly match each state. Do not have a default case. Multiple states can share the same  the same implementation (C style switch case fall through), but logging should make it clear what the state is. Impossible combinations of event x state can be treated as fatal (this is a modelling error). Logs should make it very clear what the state and event were. 

Be concise, but be correct.

For languages that have nullable variables, try to make it explicit at interface boundaries whether a value is required or is optional. Check for null safety. 

## Tests

A special note about tests, for both implementation and implementation review agents: tests should be concise, they should fail on any error.

Once an implementation agent writes a test and it compiles, if it fails this implementation agent must not change the test.

The review agent will determine what to do with a failing test. The review agent should be looking for additional problems revealed by the test. A failing test can be a very positive result, as it reveals unknown bugs. The goal is not to make the tests pass. The goal is to rigorously validate the system.

If the review agent finds the test indicates a bug outside the scope of the current feature/fix, it includes it in its review, and the final review agent will include it in the final review.

After the review agent has determined the cause of the failed test, another implementation iteration can fix it. The review agent can determine if the test needs to be fixed or the code, and if it believes the test is wrong, then it can authorise the implementation agent to fix the test. 

Tests should not be vacuous, and they must carry their weight. The review agent can recommend deleting tests that do not pass this bar.

## Basic flow

(planning -> review) -> (implementation -> review) -> final review

Stages in parentheses may be looped.

## Planning loop

### Planning Agent
  
The goal of the planning agent is to come up with a detailed implementation plan.

To do this it can make use of sub agents, such as explore agents, or research agents, so that the planning agent can make optimal use of its context.

If the planning agent discovers a significant flaw in the requirements/specification, the agent should write this up in a document with justification and references. The process should stop and the user should resolve the flaw. 

If the planning agent discovers a minor flaw that can be resolved as part of planning, it should be recorded and highlighted in the planning document, and the process should not continue to implementation without the user giving approval for the resolution.

When the planning agent believes it has a complete, detailed plan, it writes it to disk.

The first plan must be self contained and complete, it should not need to reference any other document from this process (it can reference specification documents, but implementation agents should not be required to read specification documents).

If this is not the first planning iteration, the agent writes the next version of the plan, emphasising the changes from prior documents, with concise justifications. This plan can reference all previous plans and reviews from this process.

Artifacts used as reference material for generating the plan should be listed at the end of the plan.

### Planning Review Agent

The planning review agent is a skeptical review agent that is attempting to find flaws in the plan, or prove it sound and correct. It should justify its findings. It should consider the impact on other areas of the system. It should judge it by the state machine guidelines and show exhaustiveness.

The review agent must write its findings to disk.

Most importantly, as part of its review the agent has to make a decision (and this decision must be clear in the review document):

#### Go ahead with implementation

Proceed to implementation.

The review agent writes a plan-final document that consolidates the plan into a single document.

This plan-final document must be completely self contained. It should not reference other planning or planning review documents. It can reference specifications, but an implementation agent should not need to read the specification documents. Any important context should be included in the plan-final document.

Importantly, if the planning agent resolved flaws in the specification that need approval, this should be sought from the user at this point.

Once the plan-final is written and any such approval is obtained, commit the planning documents on the feature-fix branch (see Version control).

#### Do not proceed

The review agent believes that flaws are too significant or the approach or the feature or fix is incorrect or unsound. The review document serves as the tombstone for this process and the process stops.

#### Go back to planning

Start another planning iteration.

We can only do this twice. If after three reviews we still do not go ahead with implementation, a go back to planning decision is the same as do not proceed.

Control passes to a new planning agent with access to all prior documents.

## Implementation Loop

Max iterations 3 - if review doesn't pass the implementation after 3 iterations, stop.

### Implementation agent

The goal of the implementation agent is to implement the feature or fix, according to the plan. The implementation should be concise, robust, well tested, and, of course, correct.

If the implementation agent discovers flaws in the plan or in the specification that it can resolve, then it should resolve them, but it needs to write up what the flaw, the justification for the flaw, the solution selected, the justification for the solution selected, and it needs to outline alternative approaches or further work. All of these notes need to be reviewed and collated in the final review so that they can carry on into the next phase of work.

The implementation should not refer to planning or other documents from this skill in the code (these documents belong to this phase only, but code passes through many phases). If it helps the review agents, it can temporarily add these references - but these must be removed before the feature/fix is committed.

The implementation can refer to formal specification documents in the comments. But if it does, these should be listed at the top of the file that references them, and it should be clear from the reference which document is being referred to.

When an implementation iteration completes with a green build and green tests, commit it on the feature-fix branch before its review (see Version control) - a reviewed, green implementation must never live only in the working tree.

### Implementation review agent

A skeptical review agent reviews the implementation and writes up its findings. It has to make a decision:

#### Changes need to be made.

We loop back to an implementation agent to make required changes and repeat.

#### The implementation is sound

If the review agent is happy with the solution, this feature/fix implementation is complete. Findings and decision are written to disk.

## Final Review

A final review agent reviews all formal specifications, all plans, all planning reviews, all implementation, and all implementation reviews. It considers whether this feature/fix was the right thing to do, whether it was the right problem to solve in the first place. It considers the quality of the solution, and whether it is rigorously correct.

It then prepares a report of its findings, which is written to disk and presented to the user.

The most important part of the final review is a description of:
* Documents used as references by the process (source documents)
* Documents referenced within the code (as per implementation guidelines - an opportunity to clean this up).
* Divergence from spec (decisions and justifications)
* Divergence from plan (decisions and justifications)
* Any ommitted work
* Next steps

If the report is positive, commit the final-review document and any pre-commit cleanup on the feature-fix branch. Then, user-gated, squash the feature-fix branch into a single commit on the parent branch (see Version control). All documents generated during the process are included in the committed work.

