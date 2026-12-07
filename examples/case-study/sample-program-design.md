# Sample output: KYC/KYB program design for Demo Trade Co. (fictional)

Written with Claude following the `kyc-kyb-program-design` skill, from the brief in `brief.md`, on 6 December 2026, and checked against the skill's references and simulator output. Review by the author is pending. Everything is invented. It shows the shape and depth of the skill's output; it is not legal advice and not a program for any real company.

**Status: PROVISIONAL.** Demo Trade's legal role in both countries is undetermined (section 2). Sections 3 to 12 assume the most cautious reading until counsel confirms.

## 1. Plain-language summary

**What is being built.** A program that checks who each customer is, and who owns and controls each business customer, before they can move money. It decides what happens by written rules and keeps checking after sign-up. AI does the routine work: guiding sign-up, reading documents, calling the verification services, tracing company ownership, asking customers for missing documents and rechecking, and preparing cases for people. Three named people decide sanctions matches, suspicious activity reports, declines and exits, and high-risk customers, and they approve every rule change.

**What blocks launch of in-house checks**

1. Nobody knows yet who carries the legal duty for checks in either country. In Brazil the partner probably does, and Demo Trade would act for it. In Mexico the answer depends on whether Demo Trade needs its own authorization.
2. Even with AI handling every eligible case, the projected human workload needs about 9 people at normal volume and 13 at peak. The team is 3.
3. No verification vendor is contracted or tested.

**Decisions needed**

| # | Action | Why | Owner | Blocks launch? |
|---|---|---|---|---|
| 1 | Get counsel's view on Demo Trade's role in Mexico and Brazil (questions in section 14) | Decides whose rules apply | CEO and counsel | Yes |
| 2 | Ask the Brazil partner for its onboarding procedures, ownership threshold and approval to act for it | Demo Trade must follow the partner's rules there | Head of Compliance | Yes |
| 3 | Decide the launch scope that fits 3 people, or approve more reviewers (section 11) | The team cannot cover the projected work | CEO | Yes |
| 4 | Run a test of both vendors on made-up and lawful sample data (section 6) | Coverage claims are untested | Head of Compliance and engineering lead | Yes |
| 5 | Approve the risk policy weights and floors (section 4) | The engine cannot run unapproved rules | Head of Compliance | Yes |

**The flow in a few lines.** Sign-up → vendor checks by API → ownership traced for businesses → risk tier → rules decide: proceed, ask for documents, retry, or a person → documents trigger an automatic recheck → ongoing monitoring re-tiers customers when something changes.

## 2. Role map

| Country | Money flow | Who checks today | Obligated entity | Mode | Evidence | Open question |
|---|---|---|---|---|---|---|
| Brazil | Receipts from abroad and local payouts | Partner payment institution | Partner (authorized by Banco Central) | Outsourced or agent, if the partner agrees | Contract clause, not reviewed | Does the partner approve Demo Trade doing checks? On whose procedures? |
| Mexico | Receipts from abroad and local payouts | Bank partner | UNKNOWN | **Undetermined** | None | Does Demo Trade need its own authorization? Is its activity a "vulnerable activity" under the federal anti-money laundering law? |
| Mexico and Brazil | Business payments to suppliers abroad | Partners | UNKNOWN | **Undetermined** | None | Who is the sending institution for each route? |

Moving checks in-house changes who does the work, not who is responsible. Under FATF Recommendation 17, reliance leaves responsibility with the relying institution, and outsourcing or agency is a different arrangement (INT-1).

## 3. Obligation register (extract)

