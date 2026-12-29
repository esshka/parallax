# Checkout completion fell from 24% to 16%

Illustrative case · Diagnose · 2026-04-10

How much of the reported drop reflects lost checkouts, and which part of the release should the incident lead investigate first?

Fictional drill using only the supplied notes through 12:00 UTC on 10 April 2026. Compare 09:00–11:00 UTC with the same hours on Friday 3 April. The incident lead needs a triage decision for the next hour. Proposed weights give more influence to independent outcome data than to isolated or poorly observed signals.

## Original judgment

Investigate missing or delayed completion events first. The dashboard recorded 80 fewer completions while settlements fell by three. A smaller checkout regression could be hidden.

**Moderate confidence.** The ledger and a successful Safari run with no completion event both count against a real decline alone. Reporting loss alone and the combined account still overlap. The likelihood ranges are the drill team's judgment and favor one fault over two.

Settlement times may cover different customers from the recorded starts. If matched checkouts show a substantial decline in payment success, escalate the checkout incident even if tracking also failed.

**Judged likelihood** · Reporting loss alone 45–65% · Reporting loss and real decline 25–45% · Real decline alone 5–15% · Full checkout outage 0–2%

## Comparison

**No clear lead · Weaker: Real decline alone**

Lower weighted conflict totals indicate fewer recorded contradictions. Compatible and neutral observations add zero. A strong conflict counts double. This is a rough first ranking.

Ranges bound missing ratings. These values do not estimate probabilities.

### Reporting loss alone · 0–2

Successful checkouts generate fewer visible completion events because emission, ingestion or reporting failed or slowed. A near-steady ledger fits this account.

**Challenge** · One Safari run cannot establish the scale. Customer outcomes for the exact checkout cohorts remain unknown.

### Reporting loss and real decline · 1–3

A defect in the design could affect some customers while successful orders also go unrecorded. Aggregate settlements could mask a smaller or segment-specific decline.

**Challenge** · There is no direct report of a failed purchase. A difference of three settlements in a single comparison does not establish a second problem.

### Real decline alone · 5–7

The new design could have increased abandonment. Earlier orders settling during this window could conceal the impact even with reliable completion tracking.

**Challenge** · A large customer loss is hard to reconcile with almost unchanged settlements if the windows align. The Safari success also lacks the expected event.

### Full checkout outage · Rejected

The release could have broken checkout for everyone. This would need an immediate rollback, so it deserves a check even if it seems unlikely.

**Challenge** · Customers kept completing orders in two separate systems.

**Rejected** · The dashboard recorded 160 completions and the separate payment ledger recorded 235 settlements in the window. A full outage would leave both near zero.

### Screened out before the comparison

**Fewer visitors** · The question concerns completion after a start. Fewer visitors would lower starts, and both windows recorded 1,000.

## Matrix

| Row | Weight | Reporting loss alone | Reporting loss and real decline | Real decline alone | Full checkout outage |
| --- | --- | --- | --- | --- | --- |
| 1. 160 completions vs 240 last Friday, each from 1,000 starts | 2 | fit | fit | fit | strong-conflict |
| 2. 235 settled orders vs 238 last Friday | 4 | fit | fit | conflict | strong-conflict |
| 3. A Safari run reached success without a completion event | 1 | fit | fit | conflict | conflict |
| 6. One release rarely causes two separate faults | 1 | fit | conflict | fit | fit |
| 7. Do matched checkout attempts show a drop in payment success? | 2 | ? | ? | ? | ? |

Weight 0 disables a row. A question mark indicates an unknown.

### Set aside · no diagnostic value

- 4. Checkout design and tracking library deployed together at 09:00 · fit for every alternative
- 5. Support reported no incident during intermittent coverage · neutral for every alternative

These rows were considered. They cannot separate the alternatives.

## Row rationale and sources

**1. 160 completions vs 240 last Friday, each from 1,000 starts** · observation

Recorded conversion fell eight percentage points, or 33.3% relative to 24%. The first three explanations predict a fall. A full outage would leave almost no completions, so 160 is close to ruling it out. Counts and rates share one source and are counted once. The new library could affect start counts too.

Source · Drill notes, event dashboard, 10 and 3 April 2026, 09:00–11:00 UTC

**2. 235 settled orders vs 238 last Friday** · observation

