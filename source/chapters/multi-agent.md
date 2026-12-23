@include open/multi-agent

## Start with no agent at all

If you can write down the steps in advance, you don't need an agent. You need a **workflow**: ordinary code that calls a model at fixed points. It's cheaper, faster and easier to test, because it takes the same road every time.

Use an agent when you *can't* know the steps in advance, such as finding the cause of a bug.

Here are the arrangements, from simple to complex. Most products never need more than the first four.

| Arrangement | What it does | Example |
|---|---|---|
| Chain | one step feeds the next, with checks between | outline, then draft, then translation |
| Router | sort first, then send to the right place | billing question or technical problem? |
| Side by side | the same input to several calls at once | three checks on one document |
| Write and check | one writes, one judges, repeat | code, run the tests, fix |
| Lead and helpers | one plans and hands out pieces | research across twenty sources |

## The router: cheap first

A small model is fine for easy requests, and a large one costs fifteen times more. If something cheap can tell them apart, you get most of the quality for a fraction of the price.

@code multi/router.py#router router.py: 1,000 requests, four ways

@run multi/router.py

A good router keeps nearly all the quality (95.1% against 96.4%) for less than a third of the cost. A poor router costs more *and* does worse. So test the router as a separate part, with its own labelled examples. And compare it with the simple alternative of using a mid-sized model for everything.

@old h-orchestration Sorting is a cheap decision before an expensive one.

A relative of the router is the **cascade**: always try the small model, check the answer, and use the large one only when the check fails. It works best when checking is easy, for example when the answer must be valid JSON or pass a test.

## Write and check

This arrangement gives the most for the least, *if* the check is real.

A model asked "is your answer good?" tends to say yes. It wrote it, and it has the same blind spots. Tests, a compiler, a schema or a search for the quoted sentence don't have that problem. If a model must judge, give it a fresh context, the original request and specific questions, and not the writer's reasoning.

Here's what a strict check can do. The "writer" is only random changes, with no intelligence at all. Everything good comes from testing each change and keeping what's better.

@work case-alphaevolve Propose, measure, keep the best

The error falls from 0.56 to 0.055 in 200 rounds. Guessing blindly with the same number of tries reaches only 0.36. Google DeepMind's AlphaEvolve uses this pattern with a language model as the proposer and programs that measure each result, and has reported improved algorithms and data-centre savings.

@old case-alphaevolve The proposer can be wrong nearly every time, because the evaluator never lets a bad one through.

The last line is a warning, though. An ordinary textbook method solves this toy problem more than 40 times better, instantly. Check that first.

## Why have helpers at all?

The best reason isn't a "team of experts". It's **space**. An agent that reads twenty long documents carries all of them in its context and sends them again on every turn.

@code multi/tokens.py#tokens tokens.py: one reader, or a lead with helpers

@run multi/tokens.py

For two documents, helpers cost nearly twice as much. For twenty they cost about a quarter, and the lead's context stays at 12,000 tokens instead of 162,000. Each helper reads one thing in its own clean context and brings back only the conclusion.

(One agent could also summarise and drop what it has read, as in the context chapter. Compare with that before you build a team. And prompt caching makes re-reading much cheaper than the raw count suggests.)

So helpers fit when the work is **mostly reading**, the pieces are **independent**, and each result is **short**. Research and searching a large codebase fit well.

## Why helpers clash

Writing is different. Two helpers start from the same code. One decides that items are dictionaries, the other that they're plain numbers. Neither is wrong.

@code multi/clash.py#clash clash.py: two reasonable decisions

@run multi/clash.py

Each did a good job, and the result is broken. While they work, helpers can't see each other's decisions, and every piece of writing contains decisions.

The working rule: **many can read, one should write.** If several must write, fix the shared decisions first (names, data shapes, interfaces), give each its own files, and test the combined result.

When you hand work to a helper, write it as you would for a contractor who has never seen the project:

- the goal, and why it matters,
- what's already known or decided,
- exactly what to return, and how long it may be,
- what *not* to do,
- a limit on steps or cost.

"Research the competitors" gets you five helpers doing the same search.

## When the limit is time

A voice assistant has a different enemy: silence. People notice a gap of about a second. Here is where the time goes in one turn.

@old case-elevenlabs-voice Each stage takes a slice of the second.

@work case-elevenlabs-voice A time budget for one spoken reply

