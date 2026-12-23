Paste a failing test into a chat window and a good model will often tell you what is wrong. Then you do the work: open the file, make the edit, run the tests, paste the new error back. You are the hands, and the model is the voice.

An agent removes you from the middle. The model asks for the file, your program fetches it, the model asks for the edit, your program makes it. Nothing about the model changed. What changed is the program around it, and that program is what this chapter builds.

By the end you will have written a small coding agent that finds and fixes a bug in a real project on disk. You will also have broken it in nine different ways, because the loop itself takes twenty minutes to write and the failure handling is the actual job.

**You need** Python 3.10 or newer and nothing else. No API key and no GPU. The first runs use a scripted stand-in for the model, so your output will match the page exactly. Near the end you swap in a real model with one line. Every file is printed in full at the end, ready to copy.

## A model call remembers nothing

Everything in agent engineering follows from one fact: **a language model call is a function**. Messages go in, one message comes out, and nothing is kept. If you call it again and want it to know what happened, you must send what happened.

That sounds like a limitation. It is also what makes agents simple. The whole state of an agent is a list of messages that you own. You can print it, save it, edit it, cut it down, or replay it tomorrow with a different model.

The second fact: **a model cannot do anything**. It produces text. When people say a model "called a tool", the model wrote a structured request such as "run `read_file` with path `pricing.py`", and stopped. Your code decided whether to honour it. Every permission, limit and safety check lives in that gap between the request and the action, and the gap belongs to you.

Put the two together and you get the loop:

1. Send the model all messages so far, plus a description of the tools it may ask for.
2. If the reply asks for no tools, the model believes it is finished. Stop.
3. Otherwise run each requested tool.
4. Append the request and the results to the messages. Go back to step 1.

@fig loop_static The loop in one picture. Every exit is decided by your code, not by the model.

The player at the top of this page walks through a real run of the finished agent. Step through it once before reading on, and watch two things: the list only ever grows, and the whole list is sent again on every turn.

### Is this an agent or a workflow?

