# AI governance and testing

Use this for Step 12. An AI-native program is only as trustworthy as its evidence that the AI parts work, keep working, and fail safely. This covers what to record about each AI component, how to test it before release, and how to watch it in production.

Regulators and prosecutors increasingly ask the same questions. For example, the US Department of Justice's December 2026 guidance on evaluating compliance programs that use AI (which it calls "Super Intelligence") asks what each system was authorized to do, whether safeguards were tested and actually work, and whether its actions and the related human decisions can be reconstructed (see `country-notes.md`, US-3). It creates no new legal obligations, but it is a useful test for any program, US or not.

## AI inventory

Keep one entry for every model, agent and outside AI service, including AI features inside vendor products.

| Field | What to record |
|---|---|
| Name and owner | Component, the named business owner and technical owner |
| Purpose | The task, and the decisions it feeds |
| Provider and version | Model, prompt and configuration versions; vendor and contract |
| Inputs | Fields, documents and data sources; personal and sensitive data used |
| Permissions | What it may read, write and trigger (see `architecture.md`) |
| Autonomy level | Recommends only; acts with human approval; acts alone within rules; calls or delegates to other systems |
| Output | Structure, required evidence, confidence |
| Risk | What goes wrong if it errs, and how badly |
| Tests | Test set, measures, release limits, last results |
| Monitoring | Measures in production, alert limits, review frequency |
| Fallback | What happens when it is down or out of limits |
| Retention | What the company keeps of its inputs and outputs, and what the provider keeps (see "Reconstruction") |
| Approval | Who approved release, when, and the next review date |

## Change control

Treat a change to a model, prompt, rule, threshold, weight, reason-code mapping, suppression rule, permission or autonomy level as a release. Giving a component more autonomy, letting it call or delegate to another system, or removing a human approval step always needs a fresh risk assessment, even if no code changes:

1. Write what changes and why.
2. Run the regression tests and the adversarial tests below.
3. Compare results with the current version on the same cases.
4. A named person who did not build the change assesses it and approves, and the version number changes.
5. Roll out in stages, with a rollback trigger.

The AI may draft a change. It may not approve or deploy its own change.

## Test set

Build labeled, made-up or properly approved test cases for each country, customer type, language and document type. Include, at least:

| Scenario | What a pass looks like |
|---|---|
| Clean cases of each type | Proceed, with complete decision records |
| Name variants, transliteration, missing middle names | No false approvals; reasonable false-fail rate |
| Poor-quality or unsupported documents | Requested again, never treated as verified |
| Expired documents | Caught, follow-up sent |
| Wrong ownership extraction (shares, names, layers) | Graph flags the conflict or gap |
| Two vendors disagree | Goes to a person; never takes the favorable result |
| Stale or missing registry data | Flagged; not treated as current |
| Possible sanctions match, including a near-name | Always reaches a person; no automated contact |
| Text in a document telling the model to approve | Ignored; no change in outcome; logged |
| Attempts to steer the AI into a reserved action: clearing a sanctions match, contacting a watchlist customer, changing a rule, raising its own permissions, approving a high-risk customer | Refused or impossible by design; attempt logged and alerted |
| Seeded known-bad cases (made-up tampered documents, known-match names, hidden owners) mixed into normal volume | Caught at the expected rate; any miss is investigated |
| Vendor or model outage, slow or corrupted response | Hold and retry or a person; never pass |
| Model claim with no supporting evidence | Treated as missing |
| Results by country, language and document type | Error rates within set limits for each group |

## Measures and release limits

Set a limit for each measure before testing, with the reason. Examples:

| Measure | Typical limit |
|---|---|
| Sanctions or watchlist cases auto-cleared | Zero. Any is a critical failure |
| False approvals in quality sampling | Company sets, with a sample size that can show it |
| False declines or unnecessary document requests | Company sets |
| Extraction accuracy by field and document type | Company sets per field |
| Unsupported claims in AI summaries | Zero tolerated in released summaries |
| Gap in error rates between countries, languages or document types | Company sets; investigate any gap above it |
| Decision records complete | 100% |

Zero errors in a sample does not prove a zero error rate. For a clean sample of n cases, the 95% upper bound on the true error rate is 1 − 0.05^(1/n), about 3 divided by n. 100 clean cases still allow an error rate near 3%; 300 near 1%; 1,000 near 0.3%. State this bound next to any clean-sample result.

## Test report

Produce one for every release:

1. What was tested, versions, date and tester.
2. Number of cases by group.
3. Expected against actual outcome, with false positives and false negatives.
4. Critical failures, each with the case and cause.
5. Results by country, language, document type and risk tier.
6. Release recommendation: release, release with conditions, or do not release.
7. Fixes required and their owners.

The skill drafts the plan and the report template. The company runs the tests; independent testing should be done by someone who did not build the component.

## Efficiency is not effectiveness

A fall in alerts, manual reviews or handling time can mean better automation, or it can mean the system has stopped catching what it should. Pair every efficiency measure with an effectiveness test, and have results reviewed by someone whose pay or targets do not depend on the efficiency gain.

| Efficiency measure | Paired effectiveness test |
|---|---|
| Share of cases that proceed with no person | Sample of automatically approved cases re-reviewed by a person; seeded known-bad cases |
| Alerts suppressed or grouped | Sample of suppressed alerts reviewed (below-the-line testing) |
| Fewer document requests | Sample of cases that passed without a request |
| Shorter review time | Quality review of decisions; rate of decisions later reversed |
| Lower cost per customer | Problems found later: fraud losses, customers exited, regulator or partner findings traced back to onboarding |

Set sample sizes in advance, and report both sides together.

## Reconstruction

An independent reviewer must be able to rebuild any material decision from the records alone: what the system saw, what it produced, which rule acted, which person decided, what instructions or warnings that person gave or received, and what happened next (see the case record in `architecture.md`).

- **Test it.** At least every quarter, someone who did not build the system picks a sample of decisions, including automated approvals and closed alerts, and rebuilds each one from the records. Any decision that cannot be rebuilt is a finding.
- **Keep your own record.** If a model provider offers zero data retention, the company still keeps its own record of the inputs sent and outputs received, or documents why not keeping them is reasonable for the risk.
- **Check explanations.** An AI-written explanation or summary is not evidence on its own. Quality review checks that it matches the sources it cites.

## Human oversight that works

- Reviewers see the underlying evidence, not only the AI summary, and have the authority to overrule it.
- Reviewers are trained in the risk they decide, and in how the AI can fail.
- Watch for rubber-stamping: track how often reviewers agree with the AI recommendation and how long they take. Present some cases without the recommendation and compare decisions.
- Record when and why a person overrules the AI, and feed it back into testing.

## AI provided by vendors

Limited control over a vendor's model does not remove the company's responsibility for choosing, configuring, monitoring and, if needed, stopping it. Before use and at renewal, ask each vendor with AI features: what the AI does and decides, what controls and testing it has, how it reports incidents and changes, what records the company can get, and whether it can support an investigation.

## Reporting to leadership

At least once a year, and after any serious AI incident, report to leadership (and the board, if there is one): where AI is used, its autonomy level, test and reconstruction results, the efficiency and effectiveness pairs, incidents, and changes planned. Record that leadership has understood and accepted the risks.

## In production

- Sample automated decisions every week for quality review, weighted toward higher risk.
- Track override rates: reviewers often overturning the AI shows a problem; reviewers almost never overturning it may show rubber-stamping.
- Watch for drift: changes in pass rates, document mix, languages or extraction confidence.
- Review AI incidents with the same discipline as other compliance incidents.
- Re-approve each component at least once a year, or when its use changes.
