@include open/real-tools

## A graph with one way back

In LangGraph you describe three things: the **state** that travels through, the **steps** that change it, and the **arrows** between them.

@code real/graph.py#state graph.py: everything the steps know about the case

Each step is an ordinary function. It receives the state and returns only what it wants to change.

@code real/graph.py#steps graph.py: investigate, reason, criticise, report

The critic is the interesting one. It doesn't ask "is this good?", because a model will happily say yes. It takes each claim and looks for it in the evidence. And `again` decides where to go next: back to the reasoner if something was made up, but **only once**.

@code real/graph.py#graph graph.py: the arrows, with one that goes back

The model is a stand-in with a prepared mistake, so that you can run this without a key. The graph is real.

@run real/graph.py

The first idea contained a second contract that nobody has ever seen. The critic found no trace of it, the reasoner dropped it, and the report is clean.

The M.Tech project has exactly this shape: investigator, reasoner, critic, reporter, and at most one revision. The limit is one line of code and the most important one. Two models that keep disagreeing can spend a lot of money without anybody noticing.

> **Is that a multi-agent system?** Call it that in an interview if you like, but know what it is: a fixed workflow with one loop. The path is written down. That's a compliment, as the chapter before this one explains.

## Stop, and carry on tomorrow

Now the refund. The program has to stop in the middle, remember everything, and continue when somebody answers.

@code real/approve.py#pause approve.py: wait for a person before the money moves

Three pieces make this work. `interrupt` stops the graph and hands out a question. A **checkpointer** saves the state after each step. And the **thread id** says which case this is, so that a completely new process can pick it up.

@run real/approve.py

The money moved only after the yes. But look at the last line. **Two emails were sent.**

When a step is resumed, it starts again **from its first line**, not from the `interrupt`. Everything above it happens twice. Here that's an annoying email. If the payment had been above that line, it would have been paid twice, by the very code that was meant to prevent mistakes.

So keep a step with an `interrupt` empty apart from the question. Do the work in the step after it, and give each payment an id that the bank accepts only once.

`InMemorySaver` forgets everything when the program ends. In production, use one that writes to a database, such as Postgres.

## See what happened

It's Monday, and one case out of thousands cost ten times too much. A log file won't tell you why. A **trace** will: one record per request, with every step inside it, its input, output, time, tokens and price.

Langfuse is an open source tool for this. You can run it yourself or use their service. Here each step of our graph gets a wrapper:

@code real/record.py#trace record.py: the same graph, now with a record of each step

Notice the types. A `generation` is a model call, with tokens and cost. A `retriever` fetched something, an `evaluator` judged something. With these, you can later ask "how much do our critics cost?" and get an answer.

This uses the real library, but keeps the records in the program instead of sending them, so you don't need an account. The two numbers are tokens in and out, and the prices are made up.

@run real/record.py

There's the second call to the reasoner, larger than the first because it carries the objections along. In a real trace this is how you find the expensive case: open it, and see the loop.

Three things to do from the first day:

- **Attach who and what:** a user id and tags. Without them you can't find anybody's problem.
- **Decide what not to record.** A trace contains whatever your customers wrote. Hide personal details *before* it leaves your program, and set a date for deleting.
- **Record the versions** of prompt and model. "Since when is it worse?" is the question you'll be asked.

### Libraries like this move fast

The M.Tech project was written for Langfuse version 2 and starts a trace with `client.trace(...)`. That method no longer exists. The project still runs, because its requirements say `langfuse>=2.40.0,<3.0`.

That small `<3.0` is the lesson. Pin your versions, read the upgrade notes before you change them, and keep such calls in **one file of your own**, as that project does. Then an upgrade is an afternoon and not a month.

## The project that said no

Grounded RAG answers questions from documents: Java 25, Spring Boot, Spring AI, Postgres. Its author wrote down why it does *not* use a graph framework. Put simply: it goes one way, it has two early exits and one retry, nothing waits overnight, and nobody approves anything in the middle.

It also wrote down **what would change that decision**. This table is worth stealing:

| You need | Then a graph framework earns its place |
|---|---|
| Real loops: try, criticise, try again | yes |
| The model chooses between tools and paths | yes |
| Stop, survive a restart, continue | yes, this is the strongest reason |
| A person approves something in the middle | yes |
| A fixed row of steps with one retry | no, write ordinary code |

"It's popular" isn't in the table.

What the project did build itself is the part that decides quality. For example, no answer leaves without this check:

@code real/Verifier.java GroundingVerifier.java: every number must be in the evidence

There's no model in it. It costs almost nothing and runs on every answer. If the documents say 30 days and the answer says 45, it fails. This is a guardrail of the strong kind.

