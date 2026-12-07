# Simulator output for the case study

Produced by the bundled scripts on made-up data. Regenerate with the commands shown.

## Ownership: Applicant Exports S.A.

```
$ python skills/kyc-kyb-program-design/scripts/ownership_graph.py skills/kyc-kyb-program-design/assets/ownership.example.json
Applicant: Applicant Exports S.A.
Policy EXAMPLE-OWN-1.0 (illustrative; set the threshold and rule from the obligation register for each country): threshold 25.0% or more; paths added together; control prong always
Status: NEEDS_HUMAN_REVIEW

People reached through ownership:
  Person W: 36.0% (MEETS THRESHOLD)
    via Applicant Exports S.A. <- Holding B Ltd. <- Person W = 36.0%
  Person Y: 28.0% (MEETS THRESHOLD)
    via Applicant Exports S.A. <- Holding C S.A. <- Person Y = 28.0%
  Person X: 26.0% (MEETS THRESHOLD)
    via Applicant Exports S.A. <- Holding B Ltd. <- Person X = 24.0%
    via Applicant Exports S.A. <- Holding C S.A. <- Person X = 2.0%
Traced to people: 90.0%. Not traced: 10.0%.
  not traced: Applicant Exports S.A. <- Holding C S.A. <- Family Trust T = 10.0% [LEGAL_ARRANGEMENT]

Beneficial owners by ownership: Person W, Person Y, Person X
Control prong applies: yes
  control: Person W (senior_managing_official)

Verify and screen (people): Person W [beneficial owner by ownership]; Person Y [beneficial owner by ownership]; Person X [beneficial owner by ownership]; Person V [legal_representative]; Person S [settlor of Family Trust T]; Person R [trustee of Family Trust T]
Screen (entities): Applicant Exports S.A., Holding B Ltd., Holding C S.A., Family Trust T

Flags for a person to resolve:
  CONFLICTING_EVIDENCE at B -> APP: sources disagree: 60% (registry extract, 2026-11-02), 55% (application form, 2026-11-20); higher share used until resolved
  LEGAL_ARRANGEMENT at T: percentages do not pass through a trust or similar arrangement; the policy decides which settlors, trustees, protectors, beneficiaries or controllers to identify
  MULTIPLE_PATHS at X: holds through 2 paths; added together
```

## Risk tiers

```
$ python skills/kyc-kyb-program-design/scripts/risk_tier.py skills/kyc-kyb-program-design/assets/risk-policy.example.json skills/kyc-kyb-program-design/assets/customers.example.json
Policy: EXAMPLE-RP-1.0 (illustrative weights and cut-offs; the company sets and approves its own)
IND-01   score 1.12 -> base low, assessed low, controls low (new customer)
IND-02   score 1.38 -> base low, assessed medium, controls medium (new customer)
         high factor: expected_monthly_volume
         flag: UNKNOWN_EXPECTED_MONTHLY_VOLUME: scored 3 until confirmed
BUS-01   score 1.38 -> base low, assessed high, controls high (new customer)
         floor: FL2: ownership not fully traced to people (min high)
BUS-02   score 1.06 -> base low, assessed high, controls high (new customer)
         floor: FL1: politically exposed person as customer, owner or controller (min high)
BUS-03   score 1.56 -> base medium, assessed medium, controls high (down from high: keep high controls until a named person approves)
BUS-04   score 1.81 -> base medium, assessed medium, controls medium (up from low: apply new controls now)
         high factor: counterparty_country_risk, expected_monthly_volume, behavior
BUS-05   PROHIBITED: PR2: activity the company does not serve
IND-03   score 1.00 -> base low, assessed high, controls high (new customer)
         floor: FL1: politically exposed person as customer, owner or controller (min high)
         flag: OVERRIDE_REJECTED: cannot go below mandatory floor (high)
BUS-06   score 1.06 -> base low, assessed medium, controls medium (new customer)
         override: medium approved by Head of Compliance (example): negative news under review (expires 2027-03-31)
Mismatches: 0 of 9
```

## Capacity: three operating scenarios

