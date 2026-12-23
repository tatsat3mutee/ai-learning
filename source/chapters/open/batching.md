Five people ask a question at the same moment, and your machine can work on two at a time. One needs nine words, the others two to four. In what order should you serve them?

## Don't wait for the slowest

Compare two ways: serve in fixed pairs, or give a seat to the next person the moment someone finishes.

@code open/batching.py#lines:1-99 batching.py: try it yourself

@run open/batching.py

Same machine, same work, about a quarter less time. In fixed pairs, person A finishes early and the seat stays empty until B is done. Refilling at once keeps the machine full.

This is **continuous batching**, and it's the main reason serving engines such as vLLM get so much more out of a GPU. It works because reading the model's weights from memory is the slow part, and one reading can serve many people. In this chapter we build the scheduler, then look at a trick that speeds up a single person: guess several words ahead and check them all at once.
