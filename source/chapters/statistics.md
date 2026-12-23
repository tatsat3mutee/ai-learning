You changed the prompt and the score went from 80% to 86%. Is it better? Perhaps. If you ran the *same* prompt twice, the score would move as well. This chapter gives you the few tools you need to tell a real improvement from luck, with no more maths than the job requires.

## Every score is a range

If a coin lands heads 6 times in 10, you don't call it unfair. An eval score is the same: a sample from all the questions you might have asked. Ask a different fifty and you'd get a different number.

@code evals/stats.py#interval stats.py: a range instead of a number

@run evals/stats.py

Look at the first block. The same 84% means "somewhere from 71% to 92%" on 50 questions, and "82% to 86%" on a thousand. **Report the range every time.** It ends a lot of pointless arguments.

To halve the width you need four times as many questions. That is why going from 50 to 200 helps so much and going from 1,000 to 1,200 hardly matters.

## Compare on the same questions

When you test two versions, use the same questions for both and look at each pair. Questions both get right, or both get wrong, tell you nothing about the difference. Only the ones that **changed** matter.

@code evals/stats.py#paired stats.py: count only what changed

The second block of the output has two cases with identical scores, 80 against 86.

- B **fixed 7 and broke 1**. Nearly every change was for the better. The p-value is 0.07: if the versions were truly equal, a split this uneven would turn up about 7 times in 100. Suggestive, not settled.
- B **fixed 16 and broke 10**. The same six-point gain, but it's churn. A split like that happens by luck a third of the time.

@widget ci

Same headline, very different evidence. So always report how many were fixed and how many were broken, and **read the broken ones**. If one of them is "leaked another customer's address", the average no longer matters.

### What a p-value is not

It isn't the chance that B is better. It answers a narrower question: *if there were no difference, how often would we see one this large?* Under 0.05 is a convention, not a law. For a harmless wording change, 0.10 may be plenty. For something you can't undo, ask for more.

## How many questions do you need?

The third block answers this before you spend the money. Telling 80% from 90% takes about 200 questions per version. Telling 80% from 82% takes about **six thousand**.

Two practical conclusions. With 50 cases you can find big problems but can't tune small ones, so stop debating two-point differences. And testing on the *same* questions usually needs far fewer, because it removes the noise of some questions simply being harder.

## Trying many versions fools you

The next result catches everybody once. Ten **identical** prompts, each with a true rate of 80%, scored on 100 questions each. The best one averages about 86%.

Nothing improved. You picked the luckiest. The more versions you try, the bigger this false gain. The defence is simple: choose the winner on one set of questions, then measure it **once** on questions you kept back. Expect the score to drop. That lower number is the honest one.

## Agents: once is not enough

An agent can solve a task on Monday and fail it on Tuesday. So run each task several times and ask which question you care about:

- **At least one of k tries works** (pass@k). Right when you can check results and keep a good one, as with code that has tests.
- **All k tries work** (pass^k). Right when a customer gets whatever happens the first time.

The last line of the output shows how harsh the second is. An agent that works 90% of the time gets five in a row only 59% of the time. To reach 90% on five in a row you need 98% on each.

Runs of the same task aren't independent questions. Twenty tasks run five times each is not a hundred tasks. Work out one result per task first, then calculate the range over tasks.

## Interview questions

??? Version B scores 86% and A scores 80% on 100 questions. Do you ship B?
Not from that alone. I'd look at the pairs: how many B fixed and how many it broke. If it fixed 7 and broke 1 I'd lean yes and add more questions to confirm. If it fixed 16 and broke 10 it's mostly noise. Either way I read the broken ones, check important groups separately, and look at cost and speed.

??? How do you explain a confidence interval to a manager?
"We tested 50 cases and got 84%. If we tested thousands, the true figure would probably be between 71% and 92%. So I can say it's better than the old 60%, but I can't say it's better than the other version at 80%." Then I say what it would take to know: roughly how many more cases, and how long.

??? You tried 25 prompts and the best gained 5 points. Your reaction?
Suspicion. With that many tries on a modest set, several points can come from luck. I'd take the best two or three and the original, run them once on questions we haven't used, and believe that result.

## Exercises

??? 1. An agent passes 45 of 50 tasks. A colleague says "it's 90% reliable". What would you say?
On 50 tasks, 45 passes gives a range of about 79% to 96%. And if a user needs it to work five times in a row, 90% each time means only 59% overall. So: "probably between 79% and 96% per task, and we need more tasks before promising anything."

??? 2. B fixed 9 questions and broke 0. Work out the p-value by hand.
If there were no difference, each change would be a coin flip. Nine heads in a row has probability 1 in 512. Doubled, because it could have gone either way, that is 2 ÷ 512 = 0.004. Strong evidence, from only nine changed questions.

### Learn it another way

- Josh Starmer, [Confidence intervals, clearly explained](https://www.youtube.com/watch?v=TqOeMYtOc1w) (video): built by resampling, as in this chapter
- Josh Starmer, [Using bootstrapping to calculate p-values](https://www.youtube.com/watch?v=N4ZQQqyIf6k) (video): the next step, with no formulas

@files evals/stats.py