Two lessons apply to any system that must feel quick. **Stream**: start speaking as soon as the first sentence exists, instead of waiting for the whole answer. Here that nearly halves the wait. And **find the largest slice first**: halving the model's first-token time fixes the budget on its own, while halving the speech stage doesn't. An extra agent in the middle would add a whole model call to a budget that's already spent.

## Should you add another agent?

Ask in this order, and stop at the first yes.

1. Would a better prompt, better tools or better context fix it?
2. Would a check and one retry fix it?
3. Can I write the steps down? Then build a workflow.
4. Is it mostly reading, in independent pieces? Then try helpers.
5. Otherwise, one agent with good tools.

Then measure on the same tasks: success, cost and time, before and after. If success doesn't go up clearly, remove the new agent. Every one you add is also one more thing to debug at night.

## Interview questions

??? What is the difference between a workflow and an agent?
In a workflow, code decides the steps and the model fills in parts. In an agent, the model decides what to do next. Workflows are cheaper and more predictable; agents handle tasks whose steps can't be known in advance.

??? When do multiple agents help?
When work splits into independent, read-heavy pieces whose results are short, so that each gets a clean context and they can run at once. They tend to hurt when the pieces depend on each other or when several write to the same thing.

??? How do you stop parallel agents from producing conflicting work?
Decide the shared interfaces first, give each separate files, have one agent or person combine the work, and run tests on the combined result. If the decisions can't be fixed in advance, do it in sequence.

??? How would you cut the cost of an assistant without losing quality?
Look at where the tokens go. Then prompt caching, shorter context, and a router or cascade that sends easy requests to a small model. I'd measure quality per route, because a poor router can cost more and do worse.

??? Why is "ask the model to check its own answer" weak?
It shares its own blind spots, and it sees its own reasoning, so it tends to agree with itself. Outside checks are stronger: tests, schemas, comparing with the source. If a model must judge, use a fresh context and specific questions, and validate the judge.

??? A chain of six steps is right 74% of the time. What do you do?
Measure each step alone to find the weakest. Add a reliable check with one retry after it. Merge steps that don't need to be separate. With 95% per step, six in a row give about 74%, so removing steps helps as much as improving them.

## Exercises

??? 1. In `router.py`, find the quality at which routing stops being worthwhile, if 94% right is your minimum.
It gives about 91.9% at 60% quality, 93.8% at 80% and 94.4% at 87%. So you need a router that's right about 83% of the time or better. That number is your target when you test it.

??? 2. In `clash.py`, add a line both helpers must follow, such as "items are dictionaries with a price". Which part of the work did you just do?
The planning. Once the shared decision is written down, both can work at once. Most of the value of a "lead agent" is in that line.

??? 3. Write a hand-off for a helper that finds every place your code calls a payment API. Check it against the five points above.
A good one names the directories, says what counts as a call, asks for file, line and one sentence each, sets a maximum length, and says not to change anything.

??? 4. You have a five-step chain. Which step would you check first, and with what?
The earliest one whose mistakes spread and whose result code can check. An early error costs all the work after it.

## In short

- If you can write the steps down, write a workflow.
- Errors multiply along a chain. Add checks before agents.
- A router saves a lot if it's good, and costs you twice if it isn't.
- Helpers give clean, separate contexts. They suit reading, not shared writing.
- Settle shared decisions first, and let one agent write.
- Keep an extra agent only if the numbers say so.

@files multi/router.py multi/tokens.py multi/clash.py

### Learn it another way

- Stanford CME295, [AI agents](https://www.youtube.com/watch?v=nU2a2lm6vDE) (video): the November 2026 lecture
- Google DeepMind, [AlphaEvolve scaling impact](https://deepmind.google/blog/alphaevolve-impact/) (May 2026): Gemini-powered evolutionary coding agents improving production code, kernels, and genomics
- Google DeepMind, [AlphaProof Code](https://deepmind.google/blog/introducing-alphaproof-code/) (November 2026): human-guided multi-agent formal verification proving security properties of Signal's cryptographic core
- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents): these patterns, with advice to start simple
- Anthropic, [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system): where helpers paid off, and what they cost
- Cognition, [Don't build multi-agents](https://cognition.ai/blog/dont-build-multi-agents): the case against, which is worth reading next to it. Their later post, [What's actually working](https://cognition.ai/blog/multi-agents-working), settles on helpers that think while one agent writes
