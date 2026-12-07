# Business ownership and control resolution (KYB)

Use this for Step 5 when any customer is a business. The goal is to know who really owns and controls the business, with evidence behind every link. A list of owner names typed into a form does not do that.

**Division of work:** AI builds and analyzes the graph. The written policy for each country decides who must be identified, verified and screened. A person resolves anything the graph cannot.

## What the graph holds

- **Nodes:** the applicant; other companies and partnerships; trusts, foundations and similar arrangements; government bodies; natural persons.
- **Ownership links:** owner → owned, with the percentage, the evidence source and its date. Record a second source for the same link separately; never overwrite it.
- **Control links:** a person's role in an entity: director, senior managing official, legal representative, person acting for the business, settlor, trustee, protector or beneficiary of a trust, or other control (voting agreements, veto rights, control by other means).
- **Attributes:** jurisdiction, registry ID, listed on an exchange, bearer shares, nominee holders.

## Method

1. **Extract** owners and officers from the registry record, shareholder register, formation documents and the application. Tie each fact to its document.
2. **Normalize** names and identifiers so the same person or company appears once. Treat a possible match on name alone as unconfirmed.
3. **Link** owners to what they own and people to their roles.
4. **Trace** every path from the applicant up to natural persons. Indirect interest along a path is the product of the shares. For example, if Company B owns 60% of the applicant and Person X owns 40% of Company B, X's interest through that path is 0.60 × 0.40 = 24%.
5. **Aggregate** a person's interests across paths where the policy says so. If X also holds 2% through another company, X's total is 26%.
6. **Apply the threshold** from the obligation register for that country, including whether it is "or more" or "more than". A person at exactly 25% meets "25% or more" but not "more than 25%".
7. **Apply control tests.** Some countries require control persons always, others only when no one meets the ownership threshold. Brazil's Circular 3,978 also treats a representative with de facto control as a beneficial owner. Follow the register.
8. **Stop at legal arrangements.** Percentages do not pass through a trust. The policy lists which settlors, trustees, protectors, beneficiaries or controllers to identify.
9. **Find gaps:** recorded shares below 100% at any level, companies with no recorded owners, shares above 100%, circular ownership, nominees, bearer shares, sources that disagree, links with no evidence.
10. **Decide what is unresolved.** Untraced ownership matters when it could hide someone who meets the threshold: either an unknown holder of all the untraced share, or a known person who also holds it.
11. **Produce** the verify-and-screen list: beneficial owners by ownership, control persons, the person acting for the business, the relevant parties of any trust, and every entity in the structure for screening.
12. **Escalate** anything flagged to a person, with the graph and evidence attached.

Run `python scripts/ownership_graph.py assets/ownership.example.json` to see the method on a made-up structure, and `--json` for the full result. The script uses the higher share when two sources disagree, so the threshold test leans toward identifying the person until a reviewer resolves the conflict.

## Flags and what a person does

| Flag | Meaning | Reviewer action |
|---|---|---|
| `UNRESOLVED_OWNERSHIP` | Untraced share could hide an owner at or above the threshold | Request the missing register or ownership statement |
| `CONFLICTING_EVIDENCE` | Two sources give different shares | Decide which is current, record why |
| `LEGAL_ARRANGEMENT` | A trust or similar sits in the chain | Identify the parties the policy requires |
| `NOMINEE` | The holder may act for someone else | Identify the person they act for |
| `BEARER_SHARES` | Ownership can change without a record | Apply the policy for bearer shares |
| `CIRCULAR_OWNERSHIP` | Ownership loops back | Map the loop by hand and find who controls it |
| `SHARES_OVER_100` | Recorded shares add up to more than 100% | Correct the data before relying on any percentage |
| `MISSING_EVIDENCE` | A link has no source | Get evidence or remove the link |
| `NO_CONTROL_PERSON` | No control person recorded when one is required | Identify the senior managing official or equivalent |
| `UPSTREAM_CONTROL` | A person controls a company in the chain | Consider whether that is control over the applicant |
| `EXEMPTION_CLAIMED`, `STATE_OWNED` | Listed or state-owned entity in the chain | Confirm the exemption or approach in the register |

## Ongoing

Rebuild the graph and rescreen affected people when the registry, a document or the customer shows an ownership or control change (`monitoring.md`). Re-tier the customer (`risk-framework.md`).

## Output

In the program design, give: data sources for ownership by country, the threshold and control rule per country with register IDs, how paths are added, how trusts are handled, the flag table with owners and service times, and one worked example with a made-up graph.
