Most teams start evaluating by choosing a metric. That is backwards. You can't measure quality until you know how your system fails, and the only way to know is to **read what it actually did**. It is unglamorous, it takes an afternoon, and it is the most valuable habit in this whole part of the book.

## Read first, measure second

Take 50 to 100 real runs. If you haven't launched, write realistic questions, or have a few colleagues try to do their real work. Open each run and write one plain sentence about the **first** thing that went wrong.

The first, because errors cascade. If the search returned the wrong document, the answer will be wrong too, and the citation, and the tone. Fix the search and the rest often disappears.

Three rules keep the notes useful:

- **Describe, don't diagnose.** "Quoted the 2024 policy" is a fact. "Embedding problem" is a guess.
- **Don't start from a list of categories.** You will only find what you listed. Write freely, then group.
- **Stop when it gets boring.** When twenty runs in a row show nothing new, you have the picture.

If you can, have the person who knows the subject do the reading. An engineer sees a fluent answer. A billing expert sees that it's wrong.

## Turn notes into a ranking

Group the notes into a handful of names, then count.

@code evals/error_analysis.py#rank error_analysis.py: count, then split

@run evals/error_analysis.py

The headline, 70%, tells you nothing you can act on. The ranking does: two problems cause two thirds of all failures.

Then the split changes the story again. English passes 77% of the time and Hindi 42%, and all of the Hindi failures are "wrong document found". So the biggest problem isn't retrieval in general. It is retrieval **for Hindi questions against English documents**, which has a specific fix: translate the query first, or use a multilingual embedding model.

Notice also that `order/hi` has only four runs. That 50% is a hint, not a finding. The statistics chapter shows how little four runs can tell you.

### Decide what to do about each one

| Failure | First move |
|---|---|
| The instruction was never clear | Fix the prompt. No eval needed yet |
| Obvious bug in your code | Fix it, add an ordinary unit test |
| Happens often, hard to prevent | Write an automatic check and track it |
| Rare but serious (wrong refund, leaked data) | Write a check even if you saw it once |
| Rare and harmless | Leave it |

Most failures in a first round are of the first two kinds. Teams that build a grading system before reading often spend weeks measuring something a one-line prompt change would have fixed.

## Build your first eval set

Now turn what you learned into a fixed set of test cases. Each case needs an **input**, a **way to decide pass or fail**, and **tags** so you can split the results.

A first set of about 50 cases could be:

- **30 ordinary ones** in roughly the mix your users send.
- **10 from the failures you just found**, so each stays fixed.
- **5 that should be refused** or answered with "I don't know". Without these, a system that always answers looks perfect.
- **5 awkward ones**: typos, two questions in one, an empty message, a very long one.

Prefer real inputs. Questions invented by a model are tidy and polite and miss how people really write. If you must generate them, write the combinations yourself (language × topic × difficulty), have a model phrase each one, and read them all.

**Keep some back.** Split it: about two thirds to work with, one third you look at only before a release. If you tune against every case, you will slowly teach your prompt the answers, and the score will rise while real quality doesn't. It is the same mistake as testing a model on its training data.

**Never copy test cases into the prompt as examples.** It happens by accident all the time.

**Keep it alive.** Every real complaint becomes a case. A set that hasn't changed in six months is testing last year's product.

## Pass or fail, not 1 to 5

Score each case pass or fail. Scales feel richer, but two people rarely agree on what a 3 is, and nobody knows what to do about an average of 3.7. Forcing yes or no makes you say what good means.

If something has several parts, ask several yes/no questions: is it correct, does it cite a source, is it in the user's language?

## Interview questions

??? You join a team whose AI assistant "feels worse lately". What do you do in the first week?
Read. I'd pull about 100 recent runs, weighted towards complaints, and note the first thing that went wrong in each. Then group and count, and split by language, topic and date to see whether something changed on a particular day. That usually points at a cause: a model update, new documents, a new kind of user. Then I'd turn the top problems into a small eval set, so "feels worse" becomes a number we can watch.

??? How big should an eval set be?
Big enough for the decision. About 50 well-chosen cases will show large problems and are enough to begin. To tell 80% from 85% reliably takes several hundred, and more if you want to compare small groups. I start small, because reading 50 results carefully teaches more than skimming 1,000, and grow it from real failures.

??? Why not just use a public benchmark?
It measures general ability on someone else's task. It helps shortlist models but says nothing about your documents, users or rules. Popular ones may also have leaked into training data. Two models a point apart on a benchmark can be far apart on your work.

## Exercises

??? 1. In the output above, which single fix would you do first, and what would the overall pass rate become if it worked completely?
Wrong document for Hindi questions: 7 of 18 failures. If all seven passed, the total would be 49 of 60, or 82%. "Old policy quoted" is a close second with 5 and may be a quicker fix, since removing old files from the index could solve it in an hour. Size isn't the only thing that matters; effort counts too.

??? 2. Do it for real. Take 20 conversations you have had with any AI assistant and write one sentence on the first thing that went wrong in each.
There is no answer to check. Most people find that two or three patterns cover nearly everything, and that at least one was their own unclear request.

@files evals/error_analysis.py
