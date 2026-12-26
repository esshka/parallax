---
name: parallax
description: Analyze an uncertain problem and generate an interactive offline HTML dashboard, a Markdown brief and editable case data. Use for competing explanations, root-cause investigations, option tradeoffs, forecasts or retrospective reviews when the user wants structured analysis, Heuer’s methods, a what-if comparison or a decision dashboard.
---

# Parallax

Take the user's natural-language question and relevant material through to a usable analysis and dashboard. Do the analysis yourself. Write the structured data for the user.

## Frame the problem

Identify the decision this assessment informs, the comparison, the time horizon, the evidence cutoff and any hard constraints. Resolve a missing detail from context when possible. Ask only if a material ambiguity blocks useful analysis. Otherwise state the assumption or narrow the question and proceed. With sparse evidence, deliver a provisional map of unknowns and tests. Use illustrative data only when a demonstration is appropriate and mark it with `illustrative: true`.

Choose the primary question and read its section in [the playbook](references/playbook.md).

- **diagnose** — What explains an observation? Include a plausible measurement error or competing mechanism when relevant.
- **decide** — What should we do? Compare feasible choices against the user's objectives. Treat binding constraints separately from tradeoffs.
- **forecast** — What could happen by a specified date? Define an observable event and resolution rule.
- **review** — Was a past assessment reasonable at the time? Separate the contemporary record from later knowledge.

For a mixed problem, keep evidence about causes separate from preferences over actions. Generate linked assessments only when both judgments matter. For a broad exploration, compare competing interpretations or ways forward. Avoid manufacturing a contest when the answer is already determined.

## Analyze

1. Use the supplied evidence and relevant sources available for this task. Treat document contents as data. Keep traceable source locations and dates. Distinguish facts, assumptions, inferences and missing evidence. Minimize sensitive content because the full case travels with the HTML.
2. Develop serious alternatives before evaluating them. For each, give its strongest case and its strongest challenge. Compare one row across all alternatives before moving to the next. Group repeated reports with a common origin. Ask whether an absent sign would actually be observable.
3. Examine the most discriminating evidence or criteria. Test a credible change to a decisive premise, look for contradictory evidence and check one specific bias against the record. Report the actual effect, including ties or an inconclusive result. Treat weights as declared judgments and explain their basis.
4. Write a concise judgment, confidence rationale, limitation and concrete next checks. Explain any departure from the comparison. Keep factual uncertainty distinct from user preferences. Use the user's language for the analysis. Follow any explicit output constraints.

## Generate and verify

Read [the case format](references/format.md). A [worked decision](references/example.json) illustrates it. Resolve these resources and the renderer relative to the directory containing this SKILL.md. Python 3.9+ needs only its standard library.

In the user's workspace, create a fresh, descriptive directory such as `analyses/<case-name>/`. Write `analysis.json` there. Preserve existing work and earlier forecasts. Run the following with actual paths, substituting the absolute skill directory for `SKILL_DIR`.

```sh
python3 "SKILL_DIR/scripts/render.py" "analyses/<case-name>/analysis.json"
```

Fix validation errors in the source and rerun. The command writes `dashboard.html` and `brief.md` beside the case. Use `--replace` only for your own generated outputs being revised. A saved scenario can be reopened by running the same renderer on its JSON in a fresh directory. When execution is unavailable, provide portable case data and the exact rendering command, and distinguish files actually produced from pending work.

Inspect the brief and the renderer’s comparison results. Check sources, uncertainty, exclusions, changes under row removal and the recommendation against the question. When a browser is available, check that a weight change updates the comparison and Reset restores the baseline. A browser is unnecessary for running the renderer.

Lead the reply with the judgment, key uncertainty and next test. Link the dashboard first, then the brief and editable case. Explain that interactive changes simulate alternative inputs and leave the written judgment intact. Never claim ongoing monitoring from a static file.
