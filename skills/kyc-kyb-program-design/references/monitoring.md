# Ongoing monitoring of customers (lifecycle)

Use this for Step 9. Onboarding is a moment. Risk changes after it. The design should keep customer information current and react to change, without burying a small team in alerts.

**Scope:** this covers keeping KYC and KYB current, screening, and re-tiering. Transaction monitoring rules and sanctions alert disposition are separate procedures. Define their inputs, outputs and owners here and hand off to them; do not design them in full.

## Three layers

| Layer | What it watches | Examples |
|---|---|---|
| Scheduled | Records reaching a refresh date | Identity document expiry, full refresh by tier, periodic risk reassessment where local rules set one |
| Event-driven | New information about the customer | Ownership, director or representative change; registry status change; new country; product change; screening list update; confirmed adverse media |
| Behavioral | Activity that no longer fits the profile | Volume well above expected, new corridors or counterparties, activity inconsistent with stated purpose (signals come from transaction monitoring) |

## Event catalog

For each event set: the source, how it is detected, the automated response, when a person is involved, a time limit and the restriction while open.

| Event | Automated response | Person involved when | Restriction while open |
|---|---|---|---|
| Identity document expires | Request an updated document; recheck | The customer does not respond by the deadline | Company sets, for example limits on new activity |
| Registry shows a new address | Update record, verify against registry | Data conflicts | None |
| Beneficial owner or controller changes | Rebuild ownership graph, verify and screen new people, re-tier | Any flag in the graph, or a new floor applies | Enhanced checks before higher-risk products |
| Business dissolved or suspended | Verify status with a second source | Always: a person decides on the relationship | No new payments |
| New possible sanctions match from a list update | Prepare evidence and hold the affected activity as the sanctions procedure requires | Always: a named person decides the match | As the sanctions procedure requires |
| Possible politically exposed person | Gather evidence | Always: a person confirms; floor applies | Per policy |
| Adverse media | Group duplicates, summarize with sources | Material items | Per policy |
| Product upgrade request | Re-tier before enabling | Tier rises to high | Product not enabled until done |
| Behavior change from transaction monitoring | Re-tier, add context to the case | Material change, or monitoring opens an alert | Per monitoring procedure |

## Keeping alert volume manageable

- **Suppress duplicates:** the same match on the same list for the same person, already decided and unchanged, should not alert again. Record why it was suppressed.
- **Group related events:** one case per customer, not one per signal.
- **Prioritize:** order queues by risk tier, severity and age, with time limits for each.
- **Prepare the case:** AI gathers evidence and drafts a summary with sources, so the reviewer decides rather than researches.
- **Measure:** alerts per customer, share closed with no action, time to decision, and backlog age. If most alerts close with no action, tune the rule through the change process. Never just raise the threshold to cut volume.

Suppression and tuning rules are rule changes: approve, test and version them (`ai-governance.md`).

Fewer alerts is not proof of a better program: it may mean real risk is no longer being found. Review a sample of suppressed and auto-closed items (below-the-line testing), and pair every volume reduction with the effectiveness tests in `ai-governance.md`.

## Handoffs

| To | What passes | Owner |
|---|---|---|
| Transaction monitoring | Customer risk tier, expected activity, profile changes | Monitoring owner |
| Sanctions alert review | Potential matches with evidence | Named sanctions reviewer |
| Suspicious activity reporting | Cases a reviewer escalates | Named reporting officer |
| Risk tiering | Events and behavior changes | Rules engine, with approvals per `risk-framework.md` |

## Output

In the program design, give: the refresh schedule by tier, the event catalog with sources and time limits, the screening lists and why each applies, screening points (onboarding, list updates, payments, counterparties, wallet addresses where digital assets move), duplicate suppression and prioritization rules, handoffs with owners, and the measures with action limits.