Its other lesson is about measuring. The project assumed that Postgres' own text search was good enough, and wrote that down too. Then the author measured it on SciFact, a public test set: the ranking score (nDCG@10) was 0.44, and 0.85 after switching to BM25 and searching the titles too. The first design note was wrong, and it's still there, next to the correction. That's what an honest project looks like.

## Which one do I learn first?

1. **Write the loop yourself once.** Otherwise a framework is magic, and magic is hard to repair.
2. **Then LangGraph**, for a case that has to wait or go back. Similar tools exist, such as CrewAI and the makers' own agent kits. The ideas carry over: state, steps, arrows, saved progress.
3. **Tracing from the first day**, whichever tool. LangSmith does the same job as Langfuse, and both follow the same open standard, OpenTelemetry, more and more closely.
4. **In a Java team, start with Spring AI.** You get models, memory, tools and tracing in the framework your colleagues already know.

## Interview questions

??? Why would you use LangGraph instead of a simple loop?
For saved state. It lets a run stop, survive a restart and continue, or wait for a person. It also makes branches and loops visible and testable. For a fixed row of steps with a retry, I'd write ordinary code: fewer parts, and easier to debug.

??? How do you stop an agent from looping forever?
A counter in the state, checked by the arrow that goes back, so the limit is in code and not in the prompt. Then a limit on total steps, tokens and money for the run. And when the limit is reached, a clear result such as "a person must check this", not silence.

??? What happens when a LangGraph step with an interrupt is resumed?
The step runs again from the beginning, and the interrupt returns the answer this time. Anything before it happens twice. So I put side effects in a later step, and make them safe to repeat with an id.

??? What do you put in a trace for an LLM application?
One trace per request with steps inside: input, output, time, model and version, prompt version, tokens, cost, retrieved documents, and errors. Plus a user or tenant id and tags for searching. Personal details are hidden before sending, and old traces are deleted on a schedule.

??? You're asked to add LangChain to a Spring Boot service. What do you say?
I'd ask what's missing. Spring AI already covers model clients, memory, tools and tracing, and a second framework means two of each. If we need long runs that wait and continue, a graph library is worth discussing. I'd write the decision down, with what would change it.

??? How can a check without a model catch hallucinations?
It can check what is exact: every citation points to a real source, and every number in the answer appears in the evidence. That catches invented prices, dates and limits at no cost. It can't catch a wrong statement in plain words, so I'd add a sampled review by a person or a judge model.

## Exercises

??? 1. In `graph.py`, change the critic so that it always objects to something. What does the graph do, and what would happen without `tries`?
It tries twice, then reports with "A person must check this." Without the counter it would go round until LangGraph's own step limit stops it, and with a real model you'd pay for every round.

??? 2. In `approve.py`, move the email into a step of its own, before `ask_a_person`. How many emails now?
One. The step before it is finished and saved, so it isn't repeated. That's the pattern to remember: one side effect, one step.

??? 3. Look at the last lines of the Java check. Can you write an answer that is wrong, contains no number and no citation, and still passes?
"I couldn't find the exact page, but refunds are always possible." The words "couldn't find" make it a refusal, and refusals need no citation. We tried it, and it passes. A stricter rule would accept a refusal only if nothing else is claimed. Every check has a hole like this; the work is to know where.

??? 4. Run Grounded RAG on your computer. It starts without a key or a database. Ask it something that isn't in its documents, and find the line that decides not to answer.
The code is at [github.com/tatsat3mutee/grounded-rag](https://github.com/tatsat3mutee/grounded-rag). Start in `RagService` and look for the confidence. Notice that it says no *before* calling a model, which is faster, cheaper and can't be talked into an answer.

## In short

- LangGraph is state, steps and arrows. Its real strength is saved progress.
- One way back, with a counter.
- A resumed step starts from the top. Keep side effects out of it.
- Trace every request, with who, what, tokens, cost and versions.
- Pin library versions, and keep their calls in one file.
- Write down why you use a framework, or why not, and what would change your mind.

@files real/graph.py real/approve.py real/record.py real/Verifier.java

### Learn it another way

- Andrew Ng, [What's next for AI agentic workflows](https://www.youtube.com/watch?v=sal78ACtGTc) (video): reflection, tools, planning and helpers, without a framework
- LangGraph, [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts): the rules, including the one about running twice
- Langfuse, [Instrumentation](https://langfuse.com/docs/observability/sdk/instrumentation): all types of records, with examples
- [M.Tech project: billing cases with four agents](https://github.com/tatsat3mutee/mtech-teleco-multiagent-project): start with `src/agents/graph.py`
- [Grounded RAG](https://github.com/tatsat3mutee/grounded-rag): read `docs/adr` first, then the interview guide