| ID | Country | Requirement | Type | Source | Last verified | Status | Applies if | Control owner |
|---|---|---|---|---|---|---|---|---|
| BR-1a | Brazil | Trace ownership to natural persons; reference value set by the institution, at most 25% | Regulation | Circular 3,978 Arts. 24–25 | 6 Dec 2026 | In force | Partner's obligation; Demo Trade acting for it | Head of Compliance |
| BR-1b | Brazil | Classify clients by risk; review on profile change | Regulation | Circular 3,978 Art. 20 | 6 Dec 2026 | In force | As BR-1a | Head of Compliance |
| BR-1c | Brazil | Keep records at least 10 years | Regulation | Circular 3,978 Art. 67 | 6 Dec 2026 | In force | As BR-1a | Engineering lead |
| BR-5 | Brazil | Review of solely automated decisions on request; information on criteria | Law | LGPD Art. 20 | 6 Dec 2026 | In force | Demo Trade as data controller (confirm) | Data protection lead |
| MX-1 | Mexico | Beneficial owner: 25% or more | Regulation | Acuerdo 115/2026, rule 23 Quinquies | 6 Dec 2026 | In force from 30 Nov 2026 | Only if a vulnerable activity | Head of Compliance |
| MX-2 | Mexico | At least 3 risk grades; reassess at least every 6 months | Regulation | Acuerdo 115/2026, rules 23 Bis, 23 Bis 1 | 6 Dec 2026 | Phased from 1 Mar 2027 | As MX-1 | Head of Compliance |
| MX-5 | Mexico | Right to object to automated processing without human intervention, except where legally required | Law | Data protection law 2025, Art. 26 | 6 Dec 2026 | In force | Demo Trade as controller | Data protection lead |
| MX-x | Mexico | Rules for a fintech institution or a bank's agent | Regulation | Not researched | — | `unverified` | If counsel finds Demo Trade is one | Counsel |
| P-1 | Both | Partner procedures and contract terms | Contract | Partner contracts | — | `unverified` | Always | Head of Compliance |
| C-1 | Both | Reserved human decisions (section 7) | Company choice | This design | — | Proposed | Always | CEO |

No US overlay: no US entity, staff or customers.

## 4. Risk framework and tiers

Policy `EXAMPLE-RP-1.0`, illustrative until approved. Factors score 1 to 3. The weighted score sets the base tier (low ≤ 1.4, medium ≤ 2.0, high above). Any factor at 3 sets at least medium. Floors: politically exposed person → high; ownership not fully traced → high; material adverse media → high; open fraud review → at least medium. Country and industry categories come from Demo Trade's own sourced lists. Prohibited checks run first and go to a person.

| Factor | Weight | Why this weight (judgment to approve) |
|---|---|---|
| Customer country | 3 | Main driver of legal and sanctions exposure |
| Counterparty country | 2 | Cross-border flows are the core product |
| Product | 2 | Payouts abroad carry more risk than local payouts |
| Ownership complexity | 2 | Layered and trust-held businesses are common in the brief |
| Industry | 2 | Exporters span low- and higher-risk goods |
| Behavior after onboarding | 2 | Drives re-tiering |
| Customer type, volume, channel | 1 each | Context |

Worked examples (from `simulator-output.md`):

- **IND-01**, a freelancer with an ordinary profile: score 1.12 → low.
- **IND-02**, expected volume unknown: unknown scores 3 → at least medium until confirmed.
- **BUS-04**, a low-tier business whose volume tripled with a new high-risk corridor: rises to medium at once, and the behavior change goes to monitoring.
- **BUS-03**, high-tier business re-assessed as medium: stays on high-tier controls until a named person approves the downgrade.
- **IND-03**, a politically exposed person with an override to low: the override is rejected because it is below the floor.

| Tier | Due diligence | Limits | Monitoring | Full refresh |
|---|---|---|---|---|
| Low | Standard | Standard | Standard | 36 months |
| Medium | Plus purpose and expected activity | Source of funds above a set amount | Plus volume and corridor checks | 24 months |
| High | Enhanced, senior approval | Reduced until enhanced checks are done | Enhanced, named owner | 12 months |

If Mexico's general rules apply (MX-2), risk grades are reassessed at least every six months, whatever the refresh cycle.

## 5. Due diligence tiers and business ownership

**Individuals and sole traders:** name, date of birth, address, national ID number (CURP or RFC in Mexico, CPF in Brazil), ID document, selfie with liveness, phone and email. Sole traders add tax registration and business activity.

**Businesses:** registry record and status, tax number (RFC or CNPJ), formation documents, address, activity, expected volumes and corridors, the person acting and proof of their authority, and the ownership graph.

**Ownership policy (provisional):** Brazil uses the partner's reference value, UNKNOWN until the partner confirms it (at most 25% under BR-1a); placeholder 25% "or more". Mexico uses 25% "or more" if MX-1 applies. Paths are added together. Control persons are always identified. Trusts: identify settlor, trustee, protector and beneficiaries.

Worked example, Applicant Exports S.A. (made up):

