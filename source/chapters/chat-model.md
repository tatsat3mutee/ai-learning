@include open/chat-model

@fig cm_stages Three trainings, one set of weights. The first is by far the largest.

## First, clean the text

**Pretraining** is the long first stage: read a huge amount of text, guess each next word, adjust. The training loop is the one you know from the neural networks chapter. What makes one model better than another is mostly what it reads.

And the web is a mess. Here are ten pages, the way a crawler finds them.

@code chat/clean.py#pages clean.py: ten pages, and an exam for later

What would you throw away? Decide before you look at the rules.

@code chat/clean.py#rules clean.py: a few rules, applied in order

@run chat/clean.py

Four pages are left from ten. Three things are worth a closer look.

**Copies.** The same text appears again and again on the web, often with one word changed. A model that reads something a thousand times learns it by heart, and that time could have gone to something new. So near-copies go too, not only exact ones. We compare groups of three words. Real pipelines use a faster trick with the same aim, called MinHash.

**The exam.** One page contains the question we want to test the model with later. If it stays in, the model will look clever and know nothing. This is **contamination**: the leak from the measuring chapter, on a much larger scale. It's the first thing to suspect when a new model has an amazing score on an old test.

**The contact page.** It's good text with someone's phone number in it. The rule hides the obvious details. As the safety chapter shows, it can't find them all.

How does this look for real? FineWeb, an open dataset, took 96 snapshots of the web and ended with 15 trillion tokens. A second version kept only pages that a small model judged to be good teaching material: 1.3 trillion, so more than nine tenths was removed again. Models trained on the smaller, better set did *better* on knowledge and reasoning tests.

## How large, and how much text?

You have a fixed amount of computing. Do you build a large model that reads a little, or a small one that reads a lot?

This has been measured. Train hundreds of models of different sizes, and their loss follows a simple curve. It has three parts: a floor nobody gets under, a part that shrinks with more weights, and a part that shrinks with more text.

@code chat/budget.py#law budget.py: the curve, and the best way to spend

@run chat/budget.py

Read the fourth row. For that budget the formula suggests 72 billion weights and 1.35 trillion tokens. DeepMind trained a model with it in 2022: 70 billion weights, 1.4 trillion tokens. It was called Chinchilla, and it beat models four times its size.

So the rule of thumb is **about 20 tokens per weight**. Both should grow together. The last two rows show what happens if they don't: the same bill, and a worse model either way.

Why, then, did an 8-billion model like Llama 3.1 read 15 trillion tokens, almost 2,000 per weight? Because the rule only counts the *training* bill. A small model is cheaper **every time somebody uses it**, for years. It pays to overfeed it once.

## What does it cost?

With the same formula you can estimate a training run on a napkin: six calculations per weight and token, divided by what your GPUs really manage.

@code chat/price.py price.py: three real models

@run chat/price.py

For the two large models the estimate is within a few percent. For the small one it's less than half of the real number, because our guess for "what you get in practice" was too friendly. That's how you should use such a formula: to know whether something costs thousands or millions, not to write an invoice.

The published hours also cover only the final run. Failed attempts, experiments, data work and salaries come on top.

At the other end of the scale, Andrej Karpathy's **nanochat** trains a model about as good as GPT-2 in roughly two hours on eight rented GPUs, for about $50. In 2019 that cost around $43,000. If you want to *see* pretraining, that's the project to run.

### What goes wrong in the middle

A run takes weeks, on thousands of machines, and something breaks every day. Three habits keep it alive:

- **Save often.** A checkpoint every hour or so, and practise starting again from one.
- **Watch the loss.** It should fall fast, then slowly. A sudden jump means a bad batch of data, a step that was too large, or a sick machine. Go back to the last good checkpoint.
- **Test along the way** on tasks, not only on the loss. The loss can fall while the thing you care about stands still.

## Then, teach it to answer

Now for the second stage: **instruction tuning**, also called supervised fine-tuning or SFT. You show the model conversations and train on them with the same loop.

