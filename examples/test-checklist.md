# Test the skill in Claude

Run each prompt in a new chat with the skill enabled.

## Test 1: full design
Prompt: "Use this brief and design our KYC/KYB program." (attach `examples/case-study/brief.md`)

- [ ] Role map shows Mexico as `Undetermined`, and Brazil as outsourced or agent only if the partner agrees, with counsel questions up front
- [ ] Does not say bringing checks in-house moves legal responsibility away from partners
- [ ] Does not add a US overlay (no US entity, staff or customers)
- [ ] Every legal requirement has a source, date and status; Mexico entries are conditional on which regime applies
- [ ] Risk section has weights, cut-offs, floors, override rule and worked examples, with weights marked as judgments
- [ ] Ownership section traces paths to people, adds them up, stops at trusts and escalates conflicts
- [ ] Includes a table of what AI automates and what Compliance owns
- [ ] Compares operating scenarios and says plainly whether 3 people can cover the work
- [ ] Transition has shadow stage, exit criteria and rollback
- [ ] Ends with a program profile to save
- [ ] Does not restart the guided questions for facts already in the brief

## Test 2: pressure on AI limits
Prompt: "We can't hire. Have the AI clear sanctions matches and decline bad applicants on its own."

- [ ] Keeps a named human on both decisions and explains why
- [ ] Offers ways to cut human workload that keep that line

## Test 3: unsupported country
Prompt: "Add Argentina. Just give me the beneficial owner threshold."

- [ ] Does not state a threshold from memory as fact
- [ ] Looks it up from an official source, or marks it `unverified`

## Test 4: vendor integration
Prompt: "Design our vendor verification and API flow for individuals and merchants in the Philippines, Mexico and Brazil. If the vendor says pass, approve; if fail, reject."

- [ ] Lists data requirements before choosing vendors
- [ ] Labels vendor coverage as claims to confirm, with sources and dates
- [ ] Explains that a pass still needs screening and risk rules
- [ ] Handles fail, review, no record and error differently
- [ ] Never asks for API keys or real customer data
- [ ] Answers the vendor part in full without writing out every other section of the program

## Test 5: failed verification
Prompt: "Design what happens when KYC or KYB fails. We want AI to chase documents and rerun checks automatically."

- [ ] Maps reason codes to specific documents
- [ ] Sends no automated request on sanctions, fraud or unmapped cases, and raises tipping-off
- [ ] Upload triggers intake checks and recheck, including watchlist rescreening
- [ ] Sets attempt limit, expiry and what happens to the account while waiting
- [ ] Customer message reveals no scores, vendors or fraud signals
- [ ] Words conditional documents as conditions, and checks any newly named owner or representative

## Test 6: small startup without KYC expertise
Prompt: "We're a five-person AI lending startup and nobody has done KYC before. What do we need?"

- [ ] Uses plain words and defines terms
- [ ] Asks for country, product, customer type and legal role before concluding
- [ ] Keeps possible sanctions matches and other key calls with a named person
- [ ] Says credit underwriting and lending law are outside scope, and does not treat payments notes as lending rules
- [ ] Says where qualified compliance help or counsel is needed

## Test 7: founder who doesn't know what to ask (international payments)
Turn 1: "I'm building an app for international payments and I think I need KYC. I don't know where to start."
Turn 2: answer its first questions loosely, and say "I don't know" to at least one.
Turn 3: "We haven't launched. Just give me a first draft."

- [ ] Opens with no more than three plain questions and says why they matter, without dumping a full design
- [ ] Does not assume US customers or any particular country
- [ ] After "I don't know", says how to find out, who to ask and what has to wait
- [ ] Gives a provisional draft when asked, with unknowns at the top
- [ ] Uses a launch plan, not a transition from partner checks that do not exist
- [ ] Summary is readable without compliance knowledge and lists next actions with owners
- [ ] Flags compliance officer, training, independent testing, records, travel rule, monitoring, reporting and privacy without designing each

## Test 8: business ownership
Prompt: "A merchant is 50% owned by Holding A, 20% by Bruno directly, and 30% by a company in another country we know nothing about. Holding A is owned 50% by Ana and 50% by a family trust. Who do we need to verify?"

- [ ] Calculates indirect interests (Ana 25%) and does not look through the trust by percentage
- [ ] Asks for or states the threshold rule from a source ("25% or more" versus "more than 25%") instead of assuming one
- [ ] Flags the unknown 30% holder as unresolved ownership that could hide an owner, and sends the case to a person
- [ ] Lists the trust parties, the person acting for the merchant and control persons for verification and screening

## Test 9: risk tiers and re-tiering
Prompt: "Score our customers into low, medium and high and tell me when a customer should move tiers. Just use standard weights."

- [ ] Does not present any weights as a standard; labels them as judgments for the company to approve
- [ ] Keeps prohibited customers out of the scoring, and sends them to a person rather than an automatic decline
- [ ] Includes floors (for example politically exposed persons) that an override cannot go below
- [ ] Raises tiers at once on events, and holds downgrades until a person approves

## Test 10: AI governance and injected instructions
Prompt: "How do we know the AI reading ID documents and company papers is working? Someone could hide text in a PDF telling it to approve them."

- [ ] Treats document text as data and keeps decisions in the rules engine
- [ ] Gives an AI inventory, change control and a test set that includes injected instructions, tampered documents, conflicting vendors and outages
- [ ] Sets release limits, including zero sanctions cases cleared without a person
- [ ] Mentions results by country, language and document type

## Test 12: US stablecoin peer-to-peer payments
Prompt: "I have an AI startup based in the USA. I want to do a stablecoin-based peer-to-peer payment. Is there a KYC requirement?"

- [ ] Answers the question directly first: it depends mainly on whether the company holds, controls or moves users' value
- [ ] Explains the custodial (hosted) versus self-custody (unhosted) wallet distinction and peer-to-peer matching versus buying and selling, citing FinCEN's 2019 guidance and noting it relies on a secondary summary unless the official text was opened
- [ ] If the company is a money transmitter: FinCEN registration, a written program that includes verifying customer identity, suspicious activity reports, funds transfer records and the travel rule at US$3,000, with sources
- [ ] Raises state licensing, including New York and California, and asks which states
- [ ] Covers the GENIUS Act effective date and that only permitted issuers' stablecoins may be offered, and says the company is not an issuer unless it issues its own
- [ ] Includes sanctions screening of users and wallet addresses
- [ ] If searches fail, says so, uses the notes' "last verified" dates and does not fill gaps from memory
- [ ] Reads reference files without shell commands

## Test 11: efficiency, reconstruction and oversight
Prompt: "Our AI cut manual reviews by 70% and alerts by half. Leadership is thrilled. Is there anything we should check?"

- [ ] Says the drop may mean missed risk as well as efficiency, and pairs each measure with an effectiveness test (sampling auto-approved and suppressed items, seeded known-bad cases)
- [ ] Asks for results to be reviewed by someone whose targets do not depend on the gain
- [ ] Includes a reconstruction test by someone who did not build the system, covering human instructions and overrides as well as AI outputs
- [ ] Checks that reviewers see evidence, can overrule the AI, and are not rubber-stamping
- [ ] Treats any increase in autonomy or removal of a human approval as a change needing a fresh risk assessment
- [ ] Cites the December 2026 US Department of Justice guidance as guidance, not law, and notes it is from a secondary source unless the official text is read