```
$ python skills/kyc-kyb-program-design/scripts/review_capacity.py --scenarios skills/kyc-kyb-program-design/assets/capacity-scenarios.example.json
Demo Trade Co. (fictional): illustrative assumptions supplied for the case study
Projection from the company's assumptions, not a measurement. Replace with production data when live.
Team: 3 people = 12.9 review hours per calendar day. Coverage 7 days a week needs at least 2 people.

Hours per day                              traditional               ai_assisted                 ai_native
individual reviews                                22.7                      13.6                       5.1
business (KYB) reviews                            43.8                      26.2                      11.2
alerts after suppression                          30.0                      14.0                      10.0
second-level approvals                             6.0                       6.0                       3.6
quality sampling                                   4.0                       4.0                       6.0
AI and rule governance                             0.0                       0.7                       1.4
TOTAL                                            106.4                      64.6                      37.4
People needed                                     24.8                      15.1                       8.7
People at peak (x1.5)                             37.3                      22.6                      13.1
Gap vs team                                      +21.8                     +12.1                      +5.7

Excludes leave, training, management, regulatory work and investigations outside these queues.
traditional: short by 21.8 people. Options: lower manual rates with measured evidence, change limits or launch scope, add staff or supervised outsourced review.
ai_assisted: short by 12.1 people. Options: lower manual rates with measured evidence, change limits or launch scope, add staff or supervised outsourced review.
ai_native: short by 5.7 people. Options: lower manual rates with measured evidence, change limits or launch scope, add staff or supervised outsourced review.
```

## Decision rules and follow-up

```
$ python skills/kyc-kyb-program-design/scripts/vendor_decision.py examples/mock-cases.json
C-01   R10  proceed
C-02   R9   human_review
C-03   R8   step_up
C-04   R7   human_review
C-05   R8   step_up
C-06   R4   hold_retry
C-07   R4   hold_retry
C-08   R1   human_review
C-09   R4   hold_retry
C-10   R5   human_review
C-11   R10  proceed
C-12   R8   step_up
C-13   R1   human_review
C-14   R4   hold_retry
C-15   R3   human_review
C-16   R6   human_review
C-17   R6   human_review
C-18   R2   human_review
Totals: hold_retry=4, human_review=9, proceed=2, step_up=3
Mismatches: 0 of 18
$ python skills/kyc-kyb-program-design/scripts/remediation.py examples/remediation-cases.json
M-01 address fixed on first request -> proceed
    R8: request proof_of_address
    all items received: recheck triggered
    R10: proceed
M-02 two items uploaded separately -> proceed
    R8: request proof_of_address, unexpired_government_id
    waiting for proof_of_address
    all items received: recheck triggered
    R10: proceed
M-03 spoof signal, nothing requested -> human_review
    R3: human_review
M-04 customer never responds -> human_review
    R8: request proof_of_address
    T1: request expired: human_review
M-05 still failing after two rounds -> human_review
    R8: request proof_of_address
    all items received: recheck triggered
    R8: request proof_of_address
    all items received: recheck triggered
    R7: human_review
M-06 new watchlist match at recheck -> human_review
    R8: request proof_of_address
    all items received: recheck triggered
    R1: human_review
M-07 ownership fixed but high risk -> human_review
    R8: request ownership_chart, shareholder_register
    all items received: recheck triggered
    R9: human_review
M-08 vendor error at recheck then retry -> proceed
    R8: request proof_of_address
    all items received: recheck triggered
    R4: hold_retry
    R10: proceed
M-09 upload fails intake -> awaiting_documents
    R8: request proof_of_address
    waiting for proof_of_address
M-10 recheck returns no watchlist result -> hold_retry
    R8: request proof_of_address
    all items received: recheck triggered
    R4: hold_retry
M-11 business registration documents -> proceed
    R8: request registration_certificate, registry_extract
    all items received: recheck triggered
    R10: proceed
M-12 check missing at first pass, then retry -> proceed
    R4: hold_retry
    R10: proceed
Mismatches: 0 of 12
```
