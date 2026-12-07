# Risk framework: scoring, tiers and re-tiering

Use this for Steps 4 and 5. The aim is a method a founder can explain, a reviewer can reproduce by hand, and a rules engine can run the same way every time.

## Principles

- **AI gathers and explains signals; the written policy scores them.** The model may propose a value for a factor and must cite the evidence. The weights, cut-offs and floors are company decisions, approved by a named person and versioned.
- **Prohibited is not a tier.** Customers the company will not serve, and confirmed sanctions matches, are checked before any scoring. That leads to a person deciding on any decline or exit, not to an automatic decline.
- **Unknown is scored cautiously.** A missing value takes the highest score until it is confirmed, and is flagged.
- **One high factor is not averaged away.** A weighted average can hide a single very high factor, so any factor at the top score sets at least a medium tier.
- **Mandatory floors beat the score.** For example, a politically exposed person or ownership not traced to people sets at least high, whatever the score.
- **Tiers drive controls.** Each tier maps to due diligence, product limits, monitoring and refresh. A tier with no difference in controls is a label, not a control.
- **Risk changes with events.** Re-tier when something material changes, not only at the next scheduled review.

## Factors

Score each factor 1 (lower), 2 or 3 (higher). Use the company's own sourced lists for country and industry categories. Do not write country ratings into the skill output from memory.

| Factor | Examples of what raises it | Typical evidence |
|---|---|---|
| Customer type | Company, trust or foundation, complex partnership | Application, registry |
| Country | Customer's country or incorporation on the company's higher-risk list | Address check, registry, country list with source |
| Counterparty country and corridor | Payments to or from higher-risk countries | Expected activity, then actual transactions |
| Product | Cross-border transfers, cash-out, higher limits, custody of assets | Product configuration |
| Expected volume | High or unexplained volumes for the stated activity | Application, comparable customers |
| Channel | Introducers, referral rewards, no direct relationship | Onboarding source |
| Ownership | Layers, foreign holding companies, trusts, nominees, bearer shares | Ownership graph (`ownership-resolution.md`) |
| Industry | Activities on the company's higher-risk list | Registry activity code, website, documents |
| Identity signals | Mismatches, document or selfie anomalies (fraud signals go to fraud review, not just scoring) | Vendor results |
| Behavior (after onboarding) | Volume, corridor or counterparty change, activity inconsistent with stated purpose | Monitoring (`monitoring.md`) |

## Calculation

1. Run prohibited checks. A hit means `prohibited`: stop scoring and route to a named person.
2. Score each factor. Unknown or unrecognized values take `unknown_score` and are flagged.
3. Weighted score = sum of (weight × score) ÷ sum of weights.
4. Base tier from the cut-offs.
5. Raise to at least medium if any factor is at the top score.
6. Apply floors (mandatory minimum tiers).
7. Apply an approved override, if any: it needs a named approver, a reason and a review date, and it can never go below a floor.
8. Compare with the current tier. Raising takes effect at once. Lowering keeps the current controls until a named person approves.
9. Write the decision record: policy version, inputs, factor scores, tier and each step that changed it.

Run `python scripts/risk_tier.py assets/risk-policy.example.json assets/customers.example.json` to see this on made-up profiles. The example weights, cut-offs and floors are illustrative. Replace them with the company's own and keep the expected results in the customer file, so any policy change is tested before release.

## Tiers and controls

| Tier | Due diligence | Limits | Monitoring | Full refresh |
|---|---|---|---|---|
| Low | Standard | Standard | Standard rules | Company sets, for example 36 months |
| Medium | Standard plus purpose and expected activity confirmed | Standard; source of funds above a set amount | Adds volume and corridor checks | For example 24 months |
| High | Enhanced: source of funds and wealth, senior approval to onboard or keep | Reduced until enhanced due diligence is complete | Enhanced rules, named owner | For example 12 months |

These are starting points. Local rules may set minimums. For example, Mexico's general rules for vulnerable activities require at least three risk grades (low, medium, high) and reassessment of each client's grade at least every six months, and Brazil's Circular 3,978 requires review of a client's risk classification when the profile or relationship changes. Check `country-notes.md` and the register.

## Events that trigger re-tiering

| Event | Example | Response |
|---|---|---|
| Ownership or control change | New owner, new director, new legal representative | Rebuild the ownership graph, verify and screen new people, re-tier |
| New politically exposed person or adverse media | Screening hit confirmed by a reviewer | Apply the floor, enhanced due diligence, named owner |
| Product change | Customer adds cross-border payouts or higher limits | Re-tier before enabling the product |
| Geography change | New country of operation or counterparties | Re-tier; check the obligation register for the new country |
| Behavior change | Volume rises well beyond expected; new corridor | Re-tier and send to monitoring for review |
| Business status change | Registry shows dissolved, suspended or inactive | Verify, restrict new activity, person decides on the relationship |
| Scheduled review | Refresh date reached | Recheck data and re-tier |

## Output

In the program design, give: the factor table with weights and why, the cut-offs, prohibited list categories, floors, the override rule, the tier-to-controls table, the re-tiering triggers, and three worked examples using made-up customers. Mark every weight and cut-off as a company judgment to approve, and cite the register entry wherever a rule comes from law.
