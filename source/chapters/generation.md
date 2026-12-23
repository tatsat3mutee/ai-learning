@include open/generation

## The loop that writes

A language model doesn't write sentences. It does one thing: given some text, it gives every token it knows a score for coming next. Writing is a loop around that.

Let's build the loop with the smallest possible model. It has read a few sentences about a cat and a dog, and counted which word followed which.

@code gen/loop.py#model loop.py: a "model" that counts

@code gen/loop.py#loop loop.py: score, choose, add, repeat

@run gen/loop.py

A large model replaces the counting table with a transformer. **The loop stays the same.** Four steps: score, choose, add, go round again. It stops when the model chooses a special "end" token, or when it reaches your limit. Some lines above were cut off by the limit of 12 words. That's also what a half-finished answer from an API is: check the stop reason.

@old inf-generation One pass to read the prompt, then one pass per new token.

## Choosing the next word

The scores become chances, and then something has to choose. This is the only place where randomness enters.

**Always the most likely** (temperature 0). It's steady, and can be dull. In our toy it says "the dog ." every time.

**Temperature** sharpens or flattens the chances before drawing one. Low: the favourite wins nearly always. High: unlikely words get a real chance, and so does nonsense.

**Top-p** cuts off the tail first: keep the most likely tokens until they add up to, say, 90%, and draw from those. There are thousands of unlikely tokens, and together they'd be picked surprisingly often.

@old build-e1 Eight possible tokens. The cut decides which ones may be drawn at all.

@work build-e1 The same eight scores, five ways of choosing

@widget sampler

Which should you use? For extracting data, code and anything you'll check: temperature 0 or close to it. For ideas and varied writing: around 0.7 to 1. Change temperature or top-p, not both. Some reasoning models don't let you set them at all.

Temperature 0 isn't a promise of identical answers. When a server processes your request together with others, tiny rounding differences can flip a near tie. If you need the same answer twice, store it.

## Why reading is fast

Now back to the riddle of the opening. Why can the model read 2,000 tokens in the time it takes to write a few?

Try it on ordinary hardware. This program multiplies one large table of weights with 64 words, first one by one and then all together. (It ran on a normal processor when this page was built, so your times will differ.)

@code gen/together.py#together together.py: the same work, in a different order

@run gen/together.py

The same multiplications and the same answers, many times faster. Where did the time go in the slow version? **Fetching.** The table doesn't fit into the small, fast memory next to the processor, so it must be fetched from main memory for *every* word. All at once, it's fetched once and used 64 times.

A GPU has the same problem at a larger scale. It can calculate far faster than it can fetch.

- **Reading the prompt** uses each fetched weight for thousands of tokens. The calculating is the limit.
- **Writing** uses each fetched weight for *one* token. The fetching is the limit, and most of the chip waits.

@old gpu-basics Left of the bend you wait for memory. Right of it you wait for arithmetic.

## The speed limit you can work out in your head

To write one token, every weight has to be fetched once. So:

> **tokens per second ≤ memory speed ÷ model size**

@code gen/ceiling.py#ceiling ceiling.py: divide two numbers

@run gen/ceiling.py

These are upper limits for one person; real systems get perhaps 50 to 80% of them. But look how much the little table explains:

- **Why a 4-bit model is faster**, not only smaller: there's less to fetch.
- **Why a laptop with fast memory** can run a model that a stronger processor can't.
- **Why a 70B model feels slow** on one card, however many calculations the card can do.
- **Why serving many people at once is nearly free**: once the weights are fetched, they can write everybody's next word. The batching chapter is built on that.

When you compare hardware for running models, look at memory size first, then memory speed. The big number on the box, the calculations per second, matters mostly for reading prompts and for training.

## What this means for your product

People feel two separate things: the wait before the first word (**time to first token**) and the pace after that.

| You want | Then |
|---|---|
| a quicker first word | shorten the prompt, or cache its beginning |
| a quicker full answer | ask for less text; a smaller or 4-bit model |
| it to *feel* quicker | stream, so people read while it writes |

The cheapest improvement is often one sentence: "Answer in at most three sentences." Half the tokens takes half the writing time and costs half as much.

Reasoning models write long hidden thoughts before the answer. All of it is writing, the slow and expensive part. That's why a "thinking" answer takes longer, and why you should turn the effort down for easy work.

## Interview questions

??? What are prefill and decode, and what limits each?
Prefill processes the whole prompt in parallel and is limited by calculation. Decode writes one token at a time, and for a small batch it's limited by memory speed, because all weights are fetched for each token. Prefill decides the time to the first token, decode the pace after.

??? A GPU has 1,000 GB/s and the model takes 16 GB. How fast can it write for one user?
At most about 62 tokens per second, since each token needs all 16 GB read once. In practice less. At 4 bits, about 4.9 GB, the limit is around 200.

??? What do temperature and top-p do?
Temperature reshapes the probabilities: low sharpens, high flattens. Top-p keeps only the most likely tokens that together reach p, and samples from those. Temperature 0 means always taking the most likely one.

??? Why can the same prompt at temperature 0 give different answers?
Rounding in parallel arithmetic depends on how requests are batched and which hardware runs them. When two tokens are nearly tied, a tiny difference flips the choice, and everything after it changes. A silent model update has the same effect.

??? Your app's first word takes three seconds. What do you do?
Measure how long the prompt is and how much of the wait is queueing. Then cut the prompt, cache its fixed beginning, or add capacity if requests are waiting. A quicker decode wouldn't help here.

??? Why does output usually cost more than input in API prices?
Reading uses the hardware efficiently, thousands of tokens per pass. Writing needs a pass per token, so each output token occupies the machine for much longer.

## Exercises

??? 1. In `loop.py`, set the limit to 5. How would your program notice that an answer was cut off?
The last word isn't ".". With an API, look at the stop reason: "length" or "max_tokens" instead of a normal end. Never parse JSON from an answer that was cut.

??? 2. Your laptop has 60 GB/s memory. How fast could it run an 8B model at 4 bits? And a 3B one?
60 ÷ 4.9 ≈ 12 tokens a second. A 3B model at 4 bits is about 1.8 GB, so about 33. People read at roughly 5 words a second, so both are usable.

??? 3. In `together.py`, make the table 500 × 500. Is "all at once" still as much better? Why?
The advantage shrinks a lot. A table of 1 MB fits into the fast memory beside the processor, so fetching it again costs little.

??? 4. Measure an API you use: time to the first word and the pace, with a 100-token and a 10,000-token prompt.
Expect the first word to get slower with the longer prompt, and the pace to change little.

## In short

- Writing is a loop: score, choose, add, repeat.
- Temperature and top-p only decide how to choose.
- Reading is limited by calculation, writing by memory speed.
- Tokens per second for one person are at most memory speed ÷ model size.
- Shorter answers are the cheapest speed-up there is.

@files gen/loop.py gen/together.py gen/ceiling.py

### Learn it another way

- Mark Moyou, [Mastering LLM inference optimization](https://www.youtube.com/watch?v=9tvJ_GYJA-o) (video): from theory to cost, useful for all of this part
- Kipply, [Transformer inference arithmetic](https://kipp.ly/transformer-inference-arithmetic/): the same estimates, taken much further
- Horace He, [Making deep learning go brrrr](https://horace.io/brrr_intro.html): why chips wait for memory
