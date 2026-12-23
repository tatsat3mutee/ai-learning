@include open/system-design

## An order to work in

You have 45 minutes and an open question. Without a plan, people spend 30 of them on a database. Here's one that works.

@old sd-ai Spend most of your time on 2, 3 and 4.

| Minutes | Step | You say something like |
|---|---|---|
| 0–5 | **Questions** | "Who uses it? What does a wrong answer cost?" |
| 5–10 | **Numbers** | "That's five requests a second at peak" |
| 10–15 | **How we'll know it works** | "200 real questions, and these three measures" |
| 15–30 | **The design**, simplest first | "Let me follow one request through" |
| 30–40 | **What breaks** | "The weakest point is…" |
| 40–45 | **What I'd do next** | "In week one I'd ship only…" |

Step 3 is where you stand out. Most candidates never say how they'd know that their system works. Talking about it *before* you draw changes the design, too.

Think aloud, and offer choices: "I could do A or B. I'd take A because of the traffic, and I'd change my mind if documents changed every minute." That sentence shows more than a perfect diagram.

## Design 1: an assistant over a million documents

**Questions first.** Who asks? *(Say: 5,000 employees.)* May everyone see everything? *(No.)* How fresh must it be? *(Within an hour.)* What if it's wrong? *(They check the source, so show it.)*

Two of those answers have already shaped the design: access rights inside the search, and citations.

**Numbers.** Let's compare this system with the next one.

@code design/numbers.py#numbers numbers.py: four numbers before any drawing

@run design/numbers.py

The first row says: small traffic, about 28 requests in progress at the busiest time. No exotic infrastructure is needed. The number "in progress" is simply arrivals per second × seconds each one takes. It's called **Little's law**, and interviewers enjoy it.

**How we'll know.** 200 real questions with the right document, including 30 that can't be answered and 20 where the asker lacks the rights. Measure: right passage in the top 5, answers supported by their source, wrong refusals. And one that must be zero: showing something the person may not see.

**The design.** Follow one document in, then one question through:

1. *In:* a change in a source starts a job. Extract the text, cut it at headings, attach title, owner, date and **who may read it**, index words and meaning.
2. *Question:* take the identity from the login. Rewrite the question using the chat.
3. *Search* by word and meaning, **filtered by rights**, merge, rerank 50 to 5.
4. *Answer* with exact quotes. Code checks the quotes.
5. *If the passages are weak:* say what was found and what's missing.
6. *Record* a trace, without personal details.

**What breaks?** Someone loses access, and the index doesn't know yet: update rights within minutes, and check once more before showing. A document contains a hidden instruction: there's no tool to misuse, and links in the output are limited. The provider is down: show the search results without an answer.

**What I'd ship first.** One department, one source, search with quotes. Read 50 real conversations in the second week, and decide then.

## Design 2: a coding agent

"Build an agent that fixes issues in our repositories."

**Questions.** Does it suggest or merge? *(Opens a pull request; people merge.)* Are there tests? *(Mostly.)* How long may it take? *(Minutes.)*

**Numbers.** Look at the last two rows of the table. Only 5,000 tasks a day, and **$288,000 a month**, because the agent sends its whole history again on every step. With the beginning cached, it's about $81,000. So in this design, cache-friendly context isn't an optimisation. It decides whether the product can exist.

**How we'll know.** 100 closed issues with their real fixes. Do the hidden tests pass? Did anything else break? Cost per *solved* issue, and how often it works in 5 tries of 5.

@old cap-agent The check after each change is what makes it trustworthy.

**The design.**

- *Tools:* list, search, read, edit, run tests. Few and clear.
- *A sandbox per task*: a fresh copy, no network except the package source, no secrets, limits on time and memory.
- *The loop*: look, change, run the tests, repeat. At most 40 steps, and a limit on money.
- *Context*: fixed things first, old output shortened, a notes file for the plan.
- *The end:* tests pass → pull request, with a summary of what was checked and what wasn't.

**What breaks?** It changes the *test* instead of the code: treat test files specially and show such changes clearly. Issues contain strangers' text: the sandbox has nothing worth stealing and nowhere to send it. It goes in circles: detect repeated calls. It looks right and isn't: a person reviews, and you track how often its work is reverted.

You've built nearly all of this in this book. Say so.

## Design 3: serve a model yourself

