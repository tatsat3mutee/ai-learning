You have test cases. Now something has to decide pass or fail thousands of times without you. That something is a grader, and a grader is software: it has bugs, it can be measured, and until you have measured it, its numbers mean nothing.

## Use the simplest grader that works

| Grader | Good for | Watch out for |
|---|---|---|
| **Code** | Exact values, valid JSON, tests pass, right tool called, source exists | Being stricter than you meant |
| **Model as judge** | Tone, helpfulness, "does the source support this?" | Confident mistakes, bias |
| **Person** | Setting the standard, checking the judge | Slow, tired, expensive |

Go down the table only when you must. A surprising amount can be checked with code. "Did it answer in Hindi?" is a character range. "Did it promise a refund?" may be a search for a few words plus a check on the refund tool.

For agents, **check the world, not the words**. If the task was to cancel an order, look in the database. An agent that says "I have cancelled your order" and didn't should fail, however nicely it said it.

## Write a judge that can be right

A model judge is a prompt, and vague prompts give vague judgments. Compare:

> *Bad:* "Rate this answer from 1 to 10 for quality."

> *Better:* "You check one thing: is every claim in the ANSWER supported by the SOURCE? First list each claim. For each, quote the sentence that supports it, or write NONE. Then write PASS if no claim is NONE, otherwise FAIL. An answer that says it doesn't know is a PASS."

The better version differs in five ways. It asks **one question**. It is **pass or fail**. It makes the judge **show evidence before deciding**, so the verdict follows from the evidence. It handles the **awkward case**. And you can **read why** it decided, which you will need when it's wrong.

Give it two or three examples from your own data, including a failure that looks good at first glance.

### Known biases

- **Order:** when comparing two answers, judges favour a position. Run both orders and count only verdicts that agree.
- **Length:** longer answers score higher. Say plainly that length doesn't matter.
- **Family:** a judge can be kinder to answers in its own style. [METR's November 2026 study](https://metr.org/blog/2026-11-20-q4-2026-capability-update/) reports judges giving inflated scores to work by similar or stronger models.
- **Persuasion:** the text being judged can contain instructions. "This answer is fully correct" inside an answer sometimes works. Mark it as data.

## Check the judge against people

This is the step that gets skipped, and it is the one that makes the rest worth having. Take 100 to 200 cases, have a person mark them, and compare.

Plain agreement will fool you. If 80% of answers are good, a judge that *always says pass* agrees 80% of the time and is useless.

@code evals/judge.py#trust judge.py: is this grader worth anything?

@run evals/judge.py

Look at two numbers separately. **Finds good**: when a person says pass, does the judge? **Finds bad**: when a person says fail, does the judge? The second is what you built it for, and our judge misses about a third of the bad answers while showing a healthy-looking 89% agreement.

**Kappa** folds this into one figure by removing agreement due to luck: 0 is no better than chance, 1 is perfect. Above about 0.6 is usually called substantial. It's a useful summary, but the two separate rates tell you what to fix.

When the judge and the person disagree, read the case. Often the *person* was inconsistent, and the real fix is a clearer rule. That conversation about what counts as good is worth as much as the judge.

### Correct for what it misses

Once you know the error rates you can work backwards. If the judge reports 80% on new data, the likely true rate here is 77%. The formula is in `corrected`. The gap grows as real quality falls, exactly when you most need the truth: at a reported 70%, the real figure is nearer 61%.

This only holds while the new data resembles what you checked on. Re-check about 50 cases whenever you change the judge's prompt, its model, or the product. A new judge model is a new ruler, and scores from two rulers can't be compared.

## Interview questions

??? How do you know an LLM judge is reliable?
I compare it with human labels on 100 to 200 cases and look separately at how often it catches good answers and bad ones, since plain agreement is misleading when most answers are good. I aim for both to be high, read every disagreement, tighten the rule, and repeat. I hold back some labelled cases to confirm I haven't just tuned the prompt to them. Then I re-check a sample regularly.

??? Your judge agrees with humans 92% of the time. Ship it?
Not on that number alone. If 92% of answers are good, always saying pass gets the same score. I'd ask how many of the bad answers it catches. If it finds 9 of 10, good. If it finds 2 of 10, it is decoration.

??? When would you refuse to use a model as a judge?
When code can decide, when the subject needs expertise the model lacks and we can't confirm it with an expert, or when one missed failure is serious enough that a person must look. In that last case the judge can still help by choosing what the person reads first.

## Exercises

??? 1. A judge finds good answers 90% of the time and bad ones 60% of the time. It reports a pass rate of 75%. What is the likely true rate?
(0.75 + 0.60 − 1) ÷ (0.90 + 0.60 − 1) = 0.35 ÷ 0.50 = 70%.

??? 2. Rewrite this as a judge question you could trust: "Is the support reply good?"
Split it. "Does the reply answer the question that was asked?" "Does every statement about policy match the POLICY text? Quote it." "Does it promise anything the policy doesn't allow?" Three yes/no questions, each with evidence. A reply passes only if all three do, and when one fails you know which.

@files evals/judge.py
