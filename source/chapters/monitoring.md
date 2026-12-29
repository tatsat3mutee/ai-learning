@include open/monitoring

## One slow answer, opened up

A customer says an answer took almost ten seconds. The log says `200 OK, 9.4 s`. That's true and useless.

A **trace** splits one request into its steps, each with a start, an end and some details. Each step is called a **span**.

@code monitor/trace.py#trace trace.py: one request, step by step

@run monitor/trace.py

Now you can see it. The order lookup took 3.1 seconds because it timed out and was repeated. That's the first thing to fix, and it has nothing to do with the model.

There's a second problem that nobody complained about: the best search match scored only 0.31. The answer may have been poor as well as slow.

@old h-observability Every arrow in the agent's loop should leave a span.

For each model call, record:

- the exact model name and version, and the version of your prompt,
- tokens in, out and from the cache, and the cost,
- which passages or tools were used, and what they returned,
- why it stopped (finished, asked for a tool, hit the length limit).

With those you can answer the question you'll get most: "why did it say *that*?" Use OpenTelemetry's conventions if you can, so you can change tools later.

Traces contain what people typed. Decide **before** launch what you store, for how long, and who may read it. The safety chapter shows how to hide personal details first.

## Before release: the gate

You change the prompt and run your 200 test tasks. The score rises from 89% to 91.5%. Ship it?

@code monitor/gate.py#gate gate.py: compare by group, then decide

@run monitor/gate.py

The total went up, and refunds fell from 95% to 78%. It's the Hindi problem again, this time caught *before* anyone was hurt. So the gate has two rules: the total mustn't fall, and **no important group may fall much**.

With only 40 refund tasks, a few points of movement can be luck. The statistics chapter shows how to tell. A sensible gate also lets a person override it, with a written reason.

Run the gate on every change that can alter answers. That's more than code: the prompt, the model version, tool descriptions, search settings, and large updates to the documents.

@old ev-regression The gate first, then a little real traffic.

Keep it quick, or people will go around it. A small set that runs in a few minutes on every change, and the full one at night, works well.

## At release: let a few try it first

Tests can't cover everything customers do. So send the new version to 5% of traffic and watch. This is a **canary**.

When should it stop itself? Too nervous, and it stops good versions. Too relaxed, and people get hurt. Here's a simulation: normally 4% of answers get a complaint. The canary stops when complaints are clearly above that.

@code monitor/canary.py#canary canary.py: how fast does it notice?

@run monitor/canary.py

Read the row for 6%, a version that's half again as bad. The canary notices after about 8 hours, and 50 people had a bad answer. Sent to everyone at once, it would have been about 960. For a disaster (15%), one hour is enough.

The first row is a healthy version. It was stopped by mistake in 3 tries of 200. That's the price of being careful, and it's cheap.

Two conditions make this work: **going back must be one switch**, tried beforehand (the chapter on shipping builds it), and each person should stay on the same version, so that a conversation doesn't change its character halfway.

There's a gentler step before the canary. In **shadow mode**, the new version answers real questions in the background and nobody sees it. You compare the two. It costs double, and it's free of risk for customers, as long as the shadow can't *act*.

## After release: what do you watch?

Nobody tells you when an answer is bad. Look for signs, from the plain to the subtle:

| Sign | Example |
|---|---|
| Machine | errors, slow answers, cost per request |
| Behaviour | answers suddenly longer, more refusals, more steps per task |
| People | rephrasing the same question, asking for a human, leaving |
| Quality | a model judge on a small random sample, checked by people |

Thumbs up and down are useful, but few people press them, and they aren't typical. "Asked again in different words" is often a better signal, because everyone does it.

Set alarms on **change**, not only on fixed limits, and split everything by group: language, customer type, topic.

What changes when *you* didn't change anything?

- The provider updated a model behind the same name. Pin exact versions where you can.
- Someone edited or deleted a document.
- Customers started asking about something new, such as a product launched yesterday.

A small fixed set of questions, run every day against the live system, tells these apart. If those scores drop, *you* have changed. If they hold while live quality falls, the *questions* have changed.

@old ev-online Watching live traffic is the last layer, on top of the tests.

## Close the loop

Each failure you find is a gift, if you keep it. Read some runs every week: a few at random, a few with bad signs. For each real failure, add the question to the test set. Then fix it. The gate now makes sure it never comes back.

@old ev-driven Many cheap, fast checks at the bottom, fewer slow ones at the top.

A team that does this for six months has something no competitor can copy: several hundred test cases taken from its own customers.

## Interview questions

??? What would you log for each model call?
A trace id, model and prompt version, tokens and cost, time to first token and total time, tools or passages with their results, the stop reason, and the user's group. Inputs and outputs with personal details hidden, and a clear deletion date.

??? How do you release a prompt change safely?
Treat it like code: version it, run the evaluation gate with results per group, release to a small share of traffic with an automatic stop, then widen it. Keep the old version one switch away.

??? Quality dropped, and nobody deployed anything. What do you check?
Whether the provider changed the model, whether documents or an outside tool changed, and whether customers are asking different things. A fixed daily test set separates "we changed" from "they changed". Then I'd split by group and read traces from the worst one.

??? How do you monitor quality when there's no right answer to compare with?
Indirect signs such as rephrasing, handing over to a human and abandoned chats, plus a judge model on a random sample that people regularly check. Hard rules can run on everything: valid format, quotes found in the source.

??? What's the difference between a canary, an A/B test and shadow mode?
Shadow mode runs the new version without showing it. A canary shows it to a few people to catch harm early. An A/B test splits people evenly for long enough to measure which one is better.

??? How do you keep the cost of monitoring under control?
Record numbers for every request, full text for a sample plus everything that failed. Run cheap code checks on all, and model judges on a few percent. Delete by schedule.

## Exercises

??? 1. In `trace.py`, which change saves the most time: a tool that answers in 0.3 s, or a model that's 25% faster?
The tool saves 2.8 s. A faster model saves about 1.35 s of its 5.4 s. Fix the timeout first.

??? 2. In `canary.py`, raise the canary's share from 5% to 20%. What improves, and what gets worse?
It notices in fewer hours, because it sees more traffic per hour. But more people get the bad version per hour. At 6% it stops after 3 hours instead of 8, with 70 people hit instead of 50. You trade a little harm for speed.

??? 3. Write three rules for your own release gate. Which group must never get worse?
Good groups to protect are the largest customers, each supported language, and anything about money, health or law.

??? 4. Read ten real runs of a system you own. How many problems do you find that no alarm reported?
People nearly always find some. That's why reading stays on the list.

## In short

- Record the steps, not only the result. Most "model" problems turn out to be something else.
- Averages hide disasters. Split by group, before and after release.
- Every change that can alter an answer goes through the gate, prompts included.
- Let 5% try it first, with an automatic stop and one switch back.
- Watch what people do, not only what they rate.
- Every failure becomes a test.

@files monitor/trace.py monitor/gate.py monitor/canary.py

### Learn it another way

- OpenTelemetry, [Semantic conventions for generative AI](https://opentelemetry.io/docs/specs/semconv/gen-ai/): common names for what to record
- Google, [Canarying releases](https://sre.google/workbook/canarying-releases/): the practice in depth, from the SRE workbook
