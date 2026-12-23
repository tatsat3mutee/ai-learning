@include open/memory

## The gap in the journal

Let's look for that gap properly. The task has eight places where a crash can happen: before each action, and after each action but before writing it down. The program tries **all eight**, restarts each time, and counts how often the card was charged.

@code memory/durable.py#task durable.py: a journal in a small database

@code memory/durable.py#test durable.py: crash everywhere, on purpose

@run memory/durable.py

The journal alone is safe in seven places out of eight. The eighth is point 4: the card was charged, and we died before noting it. After the restart the journal says "not done", so we charge again.

You can't close this gap by writing it down sooner. If you write *before* acting, a crash in between means the card is **never** charged and the journal says it was. Two separate systems can't be updated in one instant.

The way out is to make the repeat harmless. Send a **request id** with the charge, the same one every time. The bank sees that it has already handled that id and does nothing. An action you can safely repeat is called **idempotent**, and the id is an **idempotency key**. Payment providers support it.

For each action your agent takes, ask: *what happens if this runs twice?*

| Action | Twice is | What to do |
|---|---|---|
| Reading a file, searching | harmless | nothing |
| Setting a status to "shipped" | harmless, same result | nothing |
| Charging, sending email, adding a row | a real problem | send a request id, or check first whether it's done |

You don't have to build the journal yourself. Tools such as Temporal, DBOS and the checkpointers in agent frameworks do this. They don't remove the need for request ids.

## When a call fails

Networks fail all the time, so agents retry. First sort the errors:

- **Try again:** timeouts, "too many requests", server errors.
- **Don't:** a wrong argument or a missing permission. It'll fail the same way. Give the message to the model so it can change something.

Then decide how long to wait. Waiting 1, 2, 4, 8 seconds gives a struggling service room. There's a trap, though. Say a service goes down and 1,000 agents all start waiting at the same moment.

@code memory/retry.py#storm retry.py: a 20-second outage, two ways to wait

@run memory/retry.py

With equal waits, all thousand come back in the same second, overload the service, wait equally, and come back together again. Four minutes later it still isn't over. With **random** waits they spread out, and everyone is served 35 seconds after the service returns. One random number makes the difference. It's called **jitter**.

@old h-failures Failures come in through tools, and the loop makes them grow.

Long runs fail in quieter ways too:

- **Going in circles.** The agent tries the same call again and again. Stop when the same call with the same arguments appears three times.
- **Drifting.** After fifty steps it's solving a slightly different problem. Restate the goal at the end of the context from time to time.
- **Declaring victory.** It says "done" when it isn't. Check with something outside the model, such as running the tests.
- **Endless spending.** Set limits on steps, tokens, time and money before you start.

## Waiting for a person

Some steps need a yes: a refund above ₹10,000, a deletion, an email to every customer. The person may answer in ten seconds or on Monday.

Don't keep a program running until then. Save the state, stop, and start again when the answer comes. With a journal you already have what you need: waiting for approval is just a very long pause between two steps.

@old case-langgraph Work is a graph of steps, and the state is saved after each one.

Here is that idea in full: a tiny runner that survives a crash, stops for approval, and continues.

@work case-langgraph Checkpoints, a crash, and a human yes

The checkpoint saved 10,000 tokens of repeated work in this small example. On a run of several hours, that's the difference between "resume" and "start again".

Show the person what will actually happen: the exact email, the exact amount. "The agent wants to use send_email. Allow?" teaches people to click yes.

@old h-runtime What production adds around the simple loop from the agent chapter.

## Remembering a person

Now the other kind of memory: what should still be known next week?

The simple idea is to save all conversations and search them. It works badly. Old and new facts look alike, and "I live in Pune" from March beats "I moved to Kochi" from June if it happens to match better. It's better to save **short facts**, with some care.

@code memory/remember.py#store remember.py: small facts, with source and date

@code memory/remember.py#use remember.py: four things to remember

@run memory/remember.py

Four decisions are hidden in those few lines:

- **New replaces old.** Asha moved, so only Kochi comes back. The old row stays, marked as replaced, so you can explain what the system knew and when.
- **Only the person can write.** The last fact came from an email, and it was refused. If anything the agent reads can become memory, an attacker needs to fool it only once, and it stays fooled in every later conversation. The injection chapter calls this memory poisoning.
- **Fetch only what fits.** A delivery question gets the city, not everything known about her. That's cheaper, and less unsettling.
- **Forgetting works.** People can ask you to delete what you know. If facts are scattered across logs and search indexes, you can't.

@old h-memory What gets written decides what helps later.

What's worth saving? Something that will still be true next month and would change an answer: a language, a city, a standing preference. Not moods, not the state of today's task, and nothing sensitive without a clear reason and permission. Let people see and edit the list.

There's a simple form that works well for coding agents: a **notes file** in the project. It says how to run the tests, which conventions to follow and what was decided. People can read it, review it and keep it in version control.

| Lasts for | Example | Lives in |
|---|---|---|
| this turn | what the model reads now | the context window |
| this task | which steps are done | the journal |
| weeks | "answers in Hindi" | the facts store |
| everyone | the return policy | your documents, through search |

The last row is a common confusion. Company knowledge isn't memory. Keep it in documents that someone owns.

## Interview questions

??? An agent must charge a card exactly once. How do you guarantee that?
Exactly-once delivery isn't possible across two systems, so I aim for "at least once, and harmless to repeat". Record finished steps durably, retry after crashes, and send the payment provider the same idempotency key on each try. Then test by crashing at every step.

??? What is durable execution?
Each step's result is saved before moving on, so after a crash the task continues from the last finished step instead of the start. It suits long tasks, tasks that wait for people, and anything with side effects.

??? Why add randomness to retries?
Clients that fail together would retry together, and hit the recovering service in waves. Random waits spread them out. I'd also cap the number of tries and stop calling for a while if failures continue (a circuit breaker).

??? How would you design long-term memory for an assistant?
Short facts with person, topic, source and date. The newest replaces the old. Write only from what the person said, never from documents or web pages. Fetch by relevance, keep it small. Give people a way to see, correct and delete. Measure whether it improves answers.

??? What are the risks of memory?
Outdated facts stated confidently, private details appearing in the wrong place, one person's facts reaching another, and poisoned entries that survive across sessions. So: scope every read by user, record sources, and allow deletion.

??? How do you stop an agent that runs forever?
Hard limits on steps, tokens, time and money, enforced by the loop and not by the prompt. Detection of repeated calls. And an outside check for "done".

## Exercises

??? 1. Write a retry with growing, random waits that gives up after a few tries.
@work h-failures Backoff with jitter

??? 2. In `durable.py`, write to the journal *before* the action instead of after. Which crash points are bad now, and what goes wrong?
The double charge disappears, and a new failure appears: a crash between the note and the action means the card is never charged, and nobody notices. For money, a harmless repeat is better than a silent gap.

??? 3. Asha says, "Actually I'm only in Kochi until March." What should be saved?
The fact needs an end: "in Kochi until March", with a date after which it isn't used. A system that stores only "lives in Kochi" will be wrong in April. Many facts have a shelf life.

??? 4. For each tool your own agent has, write down what happens if it runs twice.
Most teams find at least one email, ticket or payment that would be duplicated.

## In short

- Write down each finished step. After a crash, continue instead of starting again.
- Between acting and writing it down there's always a gap. Make repeats harmless with a request id.
- Test by crashing everywhere.
- Retry only errors that can go away, with random waits and a limit.
- Waiting for approval is a saved pause, not a running program.
- Remember short facts, from the person only. New replaces old, and forgetting must work.

@files memory/durable.py memory/retry.py memory/remember.py

### Learn it another way

- Temporal, [What is durable execution?](https://temporal.io/blog/what-is-durable-execution): the idea from the people who made it popular
- AWS, [Exponential backoff and jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/): the retry experiment, with graphs
