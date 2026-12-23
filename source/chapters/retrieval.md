@include open/retrieval

## The whole road, once

Two things happen at different times. **Once, in advance**, you prepare the documents. **On every question**, you search and answer.

@old rag-overview Left: done when documents change. Right: done for every question.

In this chapter we build the search half over a small help centre of 18 passages, with 16 questions where we know the right passage. Knowing the right answer is the key. It lets us *measure* the search instead of admiring it.

## Cutting documents into pieces

A 40-page manual is too much to hand over for one question, so documents are cut into **chunks**. Where you cut matters more than people expect.

@code retrieval/chunk.py#heading chunk.py: cut at headings, and keep the heading with the text

@run retrieval/chunk.py

Look at the first version. "It" is separated from "ems marked Final Sale", so one rule is split across two pieces. Worse, a piece that says "This does not apply if they arrive faulty" is useless if you can't see *what* doesn't apply.

The second version cuts where the author did, and copies the heading into each piece, so every piece makes sense alone. The test for a good chunk is simple: **would a stranger understand it without the rest of the page?**

A sensible starting point:

- Cut at headings and paragraphs. Aim for a few hundred words.
- Put the document title and heading at the top of each piece.
- Keep tables and code blocks whole.
- If a section is too long, cut it with a small overlap.

@old rag-chunking Search small pieces, because they match precisely. Hand over the section around them, because it explains.

Before cutting there's an unglamorous step that decides a lot: reading the file properly. PDFs give you page headers in the middle of sentences, two columns mixed together, and tables turned into word soup. Open ten of your extracted texts and read them. Many "bad search" problems are really bad extraction.

## Search by word

Word search counts shared words, with two corrections. A **rare** word says more than a common one: "E-4471" beats "order". And a **long** page contains more words by luck, so its matches count a little less.

@code retrieval/search.py#bm25 search.py: BM25, the standard word search

This formula is called **BM25**. It's decades old, needs no model, and is still hard to beat for names, codes and exact terms. As in real search engines, very common words are skipped and plurals are treated like singulars.

## Search by meaning

Turn each passage into a list of numbers, so that similar meanings land close together. Turn the question into numbers the same way, and take the nearest passages. The tokens chapter introduced this as **embeddings**.

@code retrieval/search.py#meaning search.py: average the meanings of the words

@old rag-embeddings Documents are embedded in advance, the question at search time, with the same model.

This is a deliberately simple version: it uses real, published word vectors, and averages them. Averaging loses word order, so "dog bites man" and "man bites dog" come out identical. Real systems use an **embedding model**, a small transformer that reads the whole sentence. They work much better than what you'll see below.

With a million passages you can't compare the question with each one. A **vector index** (HNSW is the common kind) finds *nearly* the closest ones by hopping between neighbours. It's far faster, and it occasionally misses a match.

## Merge them, then measure

Word scores and meaning scores are on different scales, so you can't add them. Use only the **places**: first, second, third. Each list gives a passage points for its place, and the points are added.

@code retrieval/search.py#fuse search.py: reciprocal rank fusion

Now the test.

@run retrieval/search.py

This isn't the result I expected to show you. Merging is standard advice, and here it made the first place **worse**: 6 instead of 9. The meaning search is weak because of my simple averaging, and mixing a weak list into a good one drags it down.

With a proper embedding model, merging usually helps, which is why it's standard. But "usually" isn't "always", and the only way to know is to measure on your own questions. If I hadn't measured, I'd have shipped the worse version and felt modern about it.

@old rag-hybrid The usual setup: two searches, one merged list, then a reranker for the final order.

### The row at the bottom

The last row is perfect. What did it do? Look at where the plain searches failed.

@run retrieval/misses.py

"My earphones broke after eight months" shares no word with "Headphones carry a one year warranty". The customer and the author use different words. So I added a line of **customer words** to each page before indexing it, such as *broke, repair, earphones*. In real systems, a model writes these lines: "which questions does this passage answer, and in what words would people ask them?"

@code retrieval/search.py#hints search.py: search the page and its hint line together

16 out of 16. Should you believe it? **No.** I wrote those hints knowing the 16 questions. That's the leak from the measuring chapter: I tuned on the test.

So I then wrote eight fresh questions and didn't touch the hints. That's the last line of the output: 3 of 8, against 2 for plain words. Hints helped a little. The honest result is a long way from 100%.

Remember this when someone shows you a perfect search demo. Ask who wrote the questions, and when.

@widget search

## Put the best one first

After the first search you have perhaps fifty candidates. A **reranker** is a second model that reads the question and one passage *together* and scores the match. It's slower and more accurate than comparing two lists of numbers made separately. So use the cheap search on everything, and the careful one on fifty.

@old rag-rerank Fifty go in, five come out.

