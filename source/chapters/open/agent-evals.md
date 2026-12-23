You ask your agent to fix a bug. It works. Is the agent good?

Ask it to fix the same bug four more times.

## Works once, or works every time?

Here are 200 tasks for an agent that succeeds on 80% of tries, whichever task it's given. We test it once per task, then five times.

@code open/agent-evals.py#lines:1-99 agent-evals.py: try it yourself

@run open/agent-evals.py

All three numbers describe **the same agent**. A demo shows you the last one. A single test run shows you the first. A customer who relies on it every day lives with the second.

So agents need to be tested more than once per task. They also need to be tested in parts: when a system that searches, reasons and uses tools gives a wrong answer, one score can't tell you which part broke. And a right answer can hide a bad route, such as reading a file it had no business opening. This chapter covers all three: the parts, the whole, and the repeat.
