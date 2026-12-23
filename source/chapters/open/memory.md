An agent is handling an order. It charges the card, and then the server restarts. The agent starts again from the top. What happens to the customer?

## The card that was charged twice

The task has four steps. We crash it after the second, with and without a written record of what was done.

@code open/memory.py#lines:1-99 memory.py: try it yourself

@run open/memory.py

The fix is a list on disk. Each finished step is written down, and after a restart the agent skips what's already there. This is called **durable execution**, and it matters for any agent that spends money, sends messages or runs longer than a server stays up.

One gap remains, and interviewers like it: what if the crash comes *after* charging the card but *before* writing it down? The answer is to send the payment provider a unique id with the charge, so a repeat is recognised and ignored.

This chapter covers that kind of memory, for finishing a task, and the other kind: what an assistant should remember about you next week.
