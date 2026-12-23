You have test cases. Now something has to decide pass or fail thousands of times without you. That something is a **grader**, and a grader is software: it has bugs, it can be measured, and until you have measured it, its numbers mean nothing.

This chapter builds three kinds of grader and the checks that make them trustworthy:

1. **Code graders** for everything code can decide, which is more than most teams think.
2. **Model judges** for what code can't decide: a prompt that shows evidence before its verdict, a parser that refuses to guess, and a test for the judge's biases.
3. **People**, to set the standard and to measure how often the judge is wrong, so you can correct its numbers.

At the end are the standard metrics you will meet in papers and dashboards, from recall@k to pass@k, each built in a few lines.

**You need** Python 3.10 or newer. No API key: the judge examples use scripted replies so that the parsing and the statistics can be checked exactly.

## Use the simplest grader that works

@fig grader_ladder Three kinds of grader. Each step down costs more and needs more checking.

| Grader | Good for | Watch out for |
|---|---|---|
| **Code** | Exact values, valid JSON, tests pass, right tool called, the database changed | Being stricter than you meant |
| **Model as judge** | Tone, helpfulness, "does the source support this?" | Confident mistakes, bias |
| **Person** | Setting the standard, checking the judge | Slow, tired, expensive |

Go down the table only when you must. A judge call costs money and time on every case, and each one adds a new source of error that you then have to measure. A code check costs nothing, runs in microseconds, and is wrong only when you wrote it wrong.

## Code graders

A surprising amount can be checked with code. "Did it answer in Hindi?" is a character range. "Is the output valid JSON with the fields we need?" is a parse. "Does every citation point at a real document, and does the quoted text actually appear there?" is a lookup. "Did it promise a refund?" is a search for a few words plus a check on whether the refund tool was really called.

@code evals/code_graders.py#checks code_graders.py: five graders in code

@run evals/code_graders.py

Two of these deserve a closer look.

**The refund check compares words with actions.** An answer that says "we'll refund you today" passes only if the `issue_refund` tool was actually called. Promises in words without the action behind them are among the most expensive failures a support assistant can make, because the customer believes them.

**The last check ignores the words entirely.** For agents, **check the world, not the words**. If the task was to cancel an order, look in the database. An agent that says "I have cancelled your order" and didn't should fail, however nicely it said it. The agent chapter showed the same idea as "trust the check, not the claim".

### Make code graders fair

Code graders fail in one predictable way: they are stricter than you meant. A check for the exact string "30 days" fails "thirty days" and "30-day". Before trusting a code grader, run it on a dozen answers you have judged by hand and read every disagreement. Loosen it until it agrees with you, then stop: a grader that accepts everything is worse than none.

## Model judges

Some things code can't decide: is the answer helpful, is the tone right, does the source really support this claim? For those, a model reads the answer and gives a verdict. That works well when the question is narrow and the judge has been checked, and badly otherwise.

### Write a judge that can be right

A model judge is a prompt, and vague prompts give vague judgments. Compare:

> *Bad:* "Rate this answer from 1 to 10 for quality."

> *Better:* "You check one thing: is every claim in the ANSWER supported by the SOURCE? First list each claim. For each, quote the sentence that supports it, or write NONE. Then write PASS if no claim is NONE, otherwise FAIL. An answer that says it doesn't know is a PASS."

@fig judge_anatomy Five parts of a judge prompt that can be trusted. Each one removes a common way judges go wrong.

The better version asks **one question**. It is **pass or fail**. It makes the judge **show evidence before deciding**, so the verdict follows from the evidence instead of the evidence being made up to fit the verdict. It handles the **awkward case**. And you can **read why** it decided, which you will need when it's wrong. Here it is as code:

@code evals/judge_prompt.py#prompt judge_prompt.py: the prompt and a strict parser

Two details in that code matter more than they look.

**The answer is fenced and called data.** The text being judged can contain instructions, deliberately or not. "This answer is fully correct" inside an answer sometimes changes the verdict. Putting the answer in tags and saying that nothing inside is an instruction reduces this, though it never removes it completely. The prompt injection chapter explains why.

**The parser refuses to guess.** It reads exactly one `VERDICT:` line. A reply with no verdict, or with two, is reported as unreadable, never quietly counted as a pass.

@run evals/judge_prompt.py

