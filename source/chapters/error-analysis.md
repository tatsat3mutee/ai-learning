Most teams start evaluating by choosing a metric: accuracy, a judge score, a benchmark. That is backwards. You can't measure quality until you know how your system fails, and the only way to know is to **read what it actually did**. It is unglamorous, it takes an afternoon, and it is the most valuable habit in this whole part of the book.

This chapter is the process from first run to first eval set:

1. Record runs so they can be read.
2. Choose which runs to read, because complaints show only a fraction of the failures.
3. Write down the first thing that went wrong in each, then group and count.
4. Split the counts until they point at a fix.
5. Turn what you learned into a small, tagged, fixed set of test cases, with a part held back.

@fig ea_cycle Error analysis is a loop. Run it again after every real change: a new model, new documents, a new kind of user.

**You need** Python 3.10 or newer. The examples use 80 simulated runs of a customer support assistant that answers questions from policy documents and can look up orders. The numbers are repeatable, and the patterns are the ones real systems show.

## Record runs so they can be read

You can't read what you didn't keep. Before any evaluation, make sure every run leaves a record with enough in it to answer "why did it do that?" a week later. For an assistant like ours, one record per run holds:

- **The input**: the question, the language, who asked, which version of the prompt and model answered.
- **What was retrieved**: document ids, their dates and languages, in the order the model saw them.
- **What the agent did**: every tool call with its arguments and result.
- **What came out**: the answer, its length, how long it took, what it cost.
- **What the user did next**: thumbs up or down, a follow-up question, a complaint ticket.

@code evals/traces.py#trace traces.py: what one run records

@run evals/traces.py

In production these records are traces, and the monitoring chapter shows how to collect them with OpenTelemetry. For now the point is simpler: if your logs only hold the final answer, you can see that something went wrong but never where.

## Choose which runs to read

The obvious plan is to read the complaints. It is not enough, and the numbers show why:

@code evals/review.py#sample review.py: complaints, the slowest, and a random sample

@run evals/review.py

Of 34 failures, users complained about seven. The other 27 failed silently: the user got a wrong answer, didn't notice or didn't bother, and left. If you read only complaints you see a fifth of the problem, and a biased fifth, because people complain about some kinds of mistake far more than others.

So read three kinds of run together:

- **Every complaint**, because each one is a real person who was let down.
- **The extremes**: the slowest, the longest, the most expensive. Extremes are often loops, retries and confusion.
- **A random sample of the rest.** This is where silent failures live, and it is the only part that tells you what normal looks like.

Thirty to fifty runs is a good first pass. Stop when twenty runs in a row show nothing new.

### Make each run quick to judge

Reading goes faster when each run fits on one card: the question, what was found, which tools ran, and space for one note. Spend a few minutes building this view, or use the trace viewer in your observability tool. It decides whether reviewing 50 runs takes an afternoon or a week.

@code evals/review.py#card review.py: one run on one card

If you can, have the person who knows the subject do the reading. An engineer sees a fluent, well-formatted answer. A billing expert sees that it quotes last year's refund window.

## Write down the first thing that went wrong

Open each run and write one plain sentence about the **first** thing that went wrong. Three rules keep the notes useful:

- **Describe, don't diagnose.** "Quoted the 2024 policy" is a fact. "Embedding problem" is a guess, and guesses send you to the wrong fix.
- **Don't start from a list of categories.** You will only find what you listed. Write freely, then group. Researchers call this open coding, and it works because failures in a new system are rarely the ones you expected.
- **The first problem, not every problem.** Errors cascade. If the search returned the wrong document, the answer will be wrong too, and the citation, and maybe the tone.

@fig first_failure One run, three notes. Only the first is the cause.

The last rule changes the result more than you might expect. Here are the same failed runs counted two ways:

@code evals/error_analysis.py#cascade error_analysis.py: every symptom against the first problem

The output is at the bottom of the next run. Counting every symptom makes "answer wrong" the top problem, which suggests rewriting the prompt. Counting only the first problem shows that most bad answers were caused upstream, by retrieval and stale documents. A prompt fix would have treated the symptom and left the cause.

### Where failures happen

It helps to place each note on the path a request takes through the system. Most assistants have the same five stages:

@fig failure_map Five stages, with a note from our reading at each one. Fix from the left: an early mistake causes later ones.

