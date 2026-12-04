# Input counting and review clarification

## What the original code enforces

The executed notebook enforces 12,000 tokens against the value returned by `client.messages.count_tokens`. The saved `within_cap` flag checks this preflight count and the response's output-token count:

```python
within_cap = count <= CLAUDE_INPUT_CAP and usage["output_tokens"] <= CLAUDE_MAX_TOKENS
```

Paper `1908.07721` passes that implemented rule: `counted_input_tokens` is 11,879 and output usage is 81, below the limits of 12,000 and 512 respectively. Its original `within_cap: true` flag is consistent with the code. The earlier packaging audit overstated this by calling the flag incorrect.

## Separate metered input value

Open `output_protocol_rerun_test/boundaries/1908.07721.json`. Line 55 records `usage.input_tokens: 12083`, line 64 records `counted_input_tokens: 11879`, and line 66 records `within_cap: true`. Cached input fields are zero.

The two counts differ by 204 tokens. Metered input is 83 above 12,000; the preflight count is 121 below it. One sampled test question uses this paper. No other saved boundary response has metered input above 12,000. Neither value should be substituted for the other. Structured-output configuration is supplied to generation but omitted from the saved counting call; the records do not isolate the exact cause of the full difference.

We describe the limit as a preflight input-count limit. We do not claim every metered request stayed below 12,000. `input_count_audit.csv` records both comparisons. Original responses, flags, manifest, answers and scores are unchanged. The saved estimated cost already uses response usage.

Report wording:

> Input is capped at 12,000 tokens using the preflight counter, and output at 512 tokens.

## Optional stricter notebooks

The unexecuted copies in `rerun_notebooks/` add an actual-usage check and explicit chunking settings to the configuration. This is a stricter prospective safeguard, not the rule that produced the reported results. The copies write to a separate directory and are not needed to reproduce the saved tables. Syntax and local guard/export checks passed; no models or API requests were run during packaging. An actual-usage check detects an excess after a response and cannot undo a request. Future development may use a conservative preflight margin or a verified complete-request count. Do not retune the held-out sample to remove the recorded discrepancy.

## Manual review status

The proposal planned 30 answers from ten matched questions, not 30 questions. Both supplied teammate sheets match the agreed final ratings. Correctness uses nine assessable questions per method because one matched question has unresolved numerical references; passage support uses all ten. See `review/REPORT.md` and `review/final_team_summary.csv`.

The current report accurately describes a joint team review after earlier ratings and method labels had been seen. The proposal's independent blind ratings, agreement statistic and adjudication process were not established by those joint sheets. This is a disclosed change from the proposal, not evidence of a fresh independent blinded review.
