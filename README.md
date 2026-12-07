# AI-Native KYC/KYB

Created by [Eric Mao](https://www.linkedin.com/in/ericrmao/), CAMS, a compliance leader with 15+ years across money transfer, banking and fintech payments.

**Your AI-native KYC and KYB program, from first rules to final decisions.**

Build a compliance function that scales with the business, not with headcount. This Claude skill helps founders and CTOs of small AI fintech startups design know-your-customer (KYC) and know-your-business (KYB) programs where AI does the routine work, written rules decide what happens, and people own the calls that matter. It works for US and international customer bases, including stablecoin and crypto payments, and it guides you in plain words if you don't know where to start.

*This is a personal project. It is not affiliated with or endorsed by any employer, and it contains no employer material. It is a design aid, not legal advice.*

## What you get

Describe your business and the skill drafts a program you can take to counsel, partners and engineers:

- **Who is responsible for checks** in each country and money flow, and a register of obligations with official sources and dates
- **A risk framework:** scored factors, tiers, mandatory floors, approved overrides, and the events that move a customer between tiers
- **Business ownership resolution:** every path traced to the people behind a company, indirect interests added up, trusts and gaps escalated
- **Verification by vendor API:** data requirements, vendor selection, fallback rules and an integration design with an evidence trail
- **An AI-native architecture:** what each AI component does, what the rules engine decides, and what is reserved for people
- **Automatic follow-up on failed checks:** document requests by reason code, then a recheck
- **Ongoing monitoring:** scheduled refresh, event triggers and behavior signals, without burying the team in alerts
- **AI governance:** an inventory with autonomy levels, change control, adversarial and permission tests, reconstruction tests, and efficiency measures paired with effectiveness tests
- **Operating economics:** traditional, AI-assisted and AI-native workloads compared against your team
- **A program profile** you can save and bring back, so you don't answer the same questions twice

## What AI automates and what Compliance owns

| Work | AI and rules engine | Named person |
|---|---|---|
| Sign-up, document reading, vendor checks | Automated | Samples quality |
| Business ownership graph | Builds it and flags gaps | Resolves the flags |
| Risk tier | Scores by the approved policy | Approves overrides and downgrades |
| Document requests and rechecks | Automated for fixable failures | Fraud and watchlist cases |
| Possible sanctions match | Prepares the evidence | Decides |
| Suspicious activity reports | Prepares the case | Decides and files |
| Declining or exiting a customer | Recommends | Decides |
| Changing rules, weights, prompts or models | Drafts and tests | Approves |

## How it works

```mermaid
flowchart LR
  A[Collect] --> B[Verify by API]
  B --> O[Trace ownership<br/>for businesses]
  O --> R[Score risk]
  R --> C{Rules engine}
  C -->|meets every rule| D[Proceed]
  C -->|fixable failure| E[AI requests documents]
  E --> F[Customer uploads]
  F -->|automatic trigger| B
  C -->|sanctions, fraud, high risk,<br/>unresolved ownership| H[Named person decides]
  C -->|error or missing| I[Hold and retry]
  I --> B
  D --> M[Monitor and re-tier]
  M --> R
```

AI reads, matches, traces and prepares. The rules engine applies the written, versioned policy. A language model is never the policy. This is the program the skill helps you design; the skill itself does not run it.

## Built for scrutiny of AI in compliance

On 3 December 2026 the US Department of Justice issued guidance on how prosecutors evaluate compliance programs that use AI, which it calls "Super Intelligence". It creates no new legal obligations, but it sets a clear bar, and the skill designs to it:

| Question | How the design answers it |
|---|---|
| What may the AI decide alone? | A permissions table and reserved human decisions, enforced outside the model |
| Do the safeguards work? | Adversarial and permission tests, seeded known-bad cases, release limits |
| Can decisions be reconstructed? | An append-only case record, including human instructions and overrides, and a quarterly reconstruction test by someone independent |
| Can people challenge the AI? | Reviewers see the evidence, have authority to overrule, and are checked for rubber-stamping |
| Are changes controlled? | Changes to models, prompts, rules, permissions or autonomy are independently assessed before release |
| Is efficiency hiding missed risk? | Every efficiency measure is paired with an effectiveness test |

The guidance applies to US prosecutions; for other companies it is good practice.

## Case study

[`examples/case-study`](examples/case-study) works through a fictional cross-border payments company in Mexico and Brazil with 2,000 applications a day and a three-person compliance team:

- [`brief.md`](examples/case-study/brief.md): the company
- [`sample-program-design.md`](examples/case-study/sample-program-design.md): the program the skill drafts
- [`simulator-output.md`](examples/case-study/simulator-output.md): ownership, risk tiers, capacity scenarios and decision rules run on made-up data

One finding: AI-native operation cuts the projected review workload by about two thirds compared with a traditional setup, but three people still cannot cover it at that volume. The design says so and lays out the options.

## Install

### From the Claude plugin directory

Once listed, open the plugin directory in Claude, find **AI-Native KYC/KYB** and select **Add**.

### Claude Code, from this repository

```bash
claude plugin marketplace add mydunee/ai-native-kyc-kyb
claude plugin install ai-native-kyc-kyb@ai-native-kyc-kyb
```

### Claude (web or desktop), manual upload

1. Download this repository and unzip it.
2. Compress the folder `plugin/skills/kyc-kyb-program-design` into a ZIP file.
3. In Claude, open **Customize > Skills**, click **+**, choose **Create skill**, then **Upload a skill**.
4. Upload the ZIP and make sure the skill is turned on.

Skills need code execution to be turned on.

### Claude Code, manual copy

From the repository folder:

```bash
mkdir -p ~/.claude/skills
cp -r plugin/skills/kyc-kyb-program-design ~/.claude/skills/
```

## Use

### Don't know where to start?

No compliance background needed. Try:

> I'm building [what your product does] and I think I need KYC. I don't know where to start. Ask me what you need, a few questions at a time.

"I don't know" is a fine answer. The skill is built to help you find out.

### Already have a product brief?

> Here is our product brief. Design our KYC/KYB program and tell me what blocks launch.

### A quick question

> I have an AI startup in the US and want to offer stablecoin peer-to-peer payments. Is there a KYC requirement?

### One part only

> A merchant is owned through two holding companies and a family trust. Who do we need to verify?

> How do we test the AI that reads ID documents before we rely on it?

In Claude Code you can also call it directly with `/kyc-kyb-program-design`.

## Try the simulators

The `simulators/` folder holds small scripts that apply the rules to made-up data. They are developer tools kept outside the plugin: the plugin itself contains only Markdown and JSON, and the skill works from the written rules. The scripts call no vendor, contact no customer and need only Python 3.10 or later.

```bash
S=plugin/skills/kyc-kyb-program-design
python simulators/ownership_graph.py $S/assets/ownership.example.json
python simulators/risk_tier.py $S/assets/risk-policy.example.json $S/assets/customers.example.json
python simulators/review_capacity.py --scenarios $S/assets/capacity-scenarios.example.json
python simulators/vendor_decision.py examples/mock-cases.json
python simulators/remediation.py examples/remediation-cases.json
```

The weights, thresholds and rates in the example files are illustrative. Replace them with your own approved figures.

## Tests

```bash
python -m pip install pytest
python -m pytest
```

The tests cover the decision rules, malformed vendor data, ownership arithmetic and edge cases (thresholds, trusts, circular ownership, conflicting sources), risk tiering, capacity math and the reference files. They run on every push through GitHub Actions. `examples/test-checklist.md` has prompts for testing the skill itself in Claude.

## Countries

Built for US and international customer bases. Starting notes cover:

- **United States:** whether a product makes the company a money transmitter (including custodial versus self-custody wallets and peer-to-peer models), FinCEN registration, anti-money laundering program, suspicious activity reports, funds transfer records and the travel rule, state licensing (with New York and California), the GENIUS Act for payment stablecoins, and sanctions
- **Philippines, Mexico and Brazil:** due diligence, beneficial ownership thresholds, risk grades, record keeping, virtual asset rules and rights over automated decisions

Each entry gives the provision, official source, dates, status and the date it was last verified; the few that rely on a secondary summary say so. For other countries and US states the skill researches official sources and marks anything unconfirmed. If research fails, it says so and works from the notes rather than from memory.

## Design principles

- **AI-first execution.** AI does the routine work at every step.
- **Policy-driven decisions.** Rules are written, versioned, tested and explainable.
- **Human accountability.** People make the reserved decisions and approve every rule or model change.
- **Sourced or marked unknown.** Legal requirements need an official source, a date and a status. Numbers are the company's own or labeled as assumptions.
- **No real personal data.** Use product descriptions and made-up cases.

## Limits

- A design tool with simulators, not a live KYC system. The simulators show the logic; they are not a production rules engine.
- Not legal advice. A qualified person must review and approve the output.
- Country notes focus on payments. Lending law and credit underwriting are not covered. US notes cover federal rules and two states; check every state you serve.
- Country notes were last verified 5 to 6 December 2026. Rules change; check the sources. The DOJ guidance entry relies on a law firm summary until the official text is read.
- Vendor names are examples, with no affiliation or endorsement.
- Do not enter real personal data, confidential employer material or confidential supervisory information.

## What's next

- Sanctions alert review (planned)
- AI decision testing (planned)

## About the author

Eric Mao is a compliance leader with 15+ years across money transfer, banking and fintech payments, including BSA/AML, sanctions, compliance testing and monitoring, and AI governance. He has been a Certified Anti-Money Laundering Specialist (CAMS) since 2011 and is bilingual in Mandarin. Connect on [LinkedIn](https://www.linkedin.com/in/ericrmao/).

## Privacy

The plugin declares no connectors and no remote servers, and it has no hooks. It collects and stores nothing.

What it runs: nothing. The plugin folder contains only Markdown instructions, JSON example data and an icon, with no scripts, hooks or connectors. Claude follows the written rules and shows its working. The Python simulators and tests in this repository are outside the plugin and are not installed with it.

What it may fetch: Claude may use web search, if you have it enabled, to check regulatory sources, and the skill says when it could not. Anything you give Claude is handled under your Claude plan's terms and privacy settings. Use invented or masked data when you try the examples.

## License

MIT. See [LICENSE](LICENSE).