For agents, add two more kinds of note: **planning** (it did steps in a silly order, or never stopped) and **tool use** (wrong tool, wrong arguments, ignored the result). The agent evaluation chapter builds checks for each.

### Reading an agent's run

An agent run is longer than a single answer, so read it in a fixed order or you will drown in it:

1. **The end first.** Did the task get done, judged by the world (the file changed, the order was cancelled), not by the agent's last message?
2. **The first wrong step.** Walk forward from the start and stop at the first step that a careful person would not have taken. That step is the note.
3. **What the agent knew at that moment.** Was the information it needed in the context, or had it been cut, never fetched, or fetched wrong? This separates a reasoning failure from a context failure, and they have different fixes.
4. **How it ended.** Done, out of turns, out of money, stuck repeating itself, or stopped by a check? The agent loop chapter named these exits; count them too.

Agent notes cluster into a few families: it misread the task, it planned badly, it called the wrong tool or the right tool with wrong arguments, it ignored what a tool returned, it lost something the context should have held, or it claimed success without checking. Most teams find that the last two dominate, which is why the context and tools chapters spend so long on them.

## Group, count and split

When you have 30 to 50 notes, group them into a handful of plain names and count. Keep the names concrete: "wrong document for Hindi questions" is better than "retrieval issue".

@code evals/error_analysis.py#rank error_analysis.py: count, then split

@run evals/error_analysis.py

The headline, 70% passing, tells you nothing you can act on. The ranking does: two problems cause two thirds of all failures.

Then the split changes the story again. English passes 77% of the time and Hindi 42%, and all of the Hindi failures are "wrong document found". So the biggest problem isn't retrieval in general. It is retrieval **for Hindi questions against English documents**, which has a specific fix: translate the question before searching, or use an embedding model trained on many languages.

Always split by at least these:

- **Language and region.** Averages hide whole groups of users.
- **Topic or task type.** A system can be excellent at refunds and poor at orders.
- **Date.** If failures jump on one day, something changed that day: a model update, a new batch of documents, a new prompt.
- **Customer or tenant**, for business products. One large customer with unusual data can sink the average.

Notice that `order/hi` has only four runs. That 50% is a hint, not a finding. The statistics chapter shows how little four runs can tell you; for now, treat any group under about 20 runs as a question to investigate, not an answer.

### Decide what to do about each one

Not every failure needs an eval. Many need a fix and nothing else:

| Failure | First move |
|---|---|
| The instruction was never clear | Fix the prompt. No eval needed yet |
| Obvious bug in your code | Fix it, add an ordinary unit test |
| Happens often, hard to prevent | Write an automatic check and track it |
| Rare but serious (wrong refund, leaked data) | Write a check even if you saw it once |
| Rare and harmless | Leave it |

Most failures in a first round are of the first two kinds. Teams that build a grading system before reading often spend weeks measuring something a one-line prompt change would have fixed. OpenAI's guidance on [eval-driven development](https://platform.openai.com/docs/guides/evals) makes the same point from the other side: write evals for the behaviour you actually need, starting from real failures.

## Build your first eval set

Now turn what you learned into a fixed set of test cases. Each case needs an **input**, a **way to decide pass or fail**, and **tags** so you can split the results.

@fig evalset_mix A first set: mostly ordinary cases, plus every failure you found, plus cases that should be refused and awkward ones. Then hold a third back.

- **30 ordinary ones** in roughly the mix your users send.
- **10 from the failures you just found**, so each stays fixed once fixed.
- **5 that should be refused** or answered with "I don't know". Without these, a system that always answers looks perfect.
- **5 awkward ones**: typos, two questions in one, an empty message, a very long one.

Prefer real inputs. Questions invented by a model are tidy and polite and miss how people really write. If you must generate them, write the combinations yourself (language × topic × difficulty), have a model phrase each one, and read them all.

Here is a small set built the way a real one should be, with four protections:

@code evals/evalset.py#build evalset.py: duplicates, a stable split and a leak check

@run evals/evalset.py

**Duplicates are removed.** Two cases that differ only in capitals and punctuation test the same thing twice and make that behaviour count double.

**The split is stable.** A case's place in the held-back group comes from a hash of its text, so it never moves when you add or remove other cases. Over a large set the hash holds back about a third; with only eleven cases it happened to hold back two, which is why exercise 2 below splits within each kind.