- Holding B owns 60% and Holding C owns 40%. Person W owns 60% of B, Person X 40% of B and 5% of C, Person Y 70% of C, and Family Trust T 25% of C.
- W 36%, Y 28%, and X 24% + 2% = 26% all meet the threshold. X meets it only because paths are added together.
- 10% sits behind the trust and is not traced; the trust's settlor and trustee are listed for verification.
- Two sources disagree on B's share (60% registry, 55% application form). The higher share is used until a reviewer decides.
- Result: **needs human review**. The customer is tiered high (floor FL2) until resolved.

**Failure path:** if due diligence cannot be completed, no account; funds already received follow a return or hold path set with counsel and the partner.

## 6. Data, verification vendors and API integration

- Data requirement matrix: as in section 5, each field tied to a register entry or a risk choice.
- Vendors A and B: test both on each check type in each country before contracting. Measure match rates, false passes and false fails, reason codes, response time and data location. Label vendor claims as claims.
- Order: primary first, fallback on `no_record` or `error`. Disagreement between them goes to a person.
- Normalized result with evidence trail (vendor API version, response hash, mapping version). Unmapped status counts as `error`; an error never passes.
- Mexico and Brazil registries for business checks: confirm the source and freshness for each vendor.

## 7. Architecture, decision rules and AI limits

Components: intake assistant, document reader, verification orchestrator, ownership analyst, risk signal analyst, follow-up agent, alert preparer, rules engine and quality monitor, each with inputs, allowed actions, logs, fallback and owner. All share one append-only case record.

Decision rules R1–R10 as in the skill's default table, plus:

| Rule | Condition | Outcome | Owner | Basis |
|---|---|---|---|---|
| R11 | Ownership graph status is not `resolved` | Human review | Head of Compliance | BR-1a, MX-1 |
| R12 | Risk policy returns `prohibited` | Human decline or exit | Head of Compliance | C-1 |
| R13 | Tier is high | Human review before any money moves | Head of Compliance | Section 4 |

**What AI automates and what Compliance owns**

| Work | AI and rules engine | Named person | Why a person |
|---|---|---|---|
| Sign-up, document reading, vendor calls | Automated | Samples quality | Routine and testable |
| Ownership graph | Builds and flags | Resolves flags | Ambiguity and material risk |
| Risk tier | Scores by approved policy | Approves overrides and downgrades | Risk acceptance |
| Document requests and rechecks | Automated for eligible codes | Restricted cases | Tipping-off and fraud risk |
| Possible sanctions match | Prepares evidence, holds activity | Decides | High consequence |
| Suspicious activity report | Prepares the case | Decides and files | Legal accountability |
| Decline, freeze or exit | Recommends | Decides | Customer harm and legal rights |
| Rule, weight, prompt or model change | Drafts and tests | Approves | Control ownership |

Automated decisions: customers in Brazil can ask for review (BR-5) and in Mexico can object unless the step is legally required (MX-5). Offer a plain explanation and a human review route.

## 8. Failed-verification follow-up and recheck

Eligible reason codes map to documents (`reason-codes.json`). One combined request in Spanish or Portuguese, in-app with a secure link expiring on day 14, reminders on days 2 and 5. Each upload is checked on arrival; the recheck runs automatically when everything has arrived, and always includes watchlist screening. Two automated attempts, then a person. No automated contact on watchlist, fraud or unmapped cases. Confirm tipping-off rules in both countries.

## 9. Ongoing monitoring and screening

Scheduled refresh by tier; event triggers for ownership, director, representative, registry status, country and product changes; behavior signals from transaction monitoring. Duplicate screening matches already decided and unchanged are suppressed with a recorded reason. Handoffs: transaction monitoring (owner UNKNOWN; the partners may run it today), sanctions alert review, suspicious activity reporting.

## 10. Transition plan

Partners check customers today, so: baseline the partners' rules and pass rates → shadow for 4 weeks → parallel review of disagreements → cut over Brazil individuals first, with partner approval → expand. Exit criteria: zero sanctions cases decided without a person; false approvals below the approved limit on a sample of at least 300; decision records complete. Rollback: return the segment to partner checks. Dated milestones from MX-4 go into the plan if Mexico's general rules apply.

## 11. Capacity and operating scenarios

Projection from illustrative assumptions (`simulator-output.md`):

| | Traditional | AI-assisted | AI-native |
|---|---|---|---|
| Review hours per day | 106.4 | 64.6 | 37.4 |
| People needed | 24.8 | 15.1 | 8.7 |
| At peak (×1.5) | 37.3 | 22.6 | 13.1 |
| Gap against a team of 3 | +21.8 | +12.1 | +5.7 |

