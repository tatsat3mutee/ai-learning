@include open/kv-cache

## Build one, and prove it's the same

The claim is strong: with the cache you skip nearly all the work and get **exactly** the same answer. Let's not take it on trust. Here is a small attention layer that writes 24 tokens twice, once redoing everything and once with a cache.

@old build-e2 Reading fills the cache once. Each new token then adds one row.

@work build-e2 The same tokens, 13 times less work

Look for the difference in the code. Without the cache, keys and values for *all* tokens are computed at every step. With it, they're computed for the one new token and added to the stored ones. The new token's query is compared with all of them.

The two lists are identical, and it's not an approximation. It works because of the mask from the transformer chapter: an earlier word can't see later ones, so its key and value never change.

And the longer the text, the larger the saving. Here it's 13 times for 24 tokens. For the opening's 1,200 it was over 99%.

One thing still grows: each new token is compared with all stored ones. So very long conversations get slower per word, even with the cache.

## How large is it?

You can work this out on a napkin, and in interviews you'll be asked to. For each token, each layer stores a key and a value for each head:

> **2 × layers × heads × numbers per head × bytes per number**

@code kv/size.py#size size.py: per token, then per conversation

@run kv/size.py

An 8B model with the original design would need 512 KB for **every token**, or 4 GB for one 8,000-token chat. That's a quarter of the model's own size, for one person.

So models were redesigned. In **grouped-query attention**, several heads share one set of keys and values. Llama 3.1 8B has 32 query heads and 8 shared sets, so its cache is four times smaller, with very little loss of quality. It's one of the most useful numbers to look up when you pick a model to serve.

Now look at the lower half: how many conversations fit on one 24 GB card?

@code kv/size.py#users size.py: what is left after the model

At 16 bits the model takes most of the card, and only 5 people with 8,000 tokens each fit. At 4 bits, 16 do. That's the second, less obvious reason to shrink a model: **the space you free becomes room for people.** And a few very long conversations can crowd out dozens of short ones.

@old inf-kv The cache grows in a straight line with the text. Sharing makes the line flatter.

@widget memfit

## The empty seats problem

You don't know in advance how long an answer will be. The first servers reserved space for the longest possible one. If the limit was 4,000 tokens and the answer took 200, then 95% of the space sat empty while others waited.

The cure was borrowed from operating systems, which had the same problem with computer memory long ago. Cut the space into small **blocks** of, say, 16 tokens. Give a conversation one block at a time, wherever there's a free one, and keep a list of which blocks belong to whom. At most the last block is partly empty. This is **paged attention**, the idea that made vLLM famous.

It has a wonderful side effect. If two conversations begin with the same text, their lists can point to the **same blocks**.

@old build-e4 Two conversations, one shared beginning, stored once.

@work build-e4 Blocks, with and without sharing

Without sharing, 51 blocks are used. With it, 30. That's a real saving, since nearly every product puts the same long instructions in front of each request.

This is what "prompt caching" is on the server's side: the beginning has been read already, so its notes are kept and reused. It saves memory, and even more, it saves the reading. The first word comes much sooner.

It also explains the strict rule. **Only an identical beginning can be shared.** If you put the date and time in the first line, everything after it is different every minute, and nothing is reused. Fixed things first, changing things last.

## When it's full

A busy server runs out. What are the options?

| Option | What you give up |
|---|---|
| Let new people wait | their time |
| Pause someone, drop their notes, reread later | repeated reading |
| Move notes to ordinary memory and back | transfer time |
| Store the notes with 8 bits instead of 16 | a little accuracy; measure it |
| Limit the length of a conversation | long chats |

Servers usually do the first two on their own. If you see *preemption* warnings in the logs, it's the second one, and it means people's answers are stalling. Lower the number of people at once, or shorten the maximum length.

Recent models attack the size itself: some attend only to a recent window in most layers, others squeeze the keys and values into a smaller form (DeepSeek's *multi-head latent attention*). The napkin formula changes. The question, "how many bytes per token?", stays.

## Interview questions

??? What is the KV cache, and why does it work?
It stores the keys and values of all earlier tokens so they aren't recomputed for each new one. It's exact, because with a causal mask earlier tokens don't depend on later ones. It turns generation from redoing the whole text per token into processing one token per step.

??? Calculate the cache for Llama 3.1 8B with 8,000 tokens.
2 × 32 layers × 8 key–value heads × 128 numbers × 2 bytes = 131,072 bytes, or 128 KB per token. Times 8,000, that's about 1 GB per conversation.

??? Your 24 GB GPU runs an 8B model but only serves a handful of users. Why?
The weights at 16 bits take about 16 GB, leaving about 6 GB, or five or six conversations of 8,000 tokens. I'd use a 4-bit or 8-bit model, cap the context length, share common prefixes, and check that the server pages its memory.

??? What does paged attention solve?
Wasted memory from reserving the maximum length up front, and gaps between conversations. Fixed-size blocks are handed out on demand, so nearly all the space gets used, and identical beginnings can share blocks.

??? Why does changing the first line of a prompt destroy the cache hit?
Every token's key and value depend on all the tokens before it. Change an early one, and everything after it is different. So the shared part must be an identical beginning.

??? What is grouped-query attention, and what does it trade?
Several query heads share one set of keys and values. The cache and the memory traffic shrink by the sharing factor, 4× in Llama 3.1 8B, for a small loss of quality compared with full multi-head attention.

## Exercises

??? 1. Look up a model's `config.json` and work out its cache per token. Which three lines do you need?
`num_hidden_layers`, `num_key_value_heads` and `head_dim` (or `hidden_size ÷ num_attention_heads`). Multiply by 2 and by the bytes per number.

??? 2. How many 8,000-token conversations fit for a 70B model on one or two 80 GB cards?
@work inf-kv With 4-bit weights and some reserve

??? 3. 200 people use an assistant with the same 3,000-token instructions, on the 8B model. How much memory does sharing save?
Without sharing: 200 × 3,000 × 128 KB ≈ 79 GB. With sharing: one copy, about 0.4 GB. The feature isn't a detail. It decides whether this fits on one card.

??? 4. Your logs show that prompt caching is almost never used. What do you check first?
The first lines of the prompt: a date, a user name, a random id, or tools listed in a different order each time.

## In short

- Notes for earlier words never change, so store them. The answer is exactly the same.
- Bytes per token = 2 × layers × key–value heads × numbers per head × bytes.
- After the model is loaded, the cache decides how many people fit.
- Blocks stop the waste, and let equal beginnings share.
- Fixed text first, changing text last.

@files kv/size.py

### Learn it another way

- Mark Moyou, [Mastering LLM inference optimization](https://www.youtube.com/watch?v=9tvJ_GYJA-o) (video): has a section on the KV cache
- Kwon and others, [Efficient memory management for large language model serving with PagedAttention](https://arxiv.org/abs/2309.06180) (2023): the vLLM paper
- Ainslie and others, [GQA](https://arxiv.org/abs/2305.13245) (2023): grouped-query attention
