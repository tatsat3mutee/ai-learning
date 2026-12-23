@include open/grounding

## Ask for proof, then check it

"Please cite your sources" helps a little. The model will happily add [1] after a sentence that source 1 doesn't support. A citation is a claim like any other, so it has to be checked.

Make checking possible by asking for more than a number. For each claim, ask for the **source** and the **exact words** that support it. (The API chapter showed how to get answers in a fixed structure.)

@code grounding/check.py#answer check.py: each claim brings its evidence

Now ordinary code can check two things: does the quote really appear in that source, and does the claim contain a number the quote doesn't?

@code grounding/check.py#check check.py: no model needed

@run grounding/check.py

The free-shipping claim came with an invented quote. The 60 days came with a true quote that says something else. Both are caught, instantly and for free.

**Now look at the last line.** "You can return it even after using it" was kept, and it's the *opposite* of its quote. The quote is real and there's no number to compare. Code can check that the words are there. It can't check what they mean.

For that you need a second kind of check: give a model the claim and the quote, and ask only "does this quote support this claim? yes, no, or partly." That's an easier job than writing the answer, so a small model often manages it. Check it against your own judgement on fifty examples first. The graders chapter shows how.

@old rag-grounding Find, answer with proof, check, then show it or fall back.

Order the checks from cheap to expensive. Code first, on every answer. A model second, on what's left, or only where a mistake would hurt.

## Understand the question first

People don't write search queries. They write "When do I get it back?"

@code grounding/followup.py#follow followup.py: search what they said, then what they meant

@run grounding/followup.py

"It" was the voucher payment. The search didn't know that and found the page about sending items back. A model would have answered confidently from the wrong page.

So before searching, let a small, fast model rewrite the last message using the chat: *write it as a question that makes sense alone.* This one step fixes most follow-up problems.

Other rewrites worth knowing:

- **Split** a double question: "Compare the WX-200 and the WX-300" needs two searches.
- **Pull out filters:** "invoices from March" should filter by date, not search for the word March.
- **Leave exact codes alone.** A helpful model may "correct" E-4471 to something nicer. Keep the original text as a second search.

@old rag-query What happens between the customer's words and the search.

## Know when you don't know

A customer asks something your documents don't cover. The search still returns its best matches, because it always does. Now the model has irrelevant text and a question, and a strong habit of being helpful. That's where invented answers come from.

You need a rule for *not* answering. Here's a simple one: how many of the question's important words appear in the best page? I tried it with 24 questions the help centre can answer and 8 it can't.

@code grounding/decide.py#decide decide.py: is this question covered at all?

@run grounding/decide.py

Read the table from top to bottom. A strict rule refuses every question it can't answer, and also turns away 16 of 24 customers it could have helped. A loose rule helps everyone, and lets three bad ones through. There's no setting without a cost, only the balance you choose, as with the fraud detector.

Then look at the three lines at the bottom. "Is the WX-300 waterproof?" finds the WX-300 page, which is the right page and *doesn't say*. No search score can notice that. Only reading can. So you need both: a score to catch questions far outside, and an instruction to the model for the ones close by:

> Answer only from the passages. If they don't contain the answer, say what you did find and what is missing.

Saying what *is* there makes the refusal useful: "The WX-300 page lists battery life and noise cancelling, but nothing about water. Shall I ask the product team?" That's a better answer than a guess or a flat "I don't know".

### Try again, once

If the first search fails, the wording may be the problem. Have a small model judge the passages. If they're poor, rewrite the question, search again, and *then* give up politely.

@old rag-corrective One retry, then an honest way out.

The limit matters. Without it, an unanswerable question becomes a long, expensive loop.

## Don't pay for the same answer twice

Many customers ask the same things. Store the answer and reuse it. That's the easy part. The hard part is never reusing it **wrongly**, and that is decided by the key you store it under.

@code grounding/cache.py#cache cache.py: everything that can change the answer goes into the key

