---
name: conversations-kanban
description: Generate a Markdown Kanban board of all non-archived Antigravity conversations grouped by project across five statuses (Research and Q&A, Planning, Implementing, Code Review, Done/Unarchived), with clickable conversation:// links. Use when the user asks for a Kanban board, status overview, or project-grouped summary of active/non-archived conversations, or invokes /conversations-kanban.
---

# Conversations Kanban Board

Generate a Markdown Kanban board showing the status of every non-archived
conversation in Antigravity, grouped by project.

## Target Prompt

When this skill is invoked, execute the following objective:

> Generate a Markdown Kanban board where we can see the status of each
> non-archived conversation in Antigravity grouped by project.
>
> Use these statuses:
> - `Research and Q&A`
> - `Planning`
> - `Implementing`
> - `Code Review`
> - `Done/Unarchived`
>
> Each conversation card will include a link to open that conversation.

## Procedure

### 1. Fetch All Non-Archived Conversations

Query `ConversationService/ListConversations` over HTTP+JSON using
`ANTIGRAVITY_LS_ADDRESS` and `ANTIGRAVITY_CSRF_TOKEN`:

- Endpoint: `http://$ANTIGRAVITY_LS_ADDRESS/product.v1.ConversationService/ListConversations`
- Headers:
  - `Content-Type: application/json`
  - `Connect-Protocol-Version: 1`
  - `x-antigravity-csrf-token: $ANTIGRAVITY_CSRF_TOKEN`
- Body: `{"pageSize": 100, "includeArchived": false}`
- Paginate using `nextPageToken` until all non-archived conversations are
  collected.

If the terminal sandbox blocks localhost HTTP requests, rerun only that request
outside the sandbox.

### 2. Resolve Project Names and Classify Each Conversation

Group conversations by `metadata.projectId` (keeping `"outside-of-project"` as
its own group). To resolve human-readable project names for UUID `projectId`
values and accurately classify each conversation:

1. Check `annotations.title`, `state.summary`, `state.runState`, and
   `state.updateTime` from `ListConversations`.
2. Inspect each conversation's brain directory
   (`<appDataDir>/brain/<conversation-id>/`) for artifacts such as
   `implementation_plan.md`, `task.md`, `walkthrough.md`, or code-review
   artifacts, as well as workspace/project clues.
3. Assign each conversation to exactly one of the five required statuses:
   - **Research and Q&A**: Exploration, questions, architecture discussions, or
     investigations with no implementation plan or code changes.
   - **Planning**: Has an `implementation_plan.md`, `/plan` prompt, or design
     specification, with implementation not yet started or completed.
   - **Implementing**: Active or partial implementation, bugfixing, builds,
     `RUN_STATE_RUNNING`, or `task.md` with incomplete items and no final
     walkthrough.
   - **Code Review**: Performing or awaiting a `/code-review`, PR review, or
     diff review.
   - **Done/Unarchived**: Completed work (e.g., `walkthrough.md` present,
     changes pushed, or task finished) that has not yet been archived.

### 3. Generate the Markdown Kanban Board

Write the Kanban board as a user-facing Markdown artifact (e.g.,
`antigravity-kanban-board.md` in the conversation's artifact directory) and
point the user to it in your response:

- Include a summary table with counts per status and total non-archived
  conversations across projects.
- Render a project-grouped Kanban table with columns:
  `Project` | `Research and Q&A` | `Planning` | `Implementing` | `Code Review` | `Done/Unarchived`
- Format every conversation card with a clickable Antigravity link:
  `[<Title>](conversation://<conversation-id>)`
  alongside its last update date (`YYYY-MM-DD`) and any concise status cues
  (e.g., `Running` if `RUN_STATE_RUNNING`).
- Sort projects by most recent conversation activity (descending).