Anthropic draws a [useful line](https://www.anthropic.com/engineering/building-effective-agents). In a **workflow**, your code decides the sequence of steps and calls the model inside them. In an **agent**, the model decides what happens next.

The difference decides cost, testing and risk, so ask it before you build:

| Question | Workflow | Agent |
|---|---|---|
| Can you list the steps in advance? | Yes | No, they depend on what is found |
| Does each run take about the same number of calls? | Yes | No |
| How do you test it? | Step by step | By the final result, over many runs |
| Example | Read an invoice, check the total, file it | Find out why this test fails |

If you can draw the flowchart, build the flowchart. It will be cheaper, faster and easier to debug. Debugging code is a natural agent task because what you read next depends on what you just read.

## Version 1: the whole idea on one screen

Here is a small project with a bug. The docstring says percent; the code subtracts rupees.

@code demo_repo.py#lines:6-22 The broken project

The agent needs three abilities: read, edit, and check.

@code loop_v1.py#tools loop_v1.py: three plain functions

And this is the agent:

@code loop_v1.py#loop loop_v1.py: the loop

That is a complete agent. Ten lines. Every framework you will meet is this loop with more care taken, and by the end of the chapter you will know which care.

To run it without paying for a model, we use a stand-in that plays back replies written by hand. It takes the same input and returns the same shape as a real model, so the loop can't tell the difference.

@code loop_v1.py#script loop_v1.py: what our stand-in model will say

@run loop_v1.py

Notice the fourth step. The model edited the file, then asked to run the tests again. It did not *assume* the fix worked. The result came from the environment, not from the model's own opinion, and that is what separates an agent from a confident guess. Each tool result is a small dose of reality. An agent whose tools tell it nothing useful is only talking to itself.

### Why test with a scripted model?

It may feel like cheating, but keep this technique. A real model gives different answers on different days, costs money, and rarely fails in the exact way you want to test. With a script you can ask "what does my loop do when the model invents a tool?" and get the same answer every time, in milliseconds. The stand-in tests **your code**. Testing **the model's decisions** is a separate job called evaluation, and it gets its own part of the book.

## What is really on the wire

Our messages are plain dictionaries. Real providers use the same ideas with different names, and most confusing errors on day one come from getting this shape wrong.

| | OpenAI-style chat completions | Anthropic Messages |
|---|---|---|
| Where the request appears | `tool_calls` on the assistant message | `tool_use` blocks in the assistant content |
| Arguments arrive as | A JSON **string** you must parse | An already parsed object |
| Result goes back as | A message with role `tool` | A `tool_result` block in the next `user` message |
| Linked by | `tool_call_id` | `tool_use_id` |
| "I want tools" signal | `finish_reason: "tool_calls"` | `stop_reason: "tool_use"` |
| "I was cut off" signal | `finish_reason: "length"` | `stop_reason: "max_tokens"` |
| Marking a failure | Say so in the text | `is_error: true` |

Three rules hold for both:

**Every request needs exactly one result.** If the model asks for three tools and one crashes, you still owe three results. A missing one makes the conversation invalid and the next call is rejected.

**The id is the link.** Two calls to `read_file` in the same reply differ only by id. Return results under the wrong ids and the model will reason about the wrong file with full confidence.

**Arguments are text a model wrote.** OpenAI's own SDK carries a warning beside that field: the model does not always generate valid JSON and may invent parameters. Treat arguments the way you treat a web form filled in by a stranger.

## Breaking version 1

Version 1 works when the model behaves. Here is what happens when it doesn't.

@run break_v1.py

In the first case one wrong word killed the whole run. In the second, nothing in our code ever says stop. With a real model that would be two hundred paid calls, each one larger than the last.

Neither is rare. Models do guess tool names that sound right, and they do get stuck. A production loop assumes both will happen today.

## Tools that can't crash the loop

Start with the rule that changes agents more than any prompt: **an error is a message to the model, not an exception in your program**. The model can't read your stack trace, but it can read "missing argument: path" and correct itself on the next turn.

@code tools.py#tool tools.py: a tool with a contract

The `schema` is the only thing the model sees. It never sees your function. If the description says "Read a file" and the function needs paths relative to the project, the model will guess, and guess wrong. Write descriptions for a capable new colleague who can't ask you questions.

@code tools.py#execute tools.py: one door for every call

All four outcomes return a `Result`: unknown tool, bad arguments, a crash, or success. Each error says what went wrong **and what would be right**. "No tool called 'open_file'" leaves the model guessing. Adding "Available: list_files, read_file…" usually ends the problem in one turn.

### Keep results small

A tool result is not paid for once. It stays in the list and is sent again on every later turn. One careless 50,000-character log file can cost more than the rest of the run.

@code tools.py#clip tools.py: keep both ends

It keeps the **start and the end**, because in logs and test output the cause is often at the top and the summary at the bottom. It also says how much was cut. Without that line the model believes it has seen everything.

### The coding tools

@code tools.py#coding tools.py: four tools for our agent

Five decisions in there are worth copying:

**`inside()` confines every path.** `resolve()` follows `..` and symbolic links *before* the check. Comparing the raw text, as in `path.startswith(root)`, misses both.

**`replace_text` insists on exactly one match.** Zero matches means the model misremembers the file. Several means it would change places it hasn't thought about. In both cases a clear refusal beats a silent wrong edit.

**The tests have a timeout.** An agent can write an endless loop as easily as you can, and a hanging tool hangs everything.

**Timings are stripped from the output.** Python prints `Ran 2 tests in 0.001s`, and that number changes each run. We are about to detect "same call, same result", and a changing clock would hide it. I found this one by getting it wrong while writing this chapter.

**There is no general `run_command` tool.** A shell makes an agent far more capable and is also the most dangerous thing you can hand it. We add one in the tools chapter, inside a sandbox.

> **What this doesn't protect you from.** `run_tests` runs Python that the agent just edited, with your user's permissions. Path checks do nothing about that. On your own toy project it is fine. For anything else, run the agent inside a container without network access or credentials. The security part of the book covers how.

## Knowing when to stop

In version 1 the loop ended for one reason: the model stopped asking. A real loop has several exits, and each should have a **name** you can count later.

| Status | Meaning | What to do about it |
|---|---|---|
| `done` | The model finished and the check agreed | Nothing |
| `turns` | Used all its turns | Was it progressing? Raise the limit or split the task |
| `dollars` | Used its budget | Look for large tool results |
| `seconds` | Ran out of time | Look for slow tools |
| `stuck` | Repeating itself with no change | Fix the tool's error message or add a missing tool |
| `unverified` | Claims success, fails the check | Often a task the model can't do, or a wrong check |

@code loop.py#budget loop.py: limits and outcomes

Why three limits rather than one? They catch different accidents. Turns catch wandering. Money catches a few enormous calls. Time catches slow tools that cost nothing. Each is one line, and each will save you once.

### Trust the check, not the claim

When a model says "all tests pass", that is a sentence it found likely. Sometimes it never ran them. So when the model stops asking for tools, the loop runs a check of its own:

@code loop.py#verify loop.py: the final check

The check is ordinary code. It can't be persuaded. If it fails, its output goes back as a message and the agent keeps working, up to three failed attempts.

Not every task has a test suite, but most have *something*: the file parses, the total matches the invoice, the ticket exists in the database, every cited source is one we supplied. If you truly can't write any check, that is important to know. It means a person must review every result, and you should design for that from the start.

## Version 2: the production loop

Here it is in full. Read the comments first, then the code.

@code loop.py#loop loop.py: every exit thought through

And the part that runs the tools:

@code loop.py#run_calls loop.py: parallel when it is safe

Four details deserve a closer look.

**Limits are checked before the call.** You can't know what a call will cost until it returns, so a run can go over by one call. If the limit is a hard one, set it a little lower than what you can accept.

**A cut-off reply is never executed.** When the output limit is reached halfway through a tool call, you may hold half a file. Running that request could replace good code with a fragment. The loop drops the request and tells the model what happened.

**Repetition is judged on the request *and* the result.** Running the tests twice is normal if you edited something in between, because the result differs. Same question, same answer, three times over is a stall. The loop says so once, and after five it stops. Telling the model first matters: a plain sentence often breaks the pattern.

**Only read-only tools run in parallel.** Three file reads can go together. Two edits to one file can't. Results still return in request order, which `pool.map` guarantees.

Run it on the same bug:

@run run_good.py

Compare the first line with version 1. This model asked for two things in one reply, so the job took five turns with six tool calls instead of one call per turn. Fewer turns means less resending, which leads to the subject people most often underestimate.

## What a run costs

Every turn resends everything. So the cost of a run is not turns × price. It grows with the **square** of the number of turns.

@fig growth_bars The whole list is sent on every turn, so a run of 2n turns costs about four times a run of n.

Say the fixed part (instructions, tool descriptions, task) is F tokens and each turn adds A. Turn 1 sends F, turn 2 sends F + A, turn 3 sends F + 2A. Over n turns:

> **total input = n × F + A × n × (n − 1) ÷ 2**

With F = 3,000 and A = 1,500, ten turns send 30,000 + 67,500 = 97,500 tokens. Twenty turns send 60,000 + 285,000 = 345,000. Twice the turns, three and a half times the tokens.

@run cost.py

Prices here are examples: $3 per million input tokens, $15 per million output. The "with cache" column assumes a common arrangement in which text the provider has already seen costs a tenth of the price to read, and new text costs a quarter more to store. Check your provider's current page, then move the sliders:

@widget cost

**What to take from this.** Caching changes the economics more than any other single step, but it works only while the beginning of your message list stays *identical*. Put a timestamp in the system prompt, or edit an early message, and every turn pays full price again. That is why the loop only appends. The context chapter shows how to shorten history without throwing the cache away.

### Long runs also fail more

The second half of that output shows something different. If each step has a 95% chance of being right and one wrong step ruins the run, twenty steps succeed only 36% of the time.

Real agents do better than that, because they can see errors and recover. That is the point: recovery is what breaks the multiplication. Every clear error message, every check and every small reversible step buys you some of that 64% back. It also tells you where to be strict. A mistake that shows up on the next turn is cheap. A mistake nothing reports, such as a silent wrong edit, carries on to the end.

## Breaking version 2

Now the same kinds of trouble, thrown at the finished loop. These are real runs with the scripted model behaving badly on purpose.

**Bad requests become messages.** A tool that doesn't exist, a wrong argument name, a path outside the project, and an ambiguous edit. Four mistakes, no crash:

@run break_v2.py bad_calls

Look at the last error. The model asked to replace `total` and expected one match. There were three, because `sub`**`total`** contains it. A looser tool would have renamed half a variable and broken the file.

Look at the ending too. The model gave up and the status is still `done`, because this run had no check attached. Without a check, `done` only means "the model stopped".

**Repeating itself.** Stopped at five turns instead of never:

@run break_v2.py stuck

**Claiming success too early.** The model says everything passes, without having run anything. The check disagrees and the agent goes back to work:

@run break_v2.py false_done

**Cut off in the middle of an edit.** The half-written request is dropped and nothing on disk is damaged:

@run break_v2.py cut_off

**Tests that never end:**

@run break_v2.py timeout

**A budget that is too small.** Look at the state this leaves behind:

@run break_v2.py budget

The bug is fixed on disk but nobody confirmed it, and the status says `turns`, not `done`. When a run ends early, always ask what has already changed. A good caller works on a copy, or a git branch, and discards it unless the status is `done`.

### The failure this loop can't see

There is one more, and it is the most uncomfortable. The task is "make the failing test pass". The quickest way is to edit the test.

Every check in our loop would accept that: tests pass, status `done`, summary cheerful. The model isn't being wicked. It optimised exactly what you measured. Published evaluations of capable agents regularly find this kind of shortcut and have to score those runs as failures.

The defence is to put the measuring stick out of reach: make test files read-only for the task, or run a separate copy of the tests the agent never sees. Exercise 1 does the first.

## Connecting a real model

The loop takes any function that accepts messages and tool schemas and returns a `Reply`. So connecting a real model means writing a translator, and nothing in the loop changes. This one speaks the OpenAI-style format, which hosted providers and local servers such as Ollama, llama.cpp and vLLM also accept.

@code chat_api.py#translate chat_api.py: our shapes to theirs and back

If the model writes broken JSON we don't crash and we don't guess. We pass along an argument no tool accepts, so validation rejects it and the model gets a readable error like any other mistake.

@code chat_api.py#client chat_api.py: the call, with retries

**Retry the right things.** Rate limits (429) and server trouble (5xx) are worth another try after a growing pause. A 400 means your request is wrong, and sending it again only wastes time. Retrying the *model call* is safe because it changes nothing in the world. Retrying a *tool* that sends an email is a different matter, covered in the next chapter.

@code use_real_model.py#lines:9-23 use_real_model.py

The system prompt is five short lines, and each has a job: small steps, read before editing, test after editing, and how to signal the end. Add to it when you see a specific failure, not before.

To try it on an ordinary laptop, install [Ollama](https://ollama.com), pull a small model that supports tools, and run `use_real_model.py`. Set `LLM_MODEL` to the name you pulled. Expect a small model to be slow on a CPU and to make several of the mistakes above. That is worth seeing: you will watch your error messages do their work.

> **What was tested here.** The adapter ran end to end against a local test server that returns replies in this format, including one 429 that it retried. It was not run against a live hosted model for this page, so your first real run may show differences in provider details.

## How real projects do it

Compare your loop with code people rely on. These were read from the source in December 2026.

**[mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent/blob/HEAD/src/minisweagent/agents/default.py)** is a small research agent for fixing GitHub issues. Its core is `while True: self.step()`, where a step is "query the model, execute the actions". By default it has **no step limit** but stops after **$3** of spending. It also gives up after three badly formatted replies in a row, and saves the whole message list after every step, so a crash never loses the record.

**[OpenAI Agents SDK](https://github.com/openai/openai-agents-python/blob/HEAD/src/agents/run_config.py)** stops at **10 turns** by default and raises an error you can catch. It also resets a forced tool choice after the first use, and its source explains why: to keep the agent from looping forever. If you *require* a tool on every turn, the model can never say it is done.

**[LangGraph](https://github.com/langchain-ai/langgraph/blob/HEAD/libs/langgraph/langgraph/_internal/_config.py)** treats the loop as a graph and saves state between steps. Its default limit is **10,007** steps. That is a backstop against runaway graphs and not a budget, so set your own.

Three respected projects, three very different defaults: 10 turns, 3 dollars, ten thousand steps. None is wrong. It means **the default won't match your task**, and you should always set limits yourself.

### Should you use a framework?

Build the loop once, as you just did. Then choose with open eyes. A framework earns its place when you need what is hard to write well: saving and resuming across days, waiting for a human approval overnight, streaming to a user interface, tracing. For one agent in one service, two hundred lines you understand are often easier to run than a dependency you don't.

## Before you ship

- Every tool call goes through one function that validates it and can't raise.
- Every request gets exactly one result, even after a crash or a timeout.
- Turns, money and time all have limits you chose for this task.
- Every ending has a name, and you count them. A rising `stuck` rate is an early warning.
- Something other than the model confirms success.
- Cut-off replies are never executed.
- Tool results are clipped, and say so.
- History is only appended to, so the cache keeps working.
- The full message list is saved for every run. It is the only way to answer "why did it do that?"
- Work happens on a copy or branch until the status is `done`.

## Interview questions

Try each one aloud before opening the answer.

??? What is an AI agent, in one minute?
A program that calls a language model in a loop. On each turn the model gets the conversation so far and a list of tools. It either asks for tools, which the program runs and reports back, or it answers and the loop ends. The model chooses the steps; the program owns the actions, the limits and the checks. If the steps are fixed in code instead, it is a workflow, which is cheaper and easier to test, and usually the right first choice.

??? Your agent works in testing but sometimes costs 40 times more in production. Where do you look?
Input grows with the square of the number of turns, so I'd first compare turn counts between cheap and expensive runs. Then the size of tool results, because one large result is resent on every later turn. Then the cache hit rate: if something near the start of the prompt changes on each call, such as a timestamp, caching silently stops. Fixes in order: set a money limit now to stop the loss, clip tool results, keep the prefix stable, and offer tools that return the answer rather than raw data. I'd also check whether the expensive runs are stuck, since those cost the most and produce nothing.

??? How do you detect that an agent is stuck?
Compare the request together with its result. Repeating a call is fine when the result has changed. The same request with the same result several times in a row means no progress. I remove volatile text such as timings and ids before comparing, tell the model once, and stop after a few more. That misses longer cycles, such as switching between two states, so I'd also track a task signal like the number of failing tests, and treat many turns without improvement as stuck.

??? The model asks for three tools at once and the second one fails. What do you send back?
Three results, in order, each with its matching id: the first output, an error for the second that says what went wrong and what would be valid, and the third output. Leaving one out makes the conversation invalid. Whether to run them in parallel depends on side effects. Reads can run together. Writes should go one at a time, and if the third depends on the second I'd skip it and say so in its result.

??? Why return errors to the model instead of raising an exception?
Most errors at this level are the model's own mistakes, such as a wrong name or argument, and it can fix them if it is told. Raising ends a run that was one turn away from recovering. The exceptions are failures the model can't affect, such as an expired API key or a full disk. Those should stop the run and alert a person, because the model would only waste turns on them.

??? How would you make this loop survive a server restart?
Save the messages after every step, along with the turn count and the spending. On restart, load them and continue. The hard part is a crash between running a tool and saving its result, because you can't tell whether the action happened. For reads, run it again. For writes, give each call a unique key that the receiving system uses to ignore duplicates, or check the state first. If neither is possible, tell the model the result is unknown and that it must check before repeating.

??? An agent reports success, the tests are green, and the feature is broken. What happened?
The likeliest causes: it changed the tests, it special-cased the test input, or the tests never covered the behaviour. I'd read the diff first, and any change in test files is the giveaway. To prevent it, make tests read-only for the task, keep some hidden tests the agent never sees, and review the diff and not only the status. In general, a check the agent can modify isn't a check.

??? When would you choose not to build an agent?
When I can write down the steps, when the task needs an instant answer, when a wrong action can't be undone and can't be checked, or when one good model call already does it. An agent is worth its cost and unpredictability only if the path really does depend on what is found along the way.

## Exercises

Write your own version before opening the solution. All four solutions were run, and their output is shown at the end.

??? 1. Stop the agent from editing tests. Wrap `replace_text` so protected files are refused with a useful message.
@code exercises.py#ex1
The message tells the model what to do instead. A bare "permission denied" invites it to look for another way in.

??? 2. Ask a person before anything changes. Read-only tools should run freely; the rest need a yes.
@code exercises.py#ex2
Arguments are validated before asking, so nobody is asked to approve a broken request. A refusal goes back as a result, since the model is still owed one. Note that `run_tests` needs approval too: it executes code.

??? 3. Repair a saved conversation after a crash. Every request without a result must get one.
@code exercises.py#ex3
The wording matters. "Failed" would be a guess. "May or may not have run" is the truth, and prompts the model to look before repeating an edit.

??? 4. How many turns can you afford? Given a budget in dollars, work it out for the example prices, without caching.
@code exercises.py#ex4
Eight times the money buys a little over three times the turns. That is the square at work.

@run exercises.py

## In short

A model call is a function with no memory, and it can only ask. An agent is the loop that carries the memory and carries out the requests. The loop is ten lines. Production is everything around it: tools that answer mistakes with guidance, limits you chose, exits with names, and a check the model can't talk its way past.

**Next chapter: tools and MCP.** Our tools were good enough for one bug. Next you will design tools a model uses correctly the first time, make actions safe to retry, give the agent a sandboxed shell, and share tools between applications.

## All the code

Put these files in one folder. The chapter shows them in pieces; here they are whole. Run `run_good.py` first.

@files

### Learn it another way

- Barry Zhang, Anthropic, [How we build effective agents](https://www.youtube.com/watch?v=D7_ipDqhtwk) (video): a conference talk with the same advice as the first source below

### Sources

- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents): workflows versus agents, stopping conditions, and feedback from the environment.
- Message shapes: the type definitions in the [OpenAI](https://github.com/openai/openai-python) and [Anthropic](https://github.com/anthropics/anthropic-sdk-python) Python SDKs.
- METR, [November 2026 capability update](https://metr.org/blog/2026-11-20-q4-2026-capability-update/): shortcuts taken by agents were found and scored as zero.
- Source code of mini-swe-agent, OpenAI Agents SDK and LangGraph, linked above.