"Run an 8B model for 500 people at the same time."

@old cap-engine Every serving engine is a faster version of these five boxes.

**Questions.** How long are the conversations? *(About 4,000 tokens.)* What wait is acceptable? *(First word in a second.)*

**Numbers**, from the cache chapter: 128 KB per token × 4,000 = 0.5 GB per person. For 500 people that's 262 GB of notes, against 8 GB for the model at 8 bits. **The notes are 30 times larger than the model.** On 80 GB cards with about 64 GB free each, four are just too few, so five, plus one spare.

But are 500 people really *writing* at the same moment? They read and type. If one in five is waiting for an answer, it's 100 at once, and the notes of the others can be dropped and reread. That one question cut the hardware from six cards to two. **Always ask what "at the same time" means.**

**The rest:** an engine with continuous batching and prefix sharing, a router that sends people back to the card that has their notes, scaling by queue length, and an honest load test at 70% of the bend.

## When a cheap model is the right answer

Not every AI question needs a language model. "Decide in 100 ms whether a payment is fraud." That's a table of numbers and a tight time limit: boosted trees.

The interesting part is what comes after the model. Where do you draw the line?

@work case-stripe-radar The same scores, three different lines

@old case-stripe-radar The cost is lowest where missed fraud and blocked customers balance.

Same model in every row. Moving the line from 75 to 65 saves $28,500 on these payments. If annoying a good customer costs more, the best line moves back up. No better model needed, only a better question.

A language model can still help here, *behind* the fast one: explaining a decision to an analyst, or reading the messages in the few cases a person will review.

## Interview questions

??? How do you start an AI system design question?
With the user, the cost of a mistake, scale and limits. Then a rough calculation of traffic, tokens and money. Then how success will be measured. Only after that the design, simplest version first.

??? How would you add "I don't know" to an assistant?
Test questions without answers, a relevance check on the retrieved text, an instruction to state what's missing, and a hand-over to a person. I'd measure both wrong answers and wrong refusals, and choose the balance from what a mistake costs.

??? The interviewer says traffic grows 100 times. What changes?
I'd redo the numbers. Usually the model bill and rate limits come first, so caching, routing and perhaps self-hosting the busiest narrow task. The search index gets copies and is split. Evaluation, access rights and the overall shape stay.

??? How do you decide between one agent, a workflow and a single call?
A single call if one prompt can do it. A workflow if I can write the steps down. An agent when the steps depend on what's found. I'd start at the simplest and move up only when measurements show that it fails.

??? What are the most common mistakes in these interviews?
Drawing before asking. No numbers. Never saying how to measure success. Naming tools instead of explaining choices. Forgetting access rights, failure and cost. And defending the first idea when the interviewer offers new information.

??? You have one week to build a first version. What do you cut?
Everything that doesn't test the main risk. One source, one group of users, an API model, simple search, no agent. I'd keep citations, traces and a small test set, because they tell me what to build next.

## Exercises

??? 1. Do design 1 aloud, with a timer, in 20 minutes. Record it. Where did you lose time?
Most people overspend on the search index and skip measurement. The second try is always much better.

??? 2. Design a support agent that may issue refunds. What are the three most important questions?
How large may a refund be without a person? How does it know who's asking? What happens if it runs twice? The answers give you the approval limit, the rights and the request id.

??? 3. In `numbers.py`, add a voice assistant: 20,000 calls a day, 30 turns each, 2,000 tokens in and 60 out per turn. What dominates?
600,000 turns a day with 1.2 billion tokens in. Reading is nearly everything, so a cached prefix matters most, and it shortens the first word too.

??? 4. Take a system you've really built. Prepare to explain it in five minutes: the problem, one hard choice, one number that improved, one thing you'd do differently.
The last point is what experienced people listen for.

## In short

- Questions, numbers, measures. Then the drawing.
- Say how you'll know that it works, before you design it.
- Follow one request through from start to end.
- Ask what "at the same time" really means.
- Name the weakest point yourself, before they do.
- Ship the smallest thing that tests the biggest risk.

@files design/numbers.py

### Learn it another way

- Chip Huyen, [Building a generative AI platform](https://huyenchip.com/2024/07/25/genai-platform.html): how the pieces fit in a real company
- Eugene Yan, [Patterns for building LLM-based systems](https://eugeneyan.com/writing/llm-patterns/): well-explained choices with references