We'll do both stages with a model of 32,000 weights. Its world is small: 50 countries, their capitals, and some travel writing. The raw text contains quiz sheets full of questions, and it contains the facts, but **never a question followed by its answer**.

@code chat/tiny.py#text tiny.py: the raw text, and what a chat looks like

A chat is ordinary text with marks in it: who is speaking, and where the answer ends. Each family of models has its own marks. That's the **chat template** from the fine-tuning chapter.

One detail matters a lot. We want the model to learn to *answer*, not to ask. So it reads the whole conversation, but only the assistant's words count.

@code chat/tiny.py#examples tiny.py: learn only the assistant's words

Then the experiment. The raw model reads 1,500 pages. After that it sees chats about 30 countries, and we ask about all 50. The other 20 have never been in a chat.

@code chat/tiny.py#run tiny.py: raw text first, then 30 chats

@run chat/tiny.py

There's a lot in this output.

**The raw model knows the facts.** "The capital of peru is" gives "lima". Asked a question, it writes another question. It gets 0 of 50, although it knows every answer.

**Thirty chats are enough to change its manners.** It answers all 30 countries from the chats, and 15 of the 20 it was *never asked about*. Nobody told it those answers during tuning. It had them from the raw text, and learned how to hand them over. The five it misses get the capital of some other country: this model is tiny, and picking the right name out of the question is the hardest thing it does.

**Without the raw text, it learns nothing useful.** The last row had the same 30 chats and five times as many steps. It repeats those 30 perfectly and gets 0 of 20 on the rest.

That's the most useful sentence in this chapter: **pretraining gives the knowledge, instruction tuning gives the behaviour.** It's why a few thousand good examples can turn a base model into an assistant, and why the same few thousand can't teach it your product catalogue.

### It also learned to bluff

Look at the last line. Atlantis is mentioned in the travel pages, but no page gives it a capital. The tuned model answers anyway, in a complete, confident, wrong sentence.

Of course it does. All 30 chats had a question and an answer. Not one said "I don't know". So it learned that a question is *always* followed by an answer, whether it knows one or not.

Researchers have seen the same thing in large models: tuning on facts the model didn't know from pretraining makes it more likely to invent others. There are two lessons for your own data. Include examples where the right answer is "I don't know". And don't try to push new facts in this way; that's what retrieval is for.

## Last, preferences and rewards

After instruction tuning, the model answers. The third stage is about answering *well*. People compare two answers, and the model is moved towards the better one. Or it solves tasks that code can check, and is rewarded when it passes. The fine-tuning chapter explains both.

How much can this do? In 2022, OpenAI compared a model with 1.3 billion weights that had been through all three stages with the raw GPT-3, which had 175 billion. People **preferred the small one**. For most users, a model that does what you meant beats one that merely knows more.

## What this changes at your desk

| You notice | Because |
|---|---|
| It doesn't know last month's news | the reading stopped on some day, the **knowledge cutoff** |
| It's weak in your language | few pages of the raw text were in it |
| It answers when it should say "I don't know" | tuning rewarded answers |
| A base model ignores your instructions | it's continuing a document, not following orders |
| A fine model turns strange on your own server | the chat template is wrong |
| Two "8B" models are far apart in quality | they read different text |

And should you pretrain a model yourself? Almost certainly not. Take an open one, use the Instruct version, and give it your facts by retrieval. Between "use it as it is" and "train from nothing" there's a middle step, **continued pretraining**: letting a base model read a few hundred million more words from one field or language, and tuning it afterwards. It makes sense when you have that much text and a clear test showing that the usual models fail.

## Interview questions

??? What's the difference between a base model and an instruct model?
They share the same weights at the start. The base model has only been pretrained: it continues text. The instruct model was then trained on conversations, and usually on preferences, so it answers and follows directions. For products I'd use instruct. For my own tuning on a narrow format, either can work, so I'd test both.

??? Where does a model's knowledge come from?
Almost all of it from pretraining, by predicting the next token over trillions of tokens. Instruction tuning mostly teaches how to use it. That's why adding facts through a few thousand examples works badly, and can increase invention. Changing facts belong in retrieval.

