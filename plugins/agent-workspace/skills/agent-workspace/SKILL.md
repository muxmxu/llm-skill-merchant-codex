---
name: agent-workspace
description: "Maintain worklog.md, STATUS.md, and HANDOFF.md for resumable or delegated work. Use when continuing a tracked task, preparing a handoff, or preserving work across sessions. Ordinary conversation and short self-contained tasks need no new directory."
---

# agent-workspace — per-task self-tracking

Work leaves two kinds of trace. One is the change to the project itself:
code, papers, notes, experiment artifacts. The other is the record *of* the
work — what the human decided, what was tried and abandoned, where the task
stands, what the next session has to know before it can act. This skill
governs the second kind. Nothing here is a deliverable to the project; all of
it exists so the work survives a context reset.

Its readers are never the current conversation. They are the next session
after compaction, a different agent picking the task up, and the human coming
back to it days later. Write for them.

Both sides of the three-party model keep these records, in the same shape: an
AI research assistant and a code / implementation agent alike.

## Applicability

Use an existing task directory when continuing that task. Create a new one for
work expected to span sessions, a formal delegated execution, an explicit
handoff/record request, or a project requirement. Short self-contained tasks
and ordinary discussion create no directory solely because tools are used.
The write triggers below apply after this applicability check. Preserve the
existing three-file convention and user-decision history for tracked work.
Do not modify .gitignore merely to activate this skill; follow the project's
existing scratch policy, or report the missing policy before persisting records.

## The directory

```
agent_workspace/{YYYY-M-D}-{topic}/
├── worklog.md    key decisions and failures
├── STATUS.md     where the current task stands
└── HANDOFF.md    optional pointers + minimum context for whoever takes over
```

`{topic}` is a short kebab-case slug for the work, not for one session's
slice of it. `{YYYY-M-D}` is the day the *work* started, not today.

**Pick one date form and never mix.** A workspace that writes `2026-8-5`
must not also produce `2026-08-05`; the two spellings of the same day create
two directories for one topic, and each session afterwards updates whichever
one it happens to find. When the workspace's existing directories disagree,
ask the human which form is canonical rather than adding a third.

### Continue or create

- **Continuing existing work** → stay in that work's directory and keep
  its required files current. **A new session is not a reason to create a
  new directory.** Neither is a new day, a new sub-goal, or a handoff.
  Where the workspace's node contract assigns each task directory to one
  node, continue a directory only on the node that owns it.
- **A genuinely new topic** → new directory, dated the day it starts.
- **Cannot tell which** → ask the human. Do not guess: guessing wrong splits
  one work's history across two directories, and the split is not visible to
  the session that comes after.

Before creating anything, list the existing directories and read the
`STATUS.md` of any that plausibly covers the request.

## The three files

Their jobs do not overlap. Content that belongs in one of them is wrong in
the other two.

| File | Job | Must contain | Must not contain |
|---|---|---|---|
| `worklog.md` | Key decisions and failures worth avoiding. | Decision, author, scope, conditions, changes or revocation; failed paths worth avoiding | Routine progress, raw dialogue, or invented rulings |
| `STATUS.md` | The state of the current task. A zero-context recovery anchor: after reading it, a fresh session knows which step this is at and what to do next. | Current step, what is done, what is next, what is blocked | A second worklog; narrative history; anything a reader does not need in order to act now |
| `HANDOFF.md` | The handoff to whoever takes over. | File pointers, minimum context that is not in the other two, and what is waiting on the human | Restatement of `worklog.md` or `STATUS.md` — point at them |

Keep task records in the same directory. When handing off, update stale information; create or update `HANDOFF.md` only when needed.

## When to write

- At task start, create `STATUS.md` with current state and next action. Check the workspace scratch and ownership rules. Create the worklog as a header-only file until an entry is warranted. Create a `HANDOFF.md` skeleton if the workspace requires three files; fill it only when needed.
- Record key decisions and changes or revocations, with author and conditions; record failed paths worth avoiding. Update `STATUS.md` incrementally when state changes. Routine progress and handoffs need no worklog entry.
- Before handoff or compaction, update stale state. Use `HANDOFF.md` only when extra pointers or context are needed. For ordinary conversation without a task, create nothing.

## Writing each file

### `worklog.md`

Reverse-chronological, with newest entries directly below the title. Keep each entry brief and preserve existing history. Record key decisions, their authors, scope, conditions, changes or revocation, and failures worth avoiding. Distinguish observation from inference; do not invent human decisions or copy raw dialogue. Refer to supporting task artifacts and evidence rather than duplicating them. One owner records each decision or failure; agents return results by reference without repetitive reports. Do not put private session pointers or excerpts in task files.

Recover from `STATUS.md`, optional `HANDOFF.md`, and relevant named worklog entries. Look up original messages only when needed; do not routinely read full history.

When the private journal is configured, prefer its checkpoint for a warranted decision or failure, including the first entry in a header-only worklog. Otherwise, for an existing worklog, run `python3 <skill-dir>/scripts/insert_worklog.py <task-dir>`
with one `##` event on stdin. It preserves existing history,
refuses conflicting headings and treats an identical retry as a no-op. For unsupported or ambiguous formats, use a targeted edit with existing tools. This helper grants no write authority.

### Optional private journal

When configured, explicitly bind the current session to the owned task at start or resume, even if no checkpoint is needed. A session belongs to one task; never guess a session by recency. Use local search only when needed to recover evidence. The journal does not replace `STATUS.md`, decisions, or authorizations. See [journal interface](references/journal.md) for commands, retention and privacy limits. Without it, continue the existing workflow.

### `STATUS.md`

Hand this file alone to a session with no other context. It must identify the
current step and the next action.

- Maintain a **last-updated** line within the first five lines.
- A **next step** section is mandatory and is a numbered list.
- **Edit only what changed.** Keep current state and pointers here; record only warranted decisions and failures in `worklog.md`.
- Keep it readable in one or two screens.

### `HANDOFF.md`

- Give the reading order: `STATUS.md` first, then named worklog entries only when needed.
- Include only context not recoverable from those files.
- Name what is waiting on the human, or say "nothing".
- Use pointers, not copies.

## Anti-patterns

- Updating one of the three and leaving the others stale.
- Restating `worklog.md` in `HANDOFF.md`.
- Letting `STATUS.md` become a second worklog.
- Creating two directories for one topic because of a new session or date.
- Reconstructing the whole worklog from memory at the end.
- Removing a failed route once the work succeeds.

## Workspace adaptation

- Follow an existing batch or directory convention while keeping the three
  files distinct.
- If the workspace's node contract assigns task directories to nodes, only
  the owning node writes a directory. The owner record is maintained by the
  tool the contract names and is never edited by hand.
- `agent_workspace/` is ignored by the host repository by default. If it is
  not listed in `.gitignore`, follow the existing scratch policy or report the gap; do not add it automatically.
- The directory may be its own repository when the human wants its history
  kept; such commits are separate from the host repository.
- Write in the workspace's working language. Existing directories are the
  style authority, not the templates.

Skeletons for the three files are in `assets/`. Fill them from the actual
work; do not ship placeholder text.
