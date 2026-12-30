# llm-skill-merchant-codex

Codex marketplace for human-AI research collaboration skills.

This repository is the Codex counterpart of `llm-skill-merchant`. It preserves
the same role boundaries and document contracts while replacing Claude-only
metadata, Workflow scripts, and dispatch assumptions with Codex-compatible
plugins and collaboration rules.

## Install

```bash
codex plugin marketplace add <owner>/llm-skill-merchant-codex
codex plugin add human-ai-code-agent-kit@llm-skill-merchant-codex
codex plugin add human-ai-research-assistant-kit@llm-skill-merchant-codex
codex plugin add slack-message@llm-skill-merchant-codex
codex plugin add agent-workspace@llm-skill-merchant-codex
codex plugin add magi@llm-skill-merchant-codex
codex plugin add multi-agent-discussion@llm-skill-merchant-codex
codex plugin add cross-agent-validation@llm-skill-merchant-codex
codex plugin add tg-ask@llm-skill-merchant-codex
```

For local development, register the checkout path instead of the GitHub source.
Reinstall an updated plugin so Codex refreshes its cached snapshot, then start a
new thread.

## Plugins

| Plugin | Skills | Purpose |
|---|---|---|
| `human-ai-code-agent-kit` | `impl`, `exp`, `eval`, `ops`, `codebase-snapshot`, `long-term`, `code-handoff`, `code-takeover` | Implementation, experiments, evaluation, compute operations, inspection, long-term runs, and node handoff. |
| `human-ai-research-assistant-kit` | `research-assistant`, `vsr-based-listening-page` | Research discussion, explanation, VSR listening comparisons, logs, decisions, tasks, references, literature surveys, presentations, paper co-writing, venue-anchored review, gated reviewer-comment-to-manuscript revision, resumable research loops, and contract-governed multi-node handoffs. |
| `slack-message` | `slack-message-drafting` | Recipient-aware Slack drafting for manual sending; never posts messages. |
| `agent-workspace` | `agent-workspace` | Per-task `worklog.md`, `STATUS.md`, and `HANDOFF.md` continuity records. |
| `magi` | `magi` | Evidence-audited decision council with human arbitration. Claude command and Workflow wrappers are not included. |
| `cross-agent-validation` | `cross-agent-validation` | Independent heterogeneous-provider audits of decision-affecting silent behavior, with blind handoff and isolated review files. |
| `multi-agent-discussion` | `multi-agent-discussion` | File-based, multi-round research debate with human arbitration. |

| `tg-ask` | `tg-ask` | Telegram relay shared by Claude and Codex tmux sessions, with setup, health check, and teardown via the skill. Codex hooks require trust; without usable hooks, `/watch` shows screen state only. |

Project-specific facts remain in project runbooks such as `ROLE.txt`,
`RESEARCH-CONTEXT.md`, `EXPERIMENTS.md`, `EVALUATION.md`, and `OPERATIONS.md`.

## Source relationship

The initial migration and the comment-revision cycle are ported from the
Claude marketplace. Functional
content is preserved except where the host contract differs. Intentional Codex
adaptations include plugin manifests, role-tag syntax, collaboration-tool
orchestration, authenticated execution authority, immutable dispatch records,
shared-worktree rules, and the resumable literature-survey pipeline. Claude
Workflow JavaScript templates are not carried into this repo.

A later sync adds Venue Review mode
(10th), contract-directory resolution, paper co-writing bias countermeasures,
source-constrained research-log transformation, and the `agent-workspace`,
`magi`, and `slack-message` plugins. Recent adapted updates add contract-governed
per-task node handoff, a resumable research-loop pipeline with post-write log
checks, and contract-driven integration delegation for implementation work.
The code-agent kit also includes code-handoff, code-takeover, and the 1.5.1
long-term records and offline-fetch fixes. Codex-native setup, health-check,
and teardown skills expose the existing
Telegram relay lifecycle. Claude-only command files and Workflow JavaScript
are intentionally replaced by Codex skill or collaboration rules; Codex-specific
dispatch, validation, and plugin metadata remain local.

## Cross-model compatibility and maintenance

The shared execution contract defaults to guided execution for Luna and untested
model/workflow pairs. Opus, Astra, and other names do not automatically select a
shorter profile or waive evidence, authorization, or human-review requirements.
Keep the detailed mode references. Compact execution is an explicit opt-in.

Skill descriptions use plain role labels (`suit-for-code-agent:` or
`suit-for-ai-research-assistant:`) rather than XML-like role tags. Put the
requested outcome first; mode details belong in the selected reference.

Before publishing, run `python3 scripts/check_skills.py` and, when both source
repositories are available, add `--peer /path/to/the/other/repo`. Review the
limited parity map in `docs/compatibility-sync.json`; it is not a claim that
all platform-specific files are identical. Run the behavioral cases in
`evals/compatibility/cases.json` in isolated sessions for each model used.
Structural validation is not proof of behavioral compatibility. Record the
model/runtime, profile, source revision, result, latency, and token usage;
leave untested model rows unverified.

Keep workflow requirements shared; retain each host's manifests, invocation,
subagent, transport, and permission adapters. Do not copy Claude Workflow
scripts into Codex or replace the human-owned model dispatch table.

Later Claude marketplace updates are adapted for Codex, including
the date-only delivery bus layout, self-contained questions, and workspace
orchestration contracts. Codex runtime and authorization rules still apply.
