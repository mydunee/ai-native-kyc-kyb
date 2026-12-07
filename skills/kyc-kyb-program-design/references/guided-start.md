# Guided start

Use this when the request is short or vague, when the user has little compliance background, or when they answer "I don't know". Skip questions that a brief or earlier message already answers.

## How to run it

- Ask two or three questions per message, then wait.
- Use everyday words. If a compliance term is unavoidable, define it.
- Say in one line why each question matters.
- Offer an example answer or simple choices.
- Accept "I don't know" and "not decided" as answers.
- After each round, play back what you understood so the user can correct it.
- Ask for descriptions only, never real customer data.
- If the user wants a draft now, give a provisional one with the unknowns at the top. Do not keep them in an interview.

## Opening

Say that no compliance knowledge is needed, that you will ask a few questions at a time, and that "I don't know" is fine. Then ask the first round.

## Questions

| Round | Ask in plain words | Why it matters |
|---|---|---|
| 1 | What can someone do in your product? | Different activities bring different rules |
| 1 | Which countries are your customers in, and which are next? Are they people, businesses or both? | Rules differ by country, and a business means checking who owns and controls it |
| 1 | If you are in the US or have US customers: which states? Does your app ever hold or control customers' money or crypto, even for a moment? | In the US, whether you hold or move value decides whether you are a money transmitter, and each state licenses separately |
| 2 | Walk through one payment: who sends it, who touches the money on the way, who receives it? Can your company hold, move or freeze it? | This helps establish who is legally responsible for the checks |
| 2 | Is crypto or a stablecoin involved? If so, who controls the keys that can move it? | Holding customer assets can change which rules apply |
| 3 | Where is your company registered, and where does your team work? | Rules of those places can apply even with no customers there |
| 3 | Which other companies help move money or check identity, what does each check today, and who holds a license or registration? | Partners may hold the legal duty and set requirements by contract |
| 4 | Are you live? How many sign-ups a day do you have or expect? | This sizes the review work and picks a launch or transition plan |
| 4 | Who will decide the cases software should not, and in which languages? Is there anyone you will not serve? What tools do you use? | Key calls need a named, qualified person |
| 4 | If business customers sign up: how are they usually owned, through other companies or trusts? | Tracing owners through layers is the hardest part of business checks |

## When the answer is "I don't know"

Say that is fine. Give one way to find out, who to ask, and what has to wait. Then carry on with the other questions.

| Unknown | How to find out | Who to ask | What waits on it |
|---|---|---|---|
| Who holds or can move the money | Trace one test payment step by step and read partner contracts | Engineer, partners | Role map |
| Whether a license is needed or held | Check company records, partner licenses and the regulator's public register | Lawyer | Role map, obligation register |
| What a partner checks today | Read the contract; ask for their rules, result codes and known failures | Partner's compliance contact | Data requirements, transition |
| Where the company or its parent is registered | Read the formation documents | Founder, lawyer | Home-country rules |
| Who controls wallet keys | Ask whether the company can sign a transfer without the customer | Engineer, wallet provider | Wallet model, screening |
| Volumes | Use product analytics; before launch, write a low, expected and high guess and label it | Product | Capacity |
| Which country comes next | Make it a business decision; design the first launch country first | Founder | Obligation register |

Do not fill an unknown with a quiet assumption. Where the design depends on it, show the branches or take the more cautious one, and label it provisional.

## Play back before designing

Give four short lists: what I understand, what we still don't know, what that blocks, and the next step.

## Program profile

Close a full design with the program profile from `templates.md`, and tell the user they can save it and paste it at the start of a later conversation so they do not have to answer the same questions again. If a user starts with a saved profile, play it back in a few lines, ask what has changed, and go straight to what is missing. Never put real customer data in a profile.
