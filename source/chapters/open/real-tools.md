A customer is charged twice. Your agent has to find out why, prove it, and give the money back. It might guess wrong the first time. And before any money moves, a person must agree, who may be at lunch.

## When a loop isn't enough

You can write this with a `while` loop, and for a first version you should. The agent chapter did. Then somebody asks:

- "It guessed something that isn't in the logs. Can it check itself, but only once?"
- "Can it wait until tomorrow for an approval, and survive a restart tonight?"
- "This one took forty seconds and cost ten times more than usual. Why?"

Each of these is easy to add badly. **LangGraph** answers the first two, and **Langfuse** the third. You'll see both names in most job descriptions.

This chapter uses the real libraries, not imitations. Its examples come from two open projects by the author of this book: an [M.Tech project](https://github.com/tatsat3mutee/mtech-teleco-multiagent-project) that investigates telecom bills with four agents in LangGraph, and [Grounded RAG](https://github.com/tatsat3mutee/grounded-rag), a document service in Java that looked at LangGraph and said no. The second one may teach you more.
