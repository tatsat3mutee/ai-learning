The model knows only what is in front of it on this call. Not your repository, not yesterday's conversation, not the file it read twenty turns ago unless that file is still in the message list. Everything it does well or badly comes from that one bundle of tokens, which is called its **context**.

In the agent loop chapter the context was easy to manage: a short task, four small tools, a four-line file. In a real session it grows on every turn, the tool results dominate it, and two bad things happen at once. It gets **expensive**, because the whole list is sent again on every call. And it gets **worse**, because models use long contexts less reliably than short ones.

Anthropic calls managing this [context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents): choosing what goes into the window on each call, from everything that could. This chapter builds the four tools you need for it:

1. A measurement of what fills the window, turn by turn.
2. A budget that shrinks old tool results to short stubs while keeping the start and the recent turns.
3. Compaction: replacing older turns with a summary, and what that does to your prompt cache bill.
4. A repo map that shows the model the shape of a large codebase in a few hundred tokens.

**You need** Python 3.10 or newer. The examples use a simulated 24-turn coding session so the numbers are repeatable, and the repo map runs on this book's own code, so it maps a real project.

## Why less is often better

It is tempting to think that a model with a million-token window should simply be given everything. Two lines of evidence say otherwise.

The first is old: in the 2023 paper [Lost in the Middle](https://arxiv.org/abs/2307.03172), models answered questions best when the relevant passage was at the start or the end of a long input, and noticeably worse when it was in the middle. The second is newer. Chroma's [Context Rot](https://research.trychroma.com/context-rot) report tested 18 models on deliberately simple tasks, such as repeating a word, and found that performance became less reliable as the input grew, even though the task stayed just as easy. Distracting passages that looked similar to the right answer made it worse.

Anthropic's summary is a good mental model: a model has an **attention budget**. Every token you add draws on it. So the goal is not the biggest context that fits, but the smallest set of tokens that contains what the next step needs.

That has a practical consequence for how you test. A model that answers well with three relevant files may answer worse with thirty files that include the same three. Measure on your own tasks before you assume more context helps.

## What fills the window

Before cutting anything, measure. Here is a typical coding session, simulated: a task about an invoice total, 24 turns of reading files, searching, editing and running tests.

@fig window_mix Tool results are almost the whole context. That is where to save tokens.

@code context/session.py#lines:1-30 session.py: a simulated session

@code context/window.py#window window.py: where the tokens go

@run context/window.py

Two numbers explain most of context engineering.

**Tool results are 90% of the final context.** The system prompt, the tool definitions and the task together are under 6%. When people try to save tokens by shortening the system prompt, they are working on the wrong 6%.

**The total sent over the whole run is about twelve times the final size.** Turn 24 sends about 21,000 tokens, but every earlier turn also sent everything before it, so the run as a whole sent about 255,000 input tokens. Cost and latency grow with the square of the number of turns, as the agent loop chapter showed. Anything you can drop from early turns saves money on every later turn.

## A budget that keeps what matters

The simplest useful policy: decide on a budget, and when the conversation is over it, shrink the **oldest tool results** first. Leave four kinds of message untouched:

- **The system prompt and tool definitions.** They are the rules; without them the agent changes behaviour.
- **The task.** Agents that lose the original request drift.
- **The most recent few turns.** They are what the model is working on now.
- **The model's own reasoning.** It is small, and it explains why the agent did what it did.

@fig stubbing Old results shrink to stubs; the rules, the task and the last three turns stay whole.

A shrunk result becomes a **stub**: one line saying what it was, how big it was, and that the tool can be called again. That last part matters. Nothing is lost for good, because files can be read again. The model just has to ask.

@code context/assemble.py#stub assemble.py: stubs, oldest first

@run context/assemble.py

At a budget of 8,000 tokens the conversation shrinks from about 21,000 to 7,300, and the agent still sees the rules, the task, every decision it made, and the last three turns in full. A stub costs about 20 tokens and tells the model exactly what it no longer has.

### Order matters too

Inside the budget, order the context the same way every time: **things that never change first, things that change last**. System prompt, tool definitions, long-lived notes, then the conversation. This keeps the start of every request identical, which is what prompt caching needs (more on that below), and it puts the most recent and most relevant material at the end, where models attend well.

## Compaction: summarising what happened

Stubbing keeps the shape of the conversation but still pays for every message. For long sessions, the next step is **compaction**: replace everything before the last few turns with one summary, and carry on from there.

A good summary is not a story. It is a handover note with fixed headings: which files were read, which were changed, what the last test said, what was decided and what is still open. In production a model writes it, given those headings. Here we build it from the messages directly, so the result is the same on every run:

@code context/compact.py#summary compact.py: a handover note

@run context/compact.py

The conversation fell from about 21,000 tokens to under 2,600, and the summary keeps the facts the agent needs to continue. Note its last line. After compaction, the model's memory of a file's contents may be out of date, so the summary tells it to read again before editing. This one sentence prevents a whole class of bugs where an agent edits from a stale picture of the file.

Two warnings from practice. First, a summary written by a model can drop the one detail that mattered, such as "the user said not to change the tests". Exercise 1 below checks a summary against the facts it must keep; run that check in your tests. Second, decide **when** to compact. Compacting too early throws away useful detail; compacting too late means one very expensive turn first. A common rule is to compact when the context passes about 70 to 80% of the budget, at a natural break such as after a test run.

### What compaction does to your cache bill

Most providers offer **prompt caching**: if the start of your request is identical to a recent request, that part is billed at a fraction of the price. The exact prices differ by provider and change over time; the example numbers below use $3 per million input tokens, cached reads at 10% of that, and cache writes at 125%.

@fig cache_prefix Caching works when each request starts exactly like the last one. Compaction breaks that once, then caching resumes.

Caching only works when the earlier prompt is an exact prefix of the new one. That is why the agent loop chapter insisted on an **append-only** message list. Compaction breaks the prefix once, at the moment it happens. Editing old messages on every turn breaks it every turn.

@code context/compact.py#cache compact.py: cost with and without a cache hit

The last four lines of the output above compare 40 turns of the same session. Caching an append-only list cuts the input bill by about 85%. Compacting once at turn 21 breaks the cache for one turn but makes every later turn smaller, so it comes out cheaper still. Rewriting history on every turn is the worst of all: more expensive than no caching, because every turn pays the cache-write price and never reads.

The rule that falls out: **append normally, shrink rarely and all at once.** Stub or compact in occasional big steps, not by nibbling at the history every turn.

## Finding the right code

So far we shrank what the agent already had. The other half of context engineering is choosing what to bring in. A coding agent working in a repository of a thousand files can't read them all, and shouldn't try.

There are three ways to give an agent its bearings, and good agents use all three:

| Approach | How it works | Good for |
|---|---|---|
| Search tools | The agent runs grep or a code search and reads what it finds | Precise names, error messages, exact strings |
| A repo map | A compact list of files and their functions, ranked for the task | Seeing the shape of the code before searching |
| Embeddings | Search by meaning across chunks of code or docs | Vague questions; covered in the retrieval chapter |

Anthropic describes the first as **just-in-time** context: rather than loading everything up front, the agent keeps lightweight references, such as file paths, and loads content when it needs it, the way a person uses a file browser. Claude Code works this way, with project instructions loaded at the start and search tools used for the rest.

### Build a repo map

[Aider](https://aider.chat/2023/10/22/repomap.html) popularised the repo map: parse every source file, list its classes and functions with their signatures, rank files by how the code connects, and include as many as fit in a token budget (one thousand tokens by default). It uses tree-sitter so it works across many languages. We use Python's own parser, which is enough to see every moving part.

@fig repomap_graph A small slice of this book's own code as a graph. Files many others depend on, and files that match the task, rank highest.

First, pull out what each file defines and which names it uses:

@code context/repomap.py#parse repomap.py: definitions and uses

Then rank. Files link to each other when one uses a name the other defines. We run PageRank on those links, personalised towards files whose names, functions and docstrings match words in the task, with rare words counting for more than common ones. A file that matches the task and is used by many others rises to the top.

@code context/repomap.py#rank repomap.py: ranking by links and by the task

Finally, add files in rank order until the budget is spent:

@code context/repomap.py#render repomap.py: fit the map to a budget

@run context/repomap.py

Run on the 21 files of this book's own agent code, the map costs about 200 tokens instead of 10,500 for reading every file. For "the edit tool should refuse an ambiguous match" it puts `edits.py` first; for "stop a run that goes over its budget" it puts `loop.py` first, which is where the budget lives. The map doesn't replace reading; it tells the agent which two files to read.

Our ranking is simple and you will find cases where it guesses wrong. That is normal. Real systems combine several signals: the map, search results, which files the user has open, which files changed recently in git, and what the agent edited earlier in the session.

## Notes and sub-agents

Two more patterns from Anthropic's write-up are worth knowing by name, because they come up in design interviews.

**Structured notes.** The agent keeps a file, such as `NOTES.md` or a to-do list, and writes down decisions and progress as it goes. The file lives outside the message list, so it survives compaction, and it is put back into the context at a fixed place on every turn. It is the agent version of writing things down instead of trying to remember them. Exercise 3 builds one.

**Sub-agents.** Some jobs need a lot of reading to produce a little knowledge: "find where the CPU limit is set". Give that job to a second agent with its own fresh context. It can read tens of thousands of tokens, and it returns a short report. The main agent's context only grows by the report. Exercise 2 shows the size difference: the helper read about 20,000 tokens; the main agent received 18.

The cost is coordination. A sub-agent can't see what the main agent knows unless you tell it, and its report can leave out what mattered. Use sub-agents for well-defined lookups, not for decisions. The multi-agent chapter goes further.

## How real projects do it

| Concern | What good agents do |
|---|---|
| Measuring | Track tokens per turn, by kind, in traces |
| Budget | Shrink old tool results to stubs first; never drop the rules, the task or recent turns |
| Long sessions | Compact into a structured handover note near 70 to 80% of the budget |
| Caching | Keep the history append-only; put static content first |
| Finding code | Repo map plus search, loaded just in time |
| Long tasks | Notes outside the context; sub-agents for big lookups |

## Interview questions

??? What is context engineering, and how is it different from prompt engineering?
Prompt engineering is writing good instructions. Context engineering is deciding everything the model sees on each call: instructions, tool definitions, history, tool results, retrieved documents and notes. It is ongoing, because an agent's context changes every turn. The goal is the smallest set of tokens that contains what the next step needs.

??? A model has a one-million-token window. Why not put the whole repository in it?
Cost, speed and quality. You pay for every token on every call, latency grows with input size, and models use long inputs less reliably: research such as Lost in the Middle and Chroma's Context Rot shows accuracy dropping as inputs grow, especially with similar-looking distractors. Give the model the parts it needs, and a map so it can ask for more.

??? Your agent's cost per task doubled after you added history summarisation. Why?
Probably the summarisation rewrites the start of the conversation on every turn, so the prompt cache never hits and every turn pays full price, or even the cache-write price. Keep the list append-only, and compact rarely and all at once. Check cache hit rates in your traces.

??? How would you decide what to drop when the context is full?
Drop the oldest tool results first and replace them with stubs that say what they were and that they can be fetched again. Never drop the system prompt, the tool definitions, the task, or the last few turns. If that is not enough, compact older turns into a structured summary, and check the summary keeps decisions, edited files and the last test result.

??? How does a coding agent find the right files in a large repository?
A combination: a repo map that lists files and signatures ranked by how the code connects and how well it matches the task; search tools like grep for exact names and errors; embeddings for vague questions; and signals such as open files and recent git changes. Load content just in time, after the agent knows where to look.

??? When would you use a sub-agent?
When a job needs a lot of reading to produce a small answer, such as finding where something is configured. The sub-agent explores in its own context and returns a short report, so the main context stays small. Avoid sub-agents for decisions that need the full picture, because they only know what you pass them.

## Exercises

??? 1. Write a test for your summariser: list the facts a compaction must keep, and report any that went missing.
@code context/exercises.py#ex1

??? 2. A sub-agent's job: search widely in its own context and return at most 120 tokens.
@code context/exercises.py#ex2

??? 3. Keep a notes file outside the conversation, and put it back into the context on every turn.
@code context/exercises.py#ex3

@run context/exercises.py

## In short

- The model sees only its context. Less, chosen well, usually beats more.
- Measure first: tool results are most of the window, and the whole list is sent every turn.
- Shrink oldest tool results to stubs; keep the rules, the task and the recent turns.
- Compact long sessions into a handover note with fixed headings, and test that it keeps the facts.
- Append normally and shrink rarely, so prompt caching keeps working.
- Give the agent a map, then let it search and read just in time.

@files context/session.py context/window.py context/assemble.py context/compact.py context/repomap.py context/exercises.py context/test_context.py

### Learn it another way

- Lance Martin of LangChain, with Manus, [Context engineering for AI agents](https://www.youtube.com/watch?v=6_BcCthVvb8) (video): how two teams do it in production

### Sources

- Anthropic, [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Liu and others, [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172) (2023)
- Chroma, [Context Rot: How Increasing Input Tokens Impacts LLM Performance](https://research.trychroma.com/context-rot) (2025)
- Aider, [Building a better repository map with tree-sitter](https://aider.chat/2023/10/22/repomap.html)
