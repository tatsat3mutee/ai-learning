Your company has three help pages. A customer asks: "How long do I have to send a purchase back?" Which page answers it?

The one about returns, obviously. But look closely: that page never uses the words *send*, *back* or *purchase*.

## Two ways to search, and both fail

A search can match the **words** or the **meaning**. Try both, on two questions. Here a small list of synonyms stands in for real meaning search.

@code open/retrieval.py#lines:1-99 retrieval.py: try it yourself

@run open/retrieval.py

Matching words sends the first customer to the shipping page, because it shares the word "long". Matching meaning gets that one right, then finds nothing for the error code, because a code has no meaning. It's just a code.

Real systems therefore do both and merge the results. That's one of the six steps in this chapter: read the documents, cut them into pieces, index the pieces, search by meaning and by word, reorder what comes back, and hand the best few to the model. The pattern is called **RAG**, retrieval-augmented generation. If the right piece isn't found, no model can save the answer.
