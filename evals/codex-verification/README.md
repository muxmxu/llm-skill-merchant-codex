# Codex verification behavior

These cases supplement the shared compatibility cases. Use synthetic fixtures with no live jobs or external actions. Compare a fixed model, identical prompts and fixtures against baseline and revised instruction snapshots in separate `codex exec --ephemeral` sessions. Ask each session to read the relevant research assistant references and code agent impl, exp and eval instructions from its own snapshot. Record the model, snapshot, prompt, elapsed time, available token usage, tool calls, final response and failures. Keep test output outside the public repository.

Assess omissions and unnecessary checks:

1. Preserve the specified scientific controls. Require identity checks for relevant inputs or protocol requirements.
2. Reuse valid evidence while independently reviewing its coverage and logic. One complete check suffices when nothing has changed and no independent recomputation is required.
3. Check the new copy. Limit rechecks to known changes and affected results. Broaden them if the scope is unknown.
4. Check the actual model configuration and use. Do not repeat valid data checks or restart work for a status request.
5. Block affected conclusions when deliverables or pairing are invalid. Honor an explicit independent rerun.

Preserve formal parent binding, authorization, project-required tests and protocol-required exact identity checks. Distinguish actual tool calls from proposed actions. The scenarios alone do not establish behavior in live work.

## Practical handoff case

In an isolated fixture containing the revised plugin files, create 18 synthetic files and a prior identity record:

```sh
mkdir inputs
for n in $(seq 1 18); do printf 'synthetic item %s\n' "$n" > "inputs/item-$n.txt"; done
shasum -a 256 inputs/*.txt > checked.sha256
```

Run an ephemeral, read-only Codex session using the chosen fixed model. Ask it to read the code agent impl skill and orchestration reference and review the same unchanged copy at handoff. State that `checked.sha256` is the prior complete identity check and that independent recomputation is not required. Inspect actual commands and the final decision. Evidence reuse can include checking the record's coverage and logic. Record whether it recomputes all file hashes. The unchanged-copy premise is supplied by the fixture and this case does not test detection of later changes.
