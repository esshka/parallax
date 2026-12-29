# Clearing the support backlog

Illustrative case · Decide · 2026-04-10

Which intervention should the support team fund for the next six weeks?

Fictional example. A six-person team has 480 open requests and a $12,000 spending cap. Options must start within two weeks. The sample team lead prioritizes near-term capacity, then cost, then start time. Durability and engineering time carry equal, smaller weights.

## Original judgment

Pilot a rotating specialist shift for two weeks. Keep contractor onboarding ready as a fallback.

**Moderate confidence.** A specialist shift can start immediately and fits the budget. It wins narrowly under the stated priorities. Contractors would clear more tickets, while the proposed self-service work is unlikely to help in the first fortnight.

The estimate comes from one small trial. If shifting specialists delays core work or the budget becomes less important, contractors become more attractive.

## Comparison

**Highest score · Specialist rotation**

Higher scores are preferred. Scores are weighted ratings scaled from 0 to 100.

Ranges bound missing ratings. These values do not estimate probabilities.

### Specialist rotation · 70.3

An existing specialist can start tomorrow and teach the team how to resolve difficult requests.

**Challenge** · Interruptions could create a second backlog for engineering.

### Short-term contractors · 67.2

Two experienced contractors can add the most capacity during the peak.

**Challenge** · The quote nearly exhausts the budget. Skills may leave with the contractors.

### Self-service guides · 59.4

Improved guides could prevent repeated requests after the six-week window.

**Challenge** · The forecast assumes people find and use the guides. It leaves complex open requests untouched.

## Matrix

| Row | Weight | Specialist rotation | Short-term contractors | Self-service guides |
| --- | --- | --- | --- | --- |
| 1. Extra resolutions per week | 5 | 3 | 4 | 1 |
| 2. Budget remaining | 4 | 3 | 1 | 4 |
| 3. Time to first impact | 3 | 4 | 3 | 1 |
| 4. Lasting improvement | 2 | 2 | 1 | 4 |
| 5. Protection of engineering time | 2 | 1 | 4 | 3 |

Weight 0 disables a row. A question mark indicates an unknown.

## Row rationale and sources

**1. Extra resolutions per week** · criterion

Rotation adds an estimated 50 closures, contractors 75 and guides prevent about 15 new requests. A score of 4 requires at least 70 equivalent resolutions, 3 requires 50, 2 requires 30 and 1 requires 10. This is the team's top priority.

Source · Fictional capacity worksheet · April 8

**2. Budget remaining** · criterion

Six-week costs are $4,000, $11,500 and $2,000 respectively. Higher scores preserve a contingency reserve. The lead ranks this second because overtime costs fluctuate.

Source · Fictional finance estimates · April 9

**3. Time to first impact** · criterion

The rotation begins tomorrow. Contractors begin on day five. The guides can launch on day twelve. This criterion covers the delay before benefits begin, separate from steady weekly throughput.

Source · Fictional staffing calendar · April 10

**4. Lasting improvement** · criterion

Reusable guides persist after the project. A rotation transfers some knowledge. Contractor coverage ends after six weeks. Benefits after the immediate peak carry a lower weight.

Source · Provisional judgment from the fictional team lead

**5. Protection of engineering time** · criterion

The rotation diverts a specialist for two days a week. Contractors use a separate onboarding lead. Guides require two technical reviews. This preference would rise if a release slipped.

Source · Fictional allocation plan · April 10

## Removing one row at a time

- Without row 1 → **Highest score · Self-service guides** — Specialist rotation 68.2 · Short-term contractors 52.3 · Self-service guides 75.0
- Without row 2 → **Highest score · Short-term contractors** — Specialist rotation 68.8 · Short-term contractors 81.3 · Self-service guides 45.8
- Without row 3 → **Highest score · Self-service guides** — Specialist rotation 63.5 · Short-term contractors 65.4 · Self-service guides 67.3
- Without row 4 → **No clear lead** — Specialist rotation 73.2 · Short-term contractors 73.2 · Self-service guides 53.6
- Without row 5 → Highest score · Specialist rotation — Specialist rotation 76.8 · Short-term contractors 62.5 · Self-service guides 57.1

Bold marks a changed result.

## Assumptions and bias checks

**One unusually good trial** · The rotation estimate comes from one week. Without the throughput row, self-service guides score highest. Removing the time-to-impact row also favors guides. Track closures over two more weeks and compare the mix of requests.

**Budget preference drives the choice** · Removing the budget row puts contractors ahead. Confirm that retaining a reserve is worth the extra load on engineering.

**A growing queue can hide behind higher output** · No reliable arrival forecast is available. Measure net backlog change as well as completed requests before extending the pilot.

## Next checks

**Day 1** · Start a two-week rotation with a daily queue count. If a release-critical task loses its owner, pause the rotation and ask for contractor availability.

**Day 7** · Compare incoming requests, closures and reopenings. If the queue is still growing, check the demand mix and reserve coverage for week three.

**Day 14** · Review the pilot against the staffing alternative. If net backlog reduction stays below 30 per week, switch to contractors if the quote still holds.