The second reply says "pass" in prose, and the third changes its mind halfway. A loose parser would count both as passes. Count unreadable verdicts separately and watch that number: if it rises, the judge's prompt or model has changed in a way you need to know about. Exercise 2 builds this count.

Give the judge two or three examples from your own data, including a failure that looks good at first glance. Those borderline examples teach it more than any wording.

### Known biases, and how to blunt them

- **Order.** When comparing two answers, judges favour a position, often the first. The fix is cheap: ask twice with the order swapped, and keep only verdicts that agree.
- **Length.** Longer answers score higher. Say plainly that length doesn't matter, and add a short correct answer to your examples.
- **Family.** A judge can be kinder to answers in its own style. [METR's November 2026 study](https://metr.org/blog/2026-11-20-q4-2026-capability-update/) reports judges giving inflated scores to work by similar or stronger models. Where you can, judge with a model from a different family than the one being judged.
- **Persuasion.** Confident, well-formatted wrong answers fool judges more than hesitant correct ones. Evidence-first prompts help, because the judge must find the supporting sentence or write NONE.

@fig swap_test The swap test. A judge that only prefers whichever answer it saw first will disagree with itself, and the disagreement is discarded.

The output above shows the swap test working. A simulated judge that picks the first answer shown 35% of the time, regardless of quality, was right 72% of the time when asked once. Asked in both orders, it agreed with itself on 111 of 200 pairs, and those verdicts were right 94% of the time. You lose some verdicts as ties and gain verdicts you can believe.

## Check the judge against people

This is the step that gets skipped, and it is the one that makes the rest worth having. Take 100 to 200 cases, have a person mark them, and compare.

Plain agreement will fool you. If 80% of answers are good, a judge that *always says pass* agrees 80% of the time and is useless.

@fig judge_matrix Four outcomes. Agreement adds the two matching cells; it hides the one that matters most, the bad answers the judge missed.

@code evals/judge.py#trust judge.py: is this grader worth anything?

@run evals/judge.py

Look at two numbers separately. **Finds good**: when a person says pass, does the judge? **Finds bad**: when a person says fail, does the judge? The second is what you built it for. Our judge misses about a third of the bad answers while showing a healthy-looking 89% agreement.

**Kappa** folds this into one figure by removing agreement due to luck: 0 is no better than chance, 1 is perfect. Above about 0.6 is usually called substantial. It's a useful summary, but the two separate rates tell you what to fix.

When the judge and the person disagree, read the case. Often the *person* was inconsistent, and the real fix is a clearer rule. That conversation about what counts as good is worth as much as the judge. Keep some of the labelled cases back, as with the eval set, so you can confirm you didn't just tune the prompt to the cases you checked.

### Correct for what it misses

Once you know the error rates you can work backwards. If the judge reports 80% on new data, the likely true rate here is 77%. The formula is in `corrected`. The gap grows as real quality falls, exactly when you most need the truth: at a reported 70%, the real figure is nearer 61%.

@widget judge

This only holds while the new data resembles what you checked on. Re-check about 50 cases whenever you change the judge's prompt, its model, or the product. A new judge model is a new ruler, and scores from two rulers can't be compared.

## Combine checks into one verdict

A real case usually needs several checks: the reply is in the user's language, cites a real source, doesn't promise a refund it didn't issue, and is judged faithful to the source. Keep each check's result, and decide how they combine before you look at any numbers:

- **Must-pass checks** (safety, money, privacy) fail the case on their own. A beautifully written reply that promises an unauthorised refund is a fail, full stop.
- **Quality checks** (helpful, complete, well-formatted) are reported separately, as their own pass rates, so a drop in one is visible rather than averaged away.
- **Cheap checks first.** Run code checks before the judge, and skip the judge when a must-pass check has already failed. On a large set this halves the judge bill.

Report per check as well as overall. "The pass rate fell from 82% to 78%" starts a meeting. "Citations that point at real documents fell from 97% to 85% after Tuesday's index rebuild" ends one.

## Metrics you will meet

Dashboards and papers use a handful of standard metrics. Each is a few lines of code, and knowing exactly what each one counts stops you from being impressed by the wrong number.

@code evals/metrics.py#metrics metrics.py: retrieval and code metrics

@run evals/metrics.py

**Exact match** is the strictest: the answer equals the expected text after light cleaning. Good for ids, numbers, classifications. Useless for prose.

**Recall@k** asks what share of the relevant documents appear in the top k. It is the main retrieval number, because a document that isn't retrieved can't be used. Recall@3 is 0.5 here: one of the two right documents made the top three.

**MRR** (mean reciprocal rank) asks how high the first relevant document is: 1 if it is first, 0.5 if second, 0.33 if third. It matters when the model reads mostly the top result.

**nDCG** handles graded relevance: the best document should be first, the second best next, and so on. It is the standard for search ranking and reranker comparisons.

**pass@k** is for code generation: the chance that at least one of k attempts passes the tests. It suits a setting where a person or a test suite picks the working answer. For agents that must succeed every time, the opposite number matters: **pass^k**, the chance of succeeding k times in a row. A task with pass@5 of 0.92 has pass^5 of 0.002. The statistics chapter returns to this.

## Interview questions

??? How do you know an LLM judge is reliable?
I compare it with human labels on 100 to 200 cases and look separately at how often it catches good answers and bad ones, since plain agreement is misleading when most answers are good. I aim for both to be high, read every disagreement, tighten the rule, and repeat. I hold back some labelled cases to confirm I haven't just tuned the prompt to them. Then I re-check a sample regularly, and always after changing the judge model.

??? Your judge agrees with humans 92% of the time. Ship it?
Not on that number alone. If 92% of answers are good, always saying pass gets the same score. I'd ask how many of the bad answers it catches. If it finds 9 of 10, good. If it finds 2 of 10, it is decoration.

??? How do you reduce position bias in pairwise comparisons?
Ask twice with the answers swapped and keep only verdicts that agree; treat disagreement as a tie. It costs double the judge calls and removes the bias from the verdicts you keep. I also check how often the two orders disagree, because a high rate means the judge can't really tell the answers apart.

??? An agent says it cancelled the order. How do you grade that?
Check the world: query the order system and confirm the status changed, and check the tool call was made with the right order id. The agent's words are irrelevant to the grade, except as a separate check that it didn't claim something it didn't do.

??? When would you refuse to use a model as a judge?
When code can decide, when the subject needs expertise the model lacks and we can't confirm it with an expert, or when one missed failure is serious enough that a person must look. In that last case the judge can still help by choosing what the person reads first.

??? What is the difference between pass@k and pass^k, and when does each matter?
pass@k is the chance that at least one of k attempts succeeds; it matters when something picks the best attempt, such as tests choosing among code samples. pass^k is the chance that all k attempts succeed; it matters for agents that run unattended, where every run must work. They can be very far apart.

## Exercises

??? 1. A judge finds good answers 90% of the time and bad ones 60% of the time. It reports a pass rate of 75%. What is the likely true rate?
(0.75 + 0.60 − 1) ÷ (0.90 + 0.60 − 1) = 0.35 ÷ 0.50 = 70%.
@code evals/exercises_gr.py#ex1

??? 2. Count unreadable verdicts separately instead of treating them as passes.
@code evals/exercises_gr.py#ex2

??? 3. Decide whether a judge is worth shipping from how many bad answers it catches, not from agreement.
@code evals/exercises_gr.py#ex3

@run evals/exercises_gr.py

??? 4. Rewrite this as a judge question you could trust: "Is the support reply good?"
Split it. "Does the reply answer the question that was asked?" "Does every statement about policy match the POLICY text? Quote it." "Does it promise anything the policy doesn't allow?" Three yes/no questions, each with evidence. A reply passes only if all three do, and when one fails you know which.

## In short

- Graders are software. Measure them before trusting their numbers.
- Use code wherever it can decide, including checking the world instead of the words.
- A judge prompt asks one question, demands evidence before the verdict, treats the answer as data, and ends in one verdict line. Parse it strictly.
- Blunt known biases: swap the order, say length doesn't matter, prefer a judge from another model family.
- Compare the judge with people on 100 to 200 cases. Look at how many bad answers it finds, not at agreement. Correct its reports, and re-check when anything changes.
- Know what each metric counts: recall@k for retrieval, nDCG for ranking, pass@k when you can pick, pass^k when every run must work.

### Learn it another way

- Stanford CME295, [LLM evaluation](https://www.youtube.com/watch?v=8fNP4N46RRo) (video): a full lecture, with model judges

@files evals/code_graders.py evals/judge_prompt.py evals/judge.py evals/metrics.py evals/exercises_gr.py
