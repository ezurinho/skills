---
name: general-coding
description: Design, implement, refactor, or review production code with an emphasis on object-oriented design. Use for modeling responsibilities and collaborations, shaping public interfaces, and delivering changes in small, locally verified steps.
---

# General Coding

## Overview

Design workflows as collaborations between small objects with clear responsibilities. Deliver the design in small, testable changes: decide how to verify the behavior first, check material assumptions, and simplify the code after it works.

## Rules

- Avoid large changes.
- Make sure changes are atomic.
- Avoid changes longer than 250 LOC. Break the task into subtasks first when needed.
- Before working on the task, figure out how you are going to test it.
- Do not guess at performance bottlenecks. Only optimize after proving where time is spent.
- Measure before tuning for speed, and only optimize when one part clearly dominates.
- Prefer simple algorithms until measurement shows input size or workload justifies something fancier.
- Prefer simple algorithms and simple data structures because they are usually less buggy and easier to implement.
- Let data shape the design. Choose and organize data structures well so the code stays obvious.
- Before implementing, make sure the code is in good form to build on. Refactor first if that helps implement the task.
- Prefer local verification such as a CLI scaffold, unit tests, or functional tests.
- Test locally. Do not expect the user to test it for you.
- Ask the user about assumptions unless you are absolutely sure.
- Avoid type annotations unless they are clearly necessary for a boundary, tool, or correctness constraint.
- When the code is working, thoroughly review the change and look for ways to reduce complexity.

## Design Workflows as Collaborations

Think of a workflow as a play: the top-level code sets the stage by assembling the actors and giving them what they need. The scenario unfolds as they send each other messages. Give each object one clear responsibility and a narrow public interface.

- Name methods for what callers want done, so the workflow reads as a sequence of meaningful actions.
- Extract an object when it owns distinct behavior. Use a method when you only need to name a step. When cases differ only in inputs or settings, use one configurable object.
- Keep decisions about the order of steps and the overall outcome in the code that coordinates the workflow. Let each collaborator own the details of its work.
- Pass dependencies and varying inputs explicitly. Test behavior through public interfaces.

## Shape the Actors

- Start with concrete objects and prefer composition over inheritance. Depend on the messages a role answers rather than its concrete class or internal state.
- Ask collaborators to do their work instead of pulling out their state and interpreting it elsewhere. When behavior varies by role, let different objects answer the same message rather than branching on their type in the caller.
- Keep constructors limited to assembly. Introduce a factory only when object selection or assembly varies.
- Never return `None` or `nil` as a domain value. When an object may be absent, use an explicitly named null object that answers the same public messages. Ask before making an exception to this rule.
- In Python, start with plain classes, inject collaborators through `__init__`, and reserve dataclasses for data-heavy, behavior-light objects. In Ruby, start with plain Ruby objects, prefer keyword arguments for construction, and avoid callbacks or metaprogramming until needed.

The object design guidance draws on [Sandi Metz's talk](https://youtu.be/XXi_FBrZQiU?si=BsBtpH4HQOtiDjS5).

## Document Non-Trivial Workflows

When a file implements or coordinates a workflow whose interactions are hard to follow from the code alone, add a UML sequence diagram in a comment at the top of the file. Start at the workflow's entry point. Label each actor by its role, using names readers can map back to the code. Show who sends each message, who receives it, and in what order.

Include branches or failure paths when they change which actors participate or how the workflow ends. Leave out routine implementation details. Update the diagram when the interactions change.

## Naming

- Name classes by responsibility or stable domain role, not storage shape, framework detail, or vague status words.
- Name variables after the concrete domain thing they represent; if a name needs comments to explain an encoding, redesign the data shape.
- Name roles from the caller's point of view: either the message the collaborator must answer or the purpose it serves in the conversation.
- Prefer specific role names like `Preparer`, `Wheel`, `Parts`, or purpose names like `ForPaying`; be suspicious of `Manager`, `Helper`, `Processor`, `Service`, `Handler`, `data`, `info`, and `value`.
- For boundary interfaces such as ports, name them by purpose using a `ForX` pattern when it fits; let adapters append the technology detail later.
- During review and refactoring, treat naming as design work: if a name is generic, it is probably hiding an unclear responsibility.

## Workflow

1. Figure out the test strategy before editing code.
2. Check whether the task has a performance angle; if so, decide how to measure it before changing code.
3. Split the task into smaller steps if the full change would be large.
4. Refactor the current code first if that gives you a better place to implement the task.
5. Make the smallest complete change.
6. Run the relevant local test, scaffold, or functional flow.
7. Review the finished code and simplify it, including replacing unnecessary cleverness with simpler data structures or logic.

## Expected Output

- State the test plan before implementation.
- State the subtask split if the change should be broken down.
- State any assumptions that need user confirmation.
- When proposing an object design, name each actor's responsibility and public messages, and describe who sends which message to whom. Plan tests around incoming queries, incoming commands, and outgoing commands.
- Implement the smallest complete step.
- Report what you ran locally.
- Report any measurement approach used for performance-sensitive work.
- Report any simplifications made after the code was working.
