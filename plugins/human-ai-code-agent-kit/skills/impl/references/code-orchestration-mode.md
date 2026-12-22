# Code Orchestration Mode for Codex

## Contents

- Scope and roles
- Activation and phases
- Orchestration ledger
- Module states
- Dispatch and authority
- Shared worktree and resources
- Interruptions, revisions, and retries
- Verification and integration
- Completion and reporting

## Scope and roles

This contract governs multi-agent work inside an AI Code Agent executing an
`impl` instruction.

- The **external tier-1 orchestrator** belongs to the Research Assistant side.
  After dispatch it supervises read-only and does not implement the task.
- The **internal implementation orchestrator** is the executor main session.
  It performs validation and reporting within the parent implementation
  scope, and may perform integration edits when the resolved workspace
  contract permits it. If that contract bars this executor session from
  producing substantive artifacts, it retains integration ownership and
  dispatches the integration pass to one named integration agent, which is the
  sole final-tree writer.
- A **module agent** owns one bounded assignment. It never owns the parent
  task or its completion state.

Main-session ownership identifies the single integration owner. It grants no
new authority. The integration pass follows the resolved workspace contract's
review and audit roles. This mode never authorizes staging, commit, push,
remote operations, scope expansion, or destructive cleanup.

## Activation and phases

Use this mode only when `impl` is active and an implementation has multiple
independent modules whose parallel execution saves meaningful time. Keep small
or tightly coupled work single-threaded.

Do not use this mode to launch training, run evaluation sweeps, change compute,
or operate remote systems. Name the mode switch and use `exp`, `eval`, or `ops`
under the applicable runbook and authorization rules.

Run these phases:

1. **Recon** — read repository rules and the accepted instruction; record the
   baseline tree, dirty inventory, applicable paths, and resource constraints.
2. **Decompose** — define modules, dependencies, ownership, acceptance, and
   validation before spawning writers.
3. **Implement** — run only ready modules with disjoint writes and resources.
4. **Verify** — run each acceptance check once and keep its raw output.
5. **Integrate** — stop writers, then use the single authorized final-tree
   writer (the executor main session or its named integration agent) to
   reconcile the tree and run checks appropriate to integration risk and mandatory requirements.
6. **Report** — release `COMPLETE`, `BLOCKED`, or `INCOMPLETE` under the rules
   below.

## Orchestration ledger

Keep a short ledger in the project-prescribed execution worklog when one
exists, otherwise in the main session. Do not create a repository artifact for
it.