AI-native operation cuts the need by about two thirds, but 3 people still cannot cover it. Options: launch with a narrower scope (for example, individuals in one country first), measure real manual rates in shadow mode before committing, add reviewers or supervised outsourced review, and reduce business review time by fixing the most common ownership flags at sign-up.

## 12. AI governance, testing and measures

Inventory every component in section 7. Treat any change to a rule, weight, prompt, model or mapping as a release: test, compare, approve, version. Before cutover run the adversarial test set: tampered and low-quality documents, a document containing instructions to approve, conflicting vendors, stale registry data, vendor outage, near-name sanctions matches, and results by language (Spanish, Portuguese) and document type. Add permission tests that try to talk the AI into a reserved decision, and seed made-up known-bad cases into shadow-mode volume. Measures with action limits: auto-cleared sanctions cases (zero), false approvals and false declines in weekly samples, extraction accuracy by field, override rate (too high or near zero), backlog age.

Each efficiency measure gets a paired effectiveness test, reviewed by someone whose targets do not depend on it: share of cases passing with no person against a re-review sample of them; suppressed alerts against below-the-line sampling. Every quarter, someone who did not build the system rebuilds a sample of decisions from the records alone. Demo Trade keeps its own record of model inputs and outputs even if the model provider retains nothing. Leadership gets a yearly AI report.

## 13. Topics you did not ask about

| Topic | Status | Owner | Next action |
|---|---|---|---|
| Named compliance officer | Needs work | CEO | Name one |
| Written policies, leadership approval | Needs work | Head of Compliance | Draft from this design |
| Staff training | Needs work | Head of Compliance | Plan for 2027 |
| Independent testing | Needs work | CEO | Choose a tester who did not build it |
| Record keeping | Needs counsel | Engineering lead | Confirm periods (10 years where BR-1c applies) |
| Payment transparency (travel rule) | Needs counsel | Counsel | Confirm per route |
| Transaction monitoring | Needs work | UNKNOWN | Confirm what partners run today |
| Suspicious activity reporting | Needs counsel | Counsel | Who decides and files in each country |
| Tipping-off | Needs counsel | Counsel | Check message templates |
| Sanctions alert handling | Needs work | Head of Compliance | Write the procedure |
| Privacy, biometrics, automated decisions | Needs counsel | Data protection lead | Consent, transfers, BR-5 and MX-5 |
| Complaints and appeals | Needs work | Operations | Route to a person |

## 14. Open questions for counsel and partners

1. Mexico: does Demo Trade's activity require its own authorization, or is it a vulnerable activity, or does it act for the bank? Which rules apply?
2. Brazil: does the partner agree to Demo Trade performing checks for it, on whose procedures, with what oversight and audit rights?
3. Brazil: what ownership reference value does the partner use?
4. Who is the sending institution for business payments abroad, and who sends the payment information that travels with them?
5. Is Demo Trade the data controller for verification data in each country?
6. Which automated declines, if any, may be allowed?

## 15. Sources

All regulatory sources are in the skill's `country-notes.md`, with dates last verified: INT-1, BR-1, BR-5, MX-1, MX-2, MX-4, MX-5.

## 16. Program profile

```
PROGRAM PROFILE  (v1, 6 Dec 2026)
Company and entities: Demo Trade Co., Mexico; subsidiary in Brazil; staff Mexico City, São Paulo
Products and money flows: receipts from abroad, local payouts (MXN, BRL), business payments abroad; partners hold funds
Digital assets: none
Countries: live Mexico, Brazil | next UNKNOWN
Customer types: individuals, sole traders, businesses; not served: per prohibited list (to approve)
Role map: Brazil outsourced or agent (to confirm) | Mexico undetermined
Licenses: Brazil partner authorized by Banco Central; Mexico bank partner; Demo Trade UNKNOWN
Partners and vendors: partners check today; vendors A and B under test
Volumes: 1,700 individual and 300 business applications a day; 150 alerts a day
Team: 3 people; Spanish, Portuguese
Risk policy: EXAMPLE-RP-1.0, not approved
Ownership policy: 25% or more (placeholder in Brazil); paths added; control always; trust parties identified
Reserved decisions and owners: Head of Compliance (to name)
Open questions for counsel: section 14
Decisions taken: none yet
```
