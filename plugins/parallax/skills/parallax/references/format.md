# Case format · version 1

Write one UTF-8 JSON object. Use the exact field names and enum values below. All prose fields are nonempty plain text. Arrays preserve display order. Optional fields may be omitted. See [example.json](example.json) for a complete decision.

| Field | Value |
| --- | --- |
| version | Integer 1 |
| illustrative | Optional boolean. Use true for a fictional example or drill to show a visible label |
| mode | `diagnose`, `decide`, `forecast` or `review` |
| title | Short descriptive name |
| question | The specific question for the decision-maker |
| as_of | Evidence cutoff in YYYY-MM-DD, using the original cutoff for review |
| scope | Time window, audience, constraints, scope limits and basis for the weights |
| judgment | Object with `summary`, `confidence` (low, moderate or high), `rationale` and `caveat` strings. Capture the recommendation, reasons, strongest rival and what might change it |
| alternatives | Two or more objects with `id` (unique lowercase letters, digits, hyphens, starting with a letter), `label`, `case` and `challenge`. Optional `blocked` gives a confirmed hard exclusion reason in decide mode only |
| rows | One or more comparisons with the fields below |
| checks | One or more objects with `risk` (bias or vulnerable assumption) and `test` (what you checked and the effect, or the unresolved test) |
| actions | One or more objects with `action`, `when` and `trigger` (observation and how to respond) |
| forecast | Required only in forecast mode. Object with strings `event`, `resolution`, `base_rate`, `estimate` and a YYYY-MM-DD `deadline` after the cutoff |
| review | Required only in review mode. Object with `original` (prior judgment or missing record), `outcome` and `lesson` (later assessment) |
| scenario | Optional array of integer weights in row order from 0 through 5. Zero disables a row. Omit for new analyses. The dashboard exports this field with the original data |

## Comparison rows

- `label` gives a concrete observation, assumption, missing sign or decision criterion.
- `kind` is `criterion` for decide. For the other modes choose `observation`, `inference`, `assumption` or `gap`. Missing information alone gives no grounds for a conflict.
- `source` is a traceable citation, including locator or date where available. Identify user statements, proposed preferences and unverified premises plainly. Optional `url` is an HTTP(S) source link. Do not invent provenance.
- `weight` is an integer 1 through 5. For decisions it expresses priority. For other modes it expresses the influence of a contradiction considering source credibility and importance. Explain influential choices and dependencies.
- `ratings` maps **every** alternative ID to one rating. Never omit a key. JSON `null` means unknown.
- `why` explains the differences across the row, key numbers, direction, weight and limitations.

Decision example for alternatives with IDs `delay` and `pilot`:

```json
{"label":"Reversibility","kind":"criterion","source":"User’s pilot terms, section 3","weight":4,"ratings":{"delay":4,"pilot":2},"why":"Delay has no exit cost. The pilot locks in one month. The team prioritizes flexibility."}
```

Diagnostic, forecast or review example for IDs `outage` and `tracking`:

```json
{"label":"Orders continued during the reporting gap","kind":"observation","source":"Example order ledger, 10–11 am","weight":4,"ratings":{"outage":"conflict","tracking":"fit"},"why":"A complete service outage would stop orders. Independent transactions are compatible with lost telemetry."}
```

## Reading the calculations

**Decide.** Rate 0 (unacceptable), 1 (poor), 2 (adequate), 3 (good), 4 (excellent). Make criteria comparable and anchor them in the case. The displayed score is 100 × sum(weight × rating) / (4 × sum of weights). Each unknown contributes a range of 0 to 4. A hard exclusion cannot be lifted by changing weights.

**Other modes.** Use `fit` for compatible, `conflict` for a contradiction, `neutral` for irrelevant, and `null` for unresolved fit. Conflict points sum active weights of contradictions. Fits and neutral items add zero. Each unknown may add from zero to its weight. Examine prior plausibility, assumptions and evidence strength separately. More compatible observations alone do not improve the score.

Ranges show missing-value bounds. They are neither probabilities nor confidence intervals. A unique numerical leader must beat every eligible rival across these bounds. A tie, overlapping bounds, all options excluded or all rows off gets an explicit status. The renderer also tests omitting each active row in turn.

## Command

`python3 /path/to/parallax/scripts/render.py path/to/analysis.json` writes the two sibling files. Use `--check` for validation and a preview without writing, or `--output-dir PATH` to place both in another directory. Scenario weights modify the exploratory comparison only. Reassess the written judgment yourself before adopting a scenario.