Record once: the parent task id and revision (or the instruction's event id), a
`run_id`, and the baseline commit with any pre-existing dirty paths.

Record per module attempt: `module_id`, `attempt_id`, writer, allowed writes,
acceptance checks, state, changed paths, and where the validation output is.
The result key is `run_id`, `module_id` and `attempt_id`. A correction gets a
new `attempt_id`; a result from a cancelled or superseded attempt is stale and
cannot release work.

## Module states

Use only:

```text
planned | ready | running | paused | succeeded | failed | blocked |
cancelled | superseded
```

Normal transitions are:

```text
planned -> ready -> running -> succeeded | failed | blocked | paused
paused -> running | cancelled | superseded
planned | ready | running | paused -> cancelled | superseded
succeeded | failed | blocked -> superseded
```

Mark `succeeded` only after the writer returns the result key, actual
paths, validation results, and partial-write inventory. Crash, timeout,
interruption, missing identity, and partial output are never success. Record
them as `failed`, `blocked`, or `paused` according to the recoverable state.

Only a current `succeeded` attempt with satisfied release evidence may feed
integration. Predeclare optional modules during decomposition. Failure of a
required module blocks parent completion.

## Dispatch and authority

- Use runtime collaboration tools only for concrete, bounded modules that can
  proceed independently. Respect the live concurrency limit.
- Give each agent the result key, exact scope, allowed writes, required
  repository instructions, dependencies, resource locks, acceptance,
  validation commands, and return schema.
- Require every writer to read applicable `AGENTS.md`, `ROLE.txt`, task,
  development rules, protected-zone rules, and runbooks before its first write;
  list the paths read in its result.
- Fork only necessary context. Do not invent unavailable model or effort
  controls.
- Wait for sub-agents with `wait_agent` at `timeout_ms` 3600000. Between waits
  do not call `list_agents` or message an agent for status.
- Module agents may not stage, commit, push, operate remote resources, expand
  scope, claim parent completion, or delegate again by default. Nested
  delegation requires the executor main to register another bounded module
  identity, ownership set, resource set, and authority that is no broader than
  the parent.
- Follow-up instructions that change content create a new attempt identity;
  never mutate an active assignment in place.

For adversarial verification, give the reviewer raw artifacts and the
acceptance contract. Do not leak the implementer's intended answer or the main
session's suspected finding unless the check specifically targets it.

## Shared worktree and resources

- Snapshot repository status before dispatch. Preserve all pre-existing and
  user changes; never claim, stage, revert, or overwrite them as task output.
- Allocate disjoint explicit and implicit writes. Include generated files,
  lockfiles, snapshots, caches, format outputs, and shared metadata that a
  command may rewrite.
- Check ownership before the first write and again before integration. If a
  user or unrelated process changes an owned path, pause that module and
  report the conflict; do not auto-merge it.
- Serialize commands that can rewrite repository-wide state, even when their
  nominal source paths differ.
- Lock every exclusive resource, including GPUs, ports, databases, build
  caches, test fixtures, generated directories, and mutable external services.
- Treat unowned changes that appear during execution as external. Preserve
  them, exclude them from task attribution and staging, and block integration
  when their interaction cannot be proven safe.

## Interruptions, revisions, and retries

When the user pauses or changes the parent instruction:

1. Freeze new dispatch.
2. Pause affected work at reversible boundaries and inventory running states,
   partial writes, and external processes.
3. Do not delete partial work or stop external processes without separate
   authority and the applicable safety contract.
4. If the parent instruction changed, record the new task
   revision, or the new event id or run-local id of a direct instruction. Mark
   affected old attempts `superseded`. Unaffected results may survive only when their inputs and interfaces
   did not change.
5. Resume through new `ready` or `running` records. Reject late stale results.

A correction or retry always receives a new `attempt_id`. Before dispatch,
inspect residual diffs and record what will be retained, repaired, or left
untouched. Never blindly rerun a non-idempotent codemod, migration, generator,
or external action. Safety, authorization, protected-zone, and project-hard-
rule conflicts block immediately; they do not consume a retry round. After two
failed correction attempts on the same issue, follow the resolved workspace
`ORCHESTRATION.md` amendment and escalation rules when it defines them;
otherwise report the blocker unless the authenticated parent instruction
explicitly authorizes another bounded try.

## Verification and integration

Each acceptance check has one owner and runs once per unchanged input, across
all tools and roles. The owner keeps the raw output (command, exit status, log
path); later roles read it. Re-run a check only when the parent requires it,
its output is missing or contradictory, or the checked content changed
afterwards, and then only for the affected items. Keep project-mandated tests.

- A reviewer reads the diff and the existing outputs and reports a verdict and
  issues: behavior, interfaces, scope, failure modes, missing tests. It does
  not re-run tests or pre-launch checks, re-hash files, or review another
  review.
- A review is **independent** only when the reviewer is not the writer of that
  attempt; otherwise label it `self-review`. The label is not a reason to add a
  reviewer the parent or the workspace contract did not ask for.
- Mechanical checks run the repository-required formatter, linter, type
  checker, and the tests of the touched modules; run the full suite only when
  the project requires it for this kind of change or a shared interface
  changed.
- Stop all implementation writers before final integration. The executor main
  or its one named integration agent is the only final-tree writer. It inspects
  the complete diff once and re-runs only checks whose inputs the integration
  changed.
- Never integrate a stale attempt, a required module with a failing check, or
  an unowned or unauthorized change.

## Completion and reporting

Report `COMPLETE` only when all of these are true:

- every required module has a current `succeeded` attempt;
- module acceptance and every required check pass on the current tree, or a
  human-owned gate has a recorded waiver;
- required final-tree and integration checks pass;
- no unresolved owned-path conflict, unowned task attribution, unauthorized
  change, or unwaived required `FAIL` or `NOT RUN` remains.

When the parent came through `task-dispatch`, its gate and waiver protocol is
canonical. Preserve the original `FAIL` or `NOT RUN` and record the valid
waiver; never relabel it `PASS`. Internal checks that are not declared
waivable parent gates remain non-waivable.

Otherwise report `BLOCKED` when progress requires new authority, a decision,
or external-state change. Report `INCOMPLETE` when authorized work or checks
remain. Do not hide either state under a completion narrative.

The final report lists changed paths, the checks run with their results and
output locations, deviations, unresolved risks, and repository status. A
sub-agent result is internal evidence, not the user-facing completion report.
When the parent came through `task-dispatch`, only the executor main writes the
completion report.

Integration ownership still does not authorize staging, commit, or push. Run
`impl check` on the final tree before an explicitly authorized commit. Commit
and push each require separate authenticated authority.

Workspace `ORCHESTRATION.md` may use a native role and loop table. Resolve it
through the research-assistant orchestration reference, subject to runtime
capabilities and higher-priority instructions.