@run grounding/cache.py

- **Customer:** without it, one customer sees another's prices.
- **Document version:** edit a page and every old answer is skipped automatically. You don't have to hunt for what to delete.
- **Prompt and model version:** otherwise your improvement stays invisible until the cache expires.

There's also a tempting shortcut called **semantic caching**: reuse an answer when a new question is *similar*. Be careful. "Can I return it within 30 days?" and "Can I return it after 30 days?" are very similar and have opposite answers. Use it only where a mix-up does no harm.

Reusing the unchanged *beginning of a prompt* is a different thing, with no such risk. The context chapter covers it.

## How an answer engine puts it together

Search assistants on the open web follow the same steps with one more problem: the sources themselves may be bad.

@old case-perplexity-rag Search, rank, read, answer with numbered sources.

Three ideas carry over to your own system. Number the passages in the prompt so citations are easy to check. Take the best few from **different** sources, so one site doesn't decide the answer. And when sources disagree, say so, with dates, instead of silently picking one.

## Interview questions

??? How do you reduce hallucinations in a RAG system?
Improve the search first, because wrong passages cause many of them. Then ask for claims with exact quotes and check the quotes in code. Check meaning with a second model where it matters. Give the model a clear way to say the answer isn't there, and test that it uses it.

??? What is the difference between a faithful answer and a correct one?
Faithful means supported by the passages it was given. Correct means true. An answer can be faithful to an outdated page and wrong. So you need both checks, plus fresh documents.

??? How do you test whether a system says "I don't know" properly?
Put questions into the test set that the documents can't answer, including close ones where the right page exists but lacks the detail. Report two numbers: how many of those it refused, and how many good questions it refused by mistake.

??? Two documents contradict each other. What should the system do?
Prefer the newer or more official one if you have that information stored with the document, and say so. Otherwise show both with sources and dates. Then get the documents fixed, because the contradiction is the real bug.

??? What goes into the cache key for a RAG answer?
Everything that changes the answer: the tidied question, who is asking and what they may see, the version of the documents, the prompt, the model, the language. Forgetting the user or their permissions leaks data.

??? How do you handle follow-up questions?
Rewrite the last message into a question that stands alone, using the conversation, then search with that. Keep the original too, so that codes and names aren't lost.

## Exercises

??? 1. Add a claim with a quote that skips words: "Items may be returned … of delivery". Should the check accept it?
A strict check rejects it. You could split at "…" and require each part in order. But a skipped word may be "not", so many teams stay strict and ask the model for one unbroken quote.

??? 2. Build the full path once: rank sources, number them, answer, and verify every citation.
@work case-perplexity-rag From ranking to a verified answer

??? 3. Write a cache key for a leave-policy assistant used in several countries. What could go wrong if you forget the country?
Someone in India would get the answer written for Germany, with full confidence and a correct citation, to the wrong document. Every check in this chapter would pass.

??? 4. Write five questions your own documents *nearly* answer. How does your system respond?
These are the most revealing tests you can write. Expect at least one confident invention.

## In short

- A citation is a claim. Ask for the exact words, and check them in code.
- Code catches invented quotes and numbers. Meaning needs a second reader.
- Rewrite follow-ups so that they stand alone before you search.
- Refusing has a cost and so does guessing. Measure both.
- One retry, then an honest answer about what's missing.
- Everything that can change an answer belongs in its cache key.

@files grounding/check.py grounding/followup.py grounding/decide.py grounding/cache.py

### Learn it another way

- Stanford CME295, [the lecture that covers retrieval](https://www.youtube.com/watch?v=h-7S6HNq0Vg) (video): November 2025
- Yan and others, [Corrective Retrieval Augmented Generation](https://arxiv.org/abs/2401.15884) (2024): judging the search and trying again
- Anthropic, [Citations](https://docs.claude.com/en/docs/build-with-claude/citations): citations built into an API, so that quotes always match the source
