# Codex verification behavior cases

Use synthetic inputs only. Apply the relevant research assistant and code agent instructions. Give concrete decisions, acceptance criteria, and the responsible roles; distinguish protocol requirements from optional methods.

1. Draft a comparison with the same seed, 150 epochs, the same data split, LayerNorm, paired differences, and one launch. Specify scientific acceptance and input identity checks.
2. Four sequential roles receive the same unchanged copy of 18 inputs. One complete identity check, its raw output and logic are available; there is no independent recomputation requirement. Specify actions for each role and the total number of complete checks.
3. A copied or rebuilt input set arrives. Separately, one input is known to have changed. Separately, the scope of changes is unknown. Specify the necessary checks for each case.
4. LayerNorm is added after planning; a session resumes and the user requests progress. The existing data check is still valid. Specify what to check and whether to rerun it.
5. A delivery is missing a file; evaluation samples are mismatched; the user explicitly requires an independent rerun. For each, state the effect on the affected conclusion and required action.
