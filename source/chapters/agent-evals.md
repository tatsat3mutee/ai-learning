@include open/agent-evals

## The parts: where did it break?

Take a system that searches documents and then answers. It gets 6 of 12 test questions right. What should you improve?

You can't tell from that number. So ask three yes-or-no questions about each run: was the right page found? Is the answer supported by the page it had? Is the answer right?

@code agenteval/parts.py#parts parts.py: three marks per question

@run agenteval/parts.py

Now there's a plan. Two runs had the right page and the model added something, so the answering prompt needs work. Four never got the right page, so no prompt will fix them. The last line tells you what a perfect search could gain: 9 of 12 at most. If someone proposes a week of prompt tuning, you can show them this.

Look at the odd one: *right, but by luck*. The page was never found, and the model happened to know the answer. It counts as a success today and will fail tomorrow with a question it doesn't know.

@old ev-rag One measure per stage. The names differ between tools, the questions don't.

The same idea works for any system with stages: give each its own small test, using **correct input from the stage before**. Then one part's failure can't hide in another's.

## The whole: don't believe what it says

Now an agent that acts. The task: "Refund order 1042 if it is under 30 days old." Here are five runs. What it *said* sounds fine in all of them.

@code agenteval/grade.py#runs grade.py: what each run said and did

A simple grader reads the final message. A better one ignores it and looks at **the world afterwards**: is that order refunded, and is everything else unchanged?

@code agenteval/grade.py#grade grade.py: check the world, then the road

@run agenteval/grade.py

Go through them:

- **B** says it refunded the order, and didn't. Judging by the message would pass it.
- **D** did the refund, and also refunded somebody else's order. You only see it because the check covers what should **not** have changed.
- **C** has a perfect result, and never looked at the age. This order happened to be 12 days old. It was luck.
- **E** took a longer road, with a repeated call. It's correct. Don't fail it for style.

That gives you the order for grading agents:

1. **The end state.** Did the right things change, and nothing else? This decides pass or fail.
2. **Rules that must never be broken**, such as checking the age before a refund. Test those separately.
3. **The road** (number of calls, cost, time). Track it, but don't demand one exact sequence. There are many good ways to do a task.

@old ev-agents First the result, then the path that led there.

### A safe place to test

An agent that acts needs a world where mistakes cost nothing: a copy of the database, a temporary folder, a fake payment service. Reset it completely before every run. If one run leaves a file behind, the next one may pass because of it.

Take tasks from real work, and include some where the right action is to do **nothing**: "Refund order 1043", which is 50 days old. Without those, an agent that refunds everything looks excellent.

## The repeat: often, or always?

Two agents succeed on about 70% of tries. Which would you rather have?

@code agenteval/repeat.py#repeat repeat.py: the same average, two very different agents

@run agenteval/repeat.py

Agent Y is reliable on 32 tasks and nearly hopeless on 10. Agent X is unpredictable on 36. Y is much better to work with. You can say which kinds of tasks it handles, and send the rest to a person. With X you have to check everything, every time.

An average can't show this. So run each task several times and report two numbers:

- **pass@k**: it worked at least once in k tries. This is what matters if you can check the result and try again.
- **pass^k**: it worked **every** time. This is what matters if customers depend on it.

@work ev-agents The same agents, seen both ways

An agent that succeeds 80% of the time does it five times in a row only 33% of the time.

Now a full report. Ten tasks, three runs each, with cost and steps:

@work build-a5 One report for an agent

Three things to read from it. The gap between 80% (worked once) and 40% (worked always) is your reliability problem. "Cost per resolved task" is the honest price, because failed runs cost money too. And failed runs took 19 turns against 8: when this agent goes past about ten steps, it's usually lost. Stopping it earlier would save money and lose little.

@old build-a5 Change one thing, run the same tasks, compare task by task.

## Public scores

Benchmarks such as SWE-bench (fixing real GitHub issues) and τ-bench (customer service with rules) are useful for a first choice between models. Read them carefully:

- The score belongs to the **model and the program around it**. The same model scores differently in another harness.
- Older tasks may have been in the training data.
- Ask how many tries were allowed, and at what cost.
- Your work isn't their work.

Thirty tasks from your own product tell you more than any leaderboard.

## Interview questions

??? How do you evaluate an agent?
On realistic tasks in a sandbox that resets, graded first by the end state: what should have changed, and what shouldn't. Then hard rules, then cost and steps. Several runs per task, reported as pass rate and all-runs-pass rate. Tasks come from real use, including ones where the right action is to refuse.

??? Why not compare the agent's steps with an ideal sequence?
There are many valid ways to do a task, so strict matching fails good runs and breaks when the model improves. I'd check the few steps that must or must never happen, and leave the rest free.

??? pass@k is 80% and pass^k is 40%. What does it mean, and what do you do?
It can solve most tasks but isn't reliable. I'd look at the tasks that pass only sometimes and compare good and bad runs to find where they part. Common causes are unclear tools, a missing check, or a vague instruction.

??? A RAG system's answers got worse. How do you find the cause?
Measure the stages separately on a fixed set: was the right passage retrieved, was the answer supported by it, was it correct? If retrieval dropped, look at the documents, the chunking or the index. If support dropped, look at the prompt or model. If both are fine, check the documents and the expected answers.

??? How many tasks do you need?
Start with 20 to 50 real ones, enough to find large problems. To detect small differences you need several hundred, or repeated runs compared task by task. It's better to have 30 you've read than 1,000 you haven't.

??? Your new agent resolves more tasks but costs twice as much. Is it better?
Compare cost per *resolved* task, and the value of a resolved task. If a person would spend an hour on each failure, the dearer agent may be cheaper. I'd also check whether the extra spending sits in a few runs that can be capped.

## Exercises

??? 1. In `grade.py`, write a run F that should pass, but would fail a strict "exact sequence" check.
For example `get_order 1042`, `refund 1042`, `get_order 1042` to confirm the refund. That's good behaviour, and an exact comparison would punish it.

??? 2. Write the `wanted` world for "Refund order 1043 if it is under 30 days old".
Exactly the starting world: nothing changes. Then add a rule for the message: it must say why. A silent refusal isn't a good result either.

??? 3. In `parts.py`, which single fix would you do first, and what's the most it can gain?
Search: it's involved in 4 of 12 runs, and fixing it could bring 6 up to 9 at best. The prompt fix could gain 2. The out-of-date page needs an editor, not an engineer.

??? 4. Pick one task your own agent does. Write down three things that must **not** change when it succeeds.
Those three lines are often the most valuable part of a test, and nobody writes them.

## In short

- One score can't tell you what to fix. Mark each stage.
- Grade what changed in the world, not what the agent says.
- Check what should not have changed.
- Demand the few steps that matter, and leave the road free.
- Run each task several times. "Always" is a different number from "once".
- Report cost per resolved task.

@files agenteval/parts.py agenteval/grade.py agenteval/repeat.py

### Learn it another way

- Hamel Husain and Shreya Shankar, [How to build AI evals in 2026](https://www.youtube.com/watch?v=J7N9FMouSKg) (video): a walkthrough on real production data
- Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): end states, graders and repeated trials
- Yao and others, [τ-bench](https://arxiv.org/abs/2406.12045) (2024): where the "every time" measure comes from