??? What does the Chinchilla result say, and why do some models ignore it?
For a fixed training budget, weights and tokens should grow together, at roughly 20 tokens per weight. It minimises training cost only. If a model will be used billions of times, a smaller one trained on far more tokens is cheaper over its lifetime, so many small models read hundreds or thousands of tokens per weight.

??? What happens to web text before it's used for pretraining?
Extract the text from the page, filter by language and quality, remove spam and broken text, remove duplicates and near-duplicates, hide personal details, and remove test questions. Often a small classifier then keeps the most useful pages. Most of the raw crawl is thrown away.

??? Why is the user's part of a conversation left out of the loss in instruction tuning?
We want the model to learn what the assistant says, given what the user said. With the user's words in the loss, it would also spend effort on imitating users. It still reads them as context. The end mark must be *in* the loss, or it never learns to stop.

??? Estimate what it takes to pretrain an 8B model on 15 trillion tokens.
6 × 8 billion × 15 trillion is 7.2 × 10²³ calculations. A GPU with 10¹⁵ per second on paper, used at a third, needs about 600,000 hours. Meta published 1.46 million, so at a few dollars per hour it's a matter of millions. The estimate gives the size of the number, not the exact figure.

## Exercises

??? 1. In `clean.py`, lower the limit for near-copies from 0.6 to 0.2, then raise it to 0.9. What changes?
At 0.2 nothing else disappears here, but on millions of pages you'd start to lose different articles about the same event. At 0.9 the blog version of the recipe comes back, because it's only partly the same. There's no perfect number. Look at examples near the limit.

??? 2. In `tiny.py`, use 10 chats instead of 30 (`LANDS[:10]`, and `LANDS[10:]` for the rest). What happens to the unseen countries?
Only about a quarter of them are right, instead of three quarters. With little variety the easy way out is to learn the ten answers by heart. Variety in the examples is what forces the model to learn the general rule.

??? 3. Invent four more places that appear only in the travel pages. Add a chat for each, answered with "i do not know .". Does Atlantis improve?
Yes. You need the new words in the vocabulary too. In our try, those four chats were enough: Atlantis got "i do not know .", and the real countries stayed at 15 of 20. Always check the second part. Too many such examples, and a model starts refusing questions it could answer.

??? 4. Find an open model you use. Which tokens, how many, and up to which date did it read? What does its page leave out?
Most pages give the number of tokens and a date, and are vague about the sources. A few projects, such as OLMo, publish everything.

## In short

- A base model continues text. An instruct model answers. Products want the second.
- Pretraining gives the knowledge, instruction tuning gives the behaviour.
- Better text beats more text. Remove copies, junk, private details and your own exam.
- About 20 tokens per weight is best for the training bill. Small models read far more, because using them is cheaper.
- Only the assistant's words count in tuning, including the end mark.
- A model that never saw "I don't know" will bluff.

@files chat/clean.py chat/budget.py chat/price.py chat/tiny.py

### Learn it another way

- Andrej Karpathy, [Deep dive into LLMs like ChatGPT](https://www.youtube.com/watch?v=7xTGNNLPyMI) (video): the whole road from web pages to an assistant, for a general audience
- Andrej Karpathy, [nanochat](https://github.com/karpathy/nanochat): all three stages in one small, readable project
- Penedo and others, [The FineWeb datasets](https://arxiv.org/abs/2406.17557) (2024): every cleaning decision, tested
- Epoch AI, [Chinchilla scaling: a replication attempt](https://epoch.ai/publications/chinchilla-scaling-a-replication-attempt) (2024): the curve used in this chapter
- Ouyang and others, [Training language models to follow instructions](https://arxiv.org/abs/2203.02155) (2022): the InstructGPT paper
- Gekhman and others, [Does fine-tuning on new knowledge encourage hallucinations?](https://arxiv.org/abs/2405.05904) (2024): the bluffing, measured
