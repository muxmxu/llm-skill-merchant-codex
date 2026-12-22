# Task Writing

## Contents

- Purpose and triggers
- Required inputs and collection
- Output and filename rules
- Task template
- Rules

## Purpose

Write strict implementation-agent tasks. This mode creates an executable task artifact for a code agent.

The task format is fixed. Required fields are required. Do not produce a final task when required fields are missing.

## Trigger Examples

Use this mode when the user says or implies:

- write a task
- create a task for code agent
- assign this to code agent
- task for implementing / debugging / inspecting / refactoring
- turn this decision into an implementation task

## Required Inputs

Collect these before producing the final task:

| Field | Required | Notes |
|---|---|---|
| Task objective | yes | one sentence: what the agent must achieve |
| Task id and revision | yes | stable id plus positive monotonic revision |
| Stage | yes | user/project-defined stage, or `n/a` |
| Parent authority | yes | kind and exact path or event; research chain for research changes, authenticated `human_instruction` for non-research-changing maintenance/read-only/operations work |
| Reference files | yes | files the agent must read, priority order |
| In-scope items | yes | concrete bullets |
| Out-of-scope items | yes | concrete bullets |
| Deliverables | yes | exact output paths and content requirements |
| Procedure steps | yes | ordered atomic steps |
| Acceptance criteria | yes | observable outcomes of the work |

Optional but preferred:

- codebase files to inspect,
- checkpoints or artifacts,
- hard constraints,
- open questions or assumptions.

## Collection Strategy

Before writing, verify these if not already explicit:

1. Primary parent authority: progress/decision or authenticated human instruction.
2. Reference priority order.
3. Scope boundary.
4. Deliverable paths.

If the user says to infer from context, infer a proposed task plan and ask for confirmation before producing the final task. The confirmation step should be compact.

## Output Language

Write the task artifact in English by default, because the target reader is a code agent.

## Filename Rule

Do not use a fixed `tasks.md` filename unless the user requests it.

Suggest:

`Filename: task-<short_snake_case_title>.md`

If the user provides a project path, preserve it. On a delivery bus the layout is fixed: one directory per date, no topic suffix, and task numbers continue across that date directory:

`Filename: progress/<YYYY-M-D>/tasks/<NN>-<topic>.md`

## Task Template

Use this exact structure:

```markdown
# Task: <Short imperative title>

## Metadata
- task_id: `YYYY-MM-DD_<snake_case_title>`
- revision: `1`
- stage: `<Stage I | Stage II | Stage III | project-defined stage | n/a>`
- status: `active`
- owner: `code_agent`
- parent_authority_kind: `<log | progress | decision | human_instruction>`
- parent_authority_ref: `<exact path | authenticated-event-id>`
- supersedes: `<task_id@revision | none>`

## Objective
<One sentence. What the agent must achieve, not how.>

## Context
<2-5 sentences of relevant background. Link the parent authority or references. Do not re-explain material that the agent can read from linked refs.>

## Scope
**In scope**
- <concrete bullet>

**Out of scope**
- <concrete bullet>

## Inputs
Files the agent must read (priority order, strongest first):

1. `<path/to/ref.md>` — <one-line why>
2. `<path/to/ref.md>` — <one-line why>

Files the agent must inspect (codebase):
- `<source/.../file.py>`

Checkpoints / artifacts:
- `<path/to/artifact>` — <purpose>

## Deliverables
Exact paths and contents the agent must produce:

- `<path/to/output.md>` — <required sections or content>
- `<path/to/output.json>` — <schema hint>
- `<path/to/script.py>` — <purpose and reproducibility requirement>

## Procedure
Ordered steps of the work itself. State a check only where its failure blocks the next step.

1. **<Step name>** — <what to do, what to output>
2. **<Step name>** — <what to do, what to output>
3. **<Step name>** — <what to do, what to output>

## Acceptance Criteria
Observable outcomes of the work. Each item can be judged from the result files or the report.

- [ ] <condition 1>
- [ ] <condition 2>
- [ ] <condition 3>

## Constraints
- <hard constraint>

## Open Questions / Assumptions
- Assumption: <what the agent may take as given>
- Question: <what the agent must answer in deliverables>
```

## Rules

Write the task around the result: what to produce and how the result is judged. Leave the method to the executor unless the human fixed it or it changes the meaning of the result. Give configuration, sample counts, folds or seeds when the result depends on them.

1. Do not invent scope. If out-of-scope items are missing, ask.
2. Inputs priority order matters. If priority is unclear, infer a proposed order and ask for confirmation before finalizing.
3. Deliverables are exact paths: result files, the scripts that reproduce them, and one report. Do not list proof files (checksum lists, pre-flight or review transcripts, receipts). Large artifacts that stay on the execution host are named in the report with path and size.
4. Acceptance criteria are observable outcomes: a run completed the stated epochs, a metrics file holds the stated fields, a comparison covers the stated cells, a named test suite passes. At most one criterion covers repository and delivery hygiene. No criterion has the form "X is verified / reviewed / hashed / evidenced".
5. A check is a procedure step, stated once with its consequence (`compare A with B before use; mismatch -> blocked`), and only where its failure changes what the executor does next.
6. Use `status: active` on creation. It is immutable task metadata, not runtime state.
7. Digests: compute one only after a file is copied across hosts or disks, before the first use of an existing experiment input the task names for reuse, or when the human asks. Identify Git-tracked content by its commit. No acceptance criterion requires an unchanged hash or byte-identical content.
8. Independent review: at most one read-only step per task, named with what it reads, and only when the human asked for it or a wrong result would be costly to discover later (a long run on changed model code, a number to be published). Do not ask for a review of inputs or of check scripts, a second review, a reviewer-identity record, or a post-delivery receipt.
9. Name the parent authority by kind and exact path or event. Research-direction, evaluation-meaning, or claim changes require the current Log → Progress/Decision → Task chain, even when the action is operational. Only non-research-changing maintenance, read-only investigation, and operations may cite an authenticated `human_instruction` directly; do not fabricate a research log.
10. Exact implementation details, formulas, interface behavior, or wording may be prescribed when the human wants that design followed; otherwise state goals and constraints.
11. Do not hide human-mandated constraints as suggestions. Mark them as constraints or acceptance criteria.
12. No extra commentary inside the markdown artifact.
13. Keep the task dispatch-agnostic: no transport, acknowledgement, watcher or gate definitions in the body. After dispatch the approved body and metadata stay unchanged; where the workspace's reception contract says so, the executor appends acknowledgement and completion sections below them.
14. For a long job, the procedure first runs every later automatic stage once, through the same script, on an existing checkpoint (or one from a minimal training run) and a few samples. Name any stage that gates the next one. A failed stage that is not a gate does not hold back a later GPU stage that does not use its output.