Settlements fell 1.3%. A real decline as large as the recorded drop would usually move comparable settlements more. A full outage would stop nearly all of them. This independent outcome gets the most weight, tempered by possible settlement delays. The count difference cannot identify which orders lack events.

Source · Drill notes, independent payment ledger, 10 and 3 April 2026, 09:00–11:00 UTC

**3. A Safari run reached success without a completion event** · observation

Reliable tracking should register success. A single trial has little weight because the observation point and wait time are unknown, and the test may share the dashboard’s reporting path. It cannot establish a Safari-wide fault.

Source · Drill notes, single Safari test reported by 12:00 UTC on 10 April 2026

**4. Checkout design and tracking library deployed together at 09:00** · observation

Every mechanism is plausible after a joint release. Timing alone cannot identify the responsible change. A single prior Friday provides little information on normal variability or traffic mix.

Source · Drill notes, deployment, 10 April 2026, 09:00 UTC

**5. Support reported no incident during intermittent coverage** · observation

Customers may abandon silently and reports could go unseen. There is no evidence that support would reliably detect a checkout problem, so silence counts against none of the explanations.

Source · Drill notes, support status as of 12:00 UTC on 10 April 2026

**6. One release rarely causes two separate faults** · assumption

This premise is why reporting loss alone is judged more likely than the combined account, so it belongs in the matrix. It is weak because the design and the library shipped together. Without this row the two accounts tie.

Source · Unverified premise from the drill team, no incident history supplied

**7. Do matched checkout attempts show a drop in payment success?** · gap

A comparison with equal follow-up time could separate reporting loss alone from real harm. This unresolved check widens the ranges by two points. Replace the aggregate comparison with the matched result when available to avoid counting the ledger twice.

Source · Missing from the 10 April 2026 drill notes, no linked checkout, payment and event records

## Removing one row at a time

- Without row 1 → No clear lead · Weaker: Real decline alone — Reporting loss alone 0–2 · Reporting loss and real decline 1–3 · Real decline alone 5–7
- Without row 2 → **No clear lead** — Reporting loss alone 0–2 · Reporting loss and real decline 1–3 · Real decline alone 1–3
- Without row 3 → No clear lead · Weaker: Real decline alone — Reporting loss alone 0–2 · Reporting loss and real decline 1–3 · Real decline alone 4–6
- Without row 6 → No clear lead · Weaker: Real decline alone — Reporting loss alone 0–2 · Reporting loss and real decline 0–2 · Real decline alone 5–7
- Without row 7 → **Fewest conflict points · Reporting loss alone** — Reporting loss alone 0 · Reporting loss and real decline 1 · Real decline alone 5

Bold marks a changed result.

## Assumptions and bias checks

**Anchoring on the 33.3% headline** · Compare independent outcomes before attributing the decline to the design. Settlements fell 1.3%. If settlement lag makes that comparison unusable, switch off the ledger row. Real decline alone then spans 1–3 conflict points and overlaps both reporting explanations. The outage stays rejected because 160 completions were recorded.

**Overgeneralizing the Safari run** · Removing that run leaves real decline alone at 4–6 conflict points, still behind reporting loss alone at 0–2. Removing the ledger and the test together leaves real decline alone and reporting loss alone at 0–2. No browser-specific diagnosis is warranted.

**The one-fault premise** · This assumption is the only row that separates the two reporting explanations. Changing its rating to fit makes them tie at 0–2. Matched records should replace it.

## Next checks

**Start now, review by 12:30 UTC** · Match server-side checkout starts to payment outcomes and completion events for both Fridays. Deduplicate IDs and allow the same time for payments and events to arrive. If payment success holds and event coverage falls, prioritize tracking repair. If payment success falls, escalate customer impact and check the design in parallel. Flag incomplete cohorts for another review.

**By 12:30 UTC** · Repeat successful test purchases in Safari and a comparison browser. Trace each event from the page through ingestion to the dashboard. If no event leaves the page, isolate the library and success callback. If sent events arrive late or disappear, trace the first failing reporting stage.

**13:00 UTC on 10 April** · Compare payment success by browser and design version where available. Review the matched records and test results with the incident lead. If failures reproduce on the new design and clear on the old one, consider reverting the design. If the cohorts are still incomplete, keep customer impact open and set the next check after settlement.
