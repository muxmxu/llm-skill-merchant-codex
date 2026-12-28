# Metric definition check

Check whether a reader following the manuscript would compute the reported
quantity. Keep the three stages read-only. Return findings in the current
audit or conversation.

## 1. Extract the claims

Read the active manuscript sources, following includes and ignoring comments.
Cover tables, figures, prose statistics and human ratings. Assign one ID per
definition, separating variants, baselines and floors computed differently.
For each ID keep two parts separate.

- **Trace input** — printed name, locator and three to six printed values
  (all if fewer) with their rows and conditions.
- **Definition** — exact defining sentences, captions, footnotes and the
  meanings of signal names, symbols and macros with file and line. Record
  missing definitions explicitly.

If no results were found, check the source selection before proceeding.

## 2. Trace the values without the definitions

When delegation is available and authorized, use a fresh read-only Codex
reader with no inherited conversation (`fork_turns="none"`). Give it only
the trace inputs, the instructions in this section and the allowed evidence
locations. Exclude the manuscript, drafts, reviews, rebuttals, slides, notes
and commit messages. A reader already exposed to the definitions cannot
perform the blind trace. If isolation is unavailable, report that limitation
and label any same-context findings as self-review. Leave the independent
check open.

For each ID, trace the printed values to a result file and field, the code
that wrote it, the computation and the call site supplying its inputs.
Follow the inputs back to model output or recording. Use only code, resolved
run configurations, results and test materials. Return the field, rounding
agreement, function and call-site locations (`path:line`), facts and gaps.

- Identify formula and variant, estimate and reference separately, all
  processing (including vocoding, phase source, resampling, masking and
  normalization), alignment or permutation, aggregation and denominator,
  split, condition, unit and direction.
- For human ratings, inspect the actual test page and stimuli. Identify what
  listeners saw and heard, displayed reference, scale, exclusions and how
  scores were combined.

## 3. Compare by ID

Compare each facet with the extracted definition. Check whether the magnitude
is plausible under a literal reading. Inspect cited code for unclear or
conflicting evidence. Give one verdict per ID.

- **mismatch** — the wording computes a different quantity, the field is for
  another quantity or the values disagree after rounding.
- **untraceable** — missing trace, field, code location or other evidence
  prevents a verdict. Preserve any independently established mismatch.
- **incomplete** — no false statement, but an undefined signal or omitted
  detail could lead to a materially different result.
- **match** — the stated definition agrees with the trace and every named
  signal is defined.

Return a compact table with ID, metric, verdict, definition location, code,
inputs and result field. For each issue, give the evidence and the content
that needs correction. Account for every result row, prose statistic and
rating, including those outside the sampled values. A missing ID, missing
verdict, `mismatch` or `untraceable` prevents a pass. Refer `incomplete` to the
author to decide whether the detail merits space.