Why not send all fifty to the model and skip this? You pay for every token, on every question. Extra passages also distract the model, and a wrong but similar one ("Refund rules, 2019") can end up in the answer.

You now have two different numbers to watch:

- **Recall@50** for the first search: is the right passage among the fifty at all? If not, nothing later can fix it.
- **Precision of the final five**: how many are really useful?

## Let the model search

Some questions can't be answered by any single search. "Can I send back order 1042?" The answer isn't in the question. You have to look up the order first to learn that it was a Final Sale item, and *then* look for that rule.

@code retrieval/agentic.py#loop agentic.py: the same tools, used step by step

@run retrieval/agentic.py

(The "model" here is a fixed script, so that the page always shows the same run. The searches are real.)

This is **agentic search**: give the model search tools and let it decide what to look for next. Coding agents work this way. They use plain tools like listing files and `grep`, read what they find, and search again. For code this is often enough without any vector index, because code is full of exact names, and an index goes stale with every edit.

| | One search in advance | Agent that searches |
|---|---|---|
| Speed | one search, then answer | several model calls |
| Cost | low and predictable | higher, and it varies |
| Good at | "What is the return period?" | "Why did this order fail?" |
| Fails by | missing the page | wandering, or stopping too early |

A sensible order: start with one good search. Move to steps when your failed questions really need two facts from two places. Limit the number of steps. And note that a good search tool is useful either way, because agents search badly with bad tools.

@old rag-ingestion The preparation side in full. Each step can be tested on its own.

## Interview questions

??? Walk me through a RAG system.
In advance: extract text, cut it into chunks that make sense alone, embed them, and store them with details such as source, date and who may see them. Per question: tidy the question, search by word and meaning with the access filter applied, merge, rerank, and give the best few to the model with instructions to cite them. Measure search and answers separately.

??? Why combine keyword and vector search?
They fail in different places. Vectors miss exact codes and rare names; keywords miss different wording. Merging by place covers both. I'd still measure it, because a weak retriever can pull a good one down.

??? How do you choose a chunk size?
By testing on real questions, starting from the document's own structure. Small chunks match precisely but lack context; large ones bring noise and cost. A common compromise is to search small pieces and return the section around them.

??? The answer is wrong. How do you find out why?
Look at which passages were retrieved. If the right one isn't among the first candidates, it's extraction, chunking or search. If it was found but ranked low, reranking. If the model had it and still answered wrongly, it's the prompt or the model. Fix the first broken step.

??? Context windows hold a million tokens now. Is retrieval dead?
No. Sending everything costs money and time on every question, gets less reliable as text grows, and doesn't solve access rights or freshness. For a small, stable set of documents, though, putting everything in a cached prompt is simpler and often better. I'd try that first below perhaps a hundred thousand tokens.

??? When would you use agentic search?
When questions need several facts that depend on each other, or when the right search terms only become clear after reading something. I'd cap the steps and compare it with a single search on the same questions, because it costs several times more.

??? What does an approximate index give up?
A little recall: it may miss a true nearest neighbour, in exchange for searching millions of vectors in milliseconds. You can tune that balance, and you should measure it against an exact search on a sample.

## Exercises

??? 1. Write a chunker with overlap for plain token lists. What should happen at the end of the document?
@work rag-chunking 1,000 tokens, pieces of 300, overlap of 50

??? 2. Merge two rankings with reciprocal rank fusion. What happens when the two searches disagree completely?
@work rag-hybrid Word search, then the merge

??? 3. Write one hint line for `account/password` that you think would catch "I need a new passcode". Then write three more questions a customer might ask, *before* you test. How many work?
"passcode, PIN, login" fixes that question. The three you wrote first are the honest test. Most people find one or two still fail.

??? 4. Take ten questions from your own work, with the document that answers each. Test your current search on them.
Ten is enough to find the biggest problem, and it takes an hour. This is the most useful exercise in the chapter.

## In short

- If the right passage isn't found, no model can save the answer. Measure search on its own.
- Cut where the author cut, and make each piece understandable alone.
- Words for codes and names, meaning for different wording. Merge, then check that merging helped.
- Never trust a score on questions you tuned for. Keep fresh ones.
- Rerank fifty, send five.
- Let the model search in steps when one fact leads to the next.

@files retrieval/pages.py retrieval/chunk.py retrieval/search.py retrieval/misses.py retrieval/agentic.py

### Learn it another way

- Lance Martin, freeCodeCamp, [Learn RAG from scratch](https://www.youtube.com/watch?v=sVcwVQRHIc8) (video): a full course in Python
- Anthropic, [Contextual retrieval](https://www.anthropic.com/news/contextual-retrieval): adding context to each chunk, with measurements
- [Introduction to Information Retrieval](https://nlp.stanford.edu/IR-book/) by Manning and others (free book): the background for BM25 and evaluation