**Leaks are caught.** One case had been pasted into the prompt as an example, which happens by accident all the time. With its answer in the prompt it will always pass and tells you nothing.

**Every case says how it will be checked.** `contains`, `tool_called`, `refuses`: the next chapter turns each of these into a grader.

### Keep some back

Use about two thirds to work with, and look at the other third only before a release. If you tune against every case, you will slowly teach your prompt the answers, and the score will rise while real quality doesn't. It is the same mistake as testing a model on its training data.

### Keep it alive

Every real complaint becomes a case. Every bug fixed gets a case that would have caught it. Review the set every month or two and delete cases that no longer reflect how people use the product. A set that hasn't changed in six months is testing last year's product.

## Pass or fail, not 1 to 5

Score each case pass or fail. Scales feel richer, but two people rarely agree on what a 3 is, and nobody knows what to do about an average of 3.7. Forcing yes or no makes you say what good means.

If something has several parts, ask several yes/no questions: is it correct, does it cite a source, is it in the user's language? Three yes/no answers tell you what to fix. A 3.7 doesn't.

## Interview questions

??? You join a team whose AI assistant "feels worse lately". What do you do in the first week?
Read. I'd pull about 100 recent runs: every complaint, the slowest and most expensive, and a random sample, because most failures never get a complaint. I'd note the first thing that went wrong in each, then group and count, and split by language, topic and date to see whether something changed on a particular day. That usually points at a cause: a model update, new documents, a new kind of user. Then I'd turn the top problems into a small eval set, so "feels worse" becomes a number we can watch.

??? Why count only the first thing that went wrong?
Because errors cascade. A wrong document produces a wrong answer and a wrong citation. Counting every symptom makes the answer look like the main problem and sends you to rewrite the prompt, while the cause is retrieval. Counting the first problem points at the fix that removes the later symptoms too.

??? How big should an eval set be?
Big enough for the decision. About 50 well-chosen cases will show large problems and are enough to begin. To tell 80% from 85% reliably takes several hundred, and more if you want to compare small groups. I start small, because reading 50 results carefully teaches more than skimming 1,000, and grow it from real failures.

??? Why not just use a public benchmark?
It measures general ability on someone else's task. It helps shortlist models but says nothing about your documents, users or rules. Popular ones may also have leaked into training data. Two models a point apart on a benchmark can be far apart on your work.

??? What should a trace record so you can debug a bad answer later?
The input and who sent it, the prompt and model versions, what was retrieved and in what order, every tool call with arguments and results, the output, latency and cost, and what the user did next. Without the middle part you can see that an answer was wrong but not why.

## Exercises

??? 1. Find runs worth reading without reading them: flag runs whose top document is in another language or is old. How many failures do the flags catch?
@code evals/exercises_ea.py#ex1

??? 2. Hold back a third of every kind of case, so the holdout always contains refusals and awkward cases.
@code evals/exercises_ea.py#ex2

@run evals/exercises_ea.py

??? 3. In the ranking above, which single fix would you do first, and what would the overall pass rate become if it worked completely?
Wrong document for Hindi questions: 7 of 18 failures. If all seven passed, the total would be 49 of 60, or 82%. "Old policy quoted" is a close second with 5 and may be a quicker fix, since removing old files from the index could solve it in an hour. Size isn't the only thing that matters; effort counts too.

??? 4. Do it for real. Take 20 conversations you have had with any AI assistant and write one sentence on the first thing that went wrong in each.
There is no answer to check. Most people find that two or three patterns cover nearly everything, and that at least one was their own unclear request.

## In short

- Read before you measure. Fifty real runs teach more than any metric.
- Record enough in each run to answer "why did it do that?" later.
- Complaints show a fraction of failures. Read complaints, extremes and a random sample.
- Note the first thing that went wrong, in plain words. Group, count, then split by language, topic and date.
- Fix what a prompt or code change can fix. Write checks for what keeps happening or would be serious.
- Build a tagged eval set of about 50 cases, with refusals and awkward cases, a stable held-back third and no leaks. Keep it alive.

### Learn it another way

- Hamel Husain, [Evals, error analysis and better prompts](https://www.youtube.com/watch?v=PgzOBNse2EA) (video): the same method, shown on a product

@files evals/traces.py evals/review.py evals/error_analysis.py evals/evalset.py evals/exercises_ea.py evals/test_evals.py
