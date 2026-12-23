@include open/scaling

## Two ways to cut a model

The model doesn't fit on one card. You can cut it in two directions.

@old inf-parallel Across every layer, or between layers.

**Across every layer** (tensor parallelism). Each card holds a slice of every table. All cards work on the same word at the same time and then combine their results. It's fast for each word, but the cards must talk after every layer, dozens of times per word.

**Between layers** (pipeline parallelism). Card 1 has the first half of the layers, card 2 the second half. A word passes through one, then the other. They talk only once, but for a single person the second card waits while the first works.

The first way sounds as if it might change the result. Does it? Split a layer over 2 and 4 pretend cards, and compare.

@old scale-tp Each card does its slice alone. One exchange at the end adds the pieces.

@work scale-tp The same answer, and the price in traffic

The answer is the same down to rounding. Look at the end of the output: with a long prompt, each card has to send 6.4 GB. Over an ordinary connection that takes 258 ms. Over the special link between GPUs in one machine, 14 ms.

That gives a simple rule:

- **Inside one machine**, with fast links: cut every layer.
- **Between machines**, with slower links: cut between layers.
- **If it fits on one card, don't cut.** Two independent copies serve more people than one copy over two cards, and one can fail.

## Models with parts that take turns

Many large models are a **mixture of experts**. Instead of one large feed-forward part per layer, they have many, and a small router picks a few for each word. DeepSeek-V3 has 671 billion weights and uses about 37 billion for each token.

So it has the knowledge of a very large model at the calculating cost of a small one. What's the catch? All the weights still have to be **in memory**, because any word may need any expert. And the work isn't spread evenly.

@old scale-moe-serve Some experts are popular.

@work scale-moe-serve 512 words choose two experts each

The most popular expert gets 30% more than its fair share, and the others wait for it. For you as someone who serves such a model: plan memory for *all* weights, plan speed for the *active* ones, and expect them to do well mainly with many people at once.

## Use an API, or run your own?

This question comes up in every company. Put numbers on it. The prices here are examples; put in today's.

@code scale/breakeven.py#breakeven breakeven.py: change the numbers at the top

@run scale/breakeven.py

At 10,000 questions a day, the API costs $486 a month. Your own two cards cost $4,320 whether anybody asks or not, and they're idle 99% of the time. At 100,000 the prices are close, until you count the **people** who keep it running. Only at 300,000 does your own clearly win.

**An idle GPU is the most expensive GPU.** With an API, you pay for tokens. On your own, you pay for hours.

Money isn't the only reason to run your own:

| Run your own if | Use an API if |
|---|---|
| data must not leave your building | you're still finding out what the product is |
| you've tuned a small model for one narrow job | you want the strongest models |
| traffic is large and steady | traffic comes and goes |
| you need a fixed version for years | nobody wants to be woken at night |

There's a middle way: open models from a provider that charges per token. You get the choice of model without the idle hours. Start with an API, keep your code independent of the provider, and move the one busy, narrow task to your own machine when the numbers say so.

## Cut the bill, in order

Say you make a million calls a month, with 12,000 tokens in and 600 out. Try five changes, one after another.

@code scale/bill.py#bill bill.py: where does the money go?

@run scale/bill.py

From $45,000 to about $9,300, and the first four changes don't touch the choice of model at all. The order matters because of risk:

1. **Cache the fixed beginning.** The answers don't change. Free money.
2. **Send less.** Five good passages instead of twelve often *improve* the answers.
3. **Shorten old messages**, as in the context chapter.
4. **Ask for less text.** Output is the most expensive kind.
5. **Send easy work to a small model.** The largest step, and the first one that can lower quality. Do it last, with a test set.

And where nobody is waiting, use batch prices.

@old inf-cost Safe and cheap at the top, risky at the bottom.

Track cost per **finished task**, not per call. An agent on a cheaper model that needs three times as many steps isn't cheaper.

## When something breaks

GPUs fail, providers have bad days, and a new version can be slow. What to have ready:

- **A time limit on every call**, for the first word and for the whole answer.
- **A second choice**: another model, another region, another provider. Test it regularly, because prompts written for one model often behave differently on another.
- **A smaller version of the product.** "Search works, but answers are switched off right now" beats an error page.
- **Two of everything that must not stop**, each running at under half its limit.
- **Slow starts in mind.** Loading a large model takes minutes, so you can't add machines at the moment of a rush. Scale up early, on the queue length, or by the clock.

@old inf-ops Most of the work is in the slowest few percent.

## Interview questions

??? A 70B model and 80 GB GPUs. How do you serve it?
At 16 bits it's 140 GB, so at least two cards, realistically four, to leave room for the cache. At 8 bits it's 70 GB, which fits on one with almost nothing left. At 4 bits about 40 GB, which fits with room. I'd test the 4-bit or 8-bit version for quality, then compare cost per request.

??? Tensor or pipeline parallelism?
Tensor within a machine that has fast links, because it cuts the time per token but exchanges data at each layer. Pipeline across machines, because it exchanges little, though it doesn't make a single request faster. Very large models combine both.

??? When does self-hosting pay off?
When traffic is large and steady enough to keep the GPUs busy, or when data rules, special models or fixed versions require it. I'd compare the API bill with GPU hours *plus* people and a spare, at realistic utilisation. At low traffic an API nearly always wins.

??? What is a mixture of experts, from the point of view of serving?
Only some weights are used per token, so the calculation is small for the size. But all of them must be in memory, load between experts is uneven, and splitting them over cards creates traffic. It suits large batches on big machines.

??? How would you cut an LLM bill in half without hurting quality?
Find where the tokens are. Cache the fixed prefix, cut retrieved text and history, shorten outputs, and move work that can wait to batch. Only then route easy requests to a smaller model, with an evaluation per route.

??? Your main provider goes down. What happens?
Time limits trigger, a circuit breaker stops the calls, and traffic moves to a tested alternative with its own prompt version. If that isn't possible, the product drops to a simpler mode. Afterwards I'd check that retries didn't make it worse.

## Exercises

??? 1. In `breakeven.py`, put in your own traffic and today's prices. At what volume would you switch?
Most teams are surprised how high it is. Then ask how the answer changes if a tuned small model needs only one card.

??? 2. What does caching a system prompt save?
@work inf-cost The cost with and without caching

??? 3. A 405B model at 8 bits needs about 405 GB. How many 80 GB cards do you need, if a quarter of each stays free for notes?
60 GB usable each: 405 ÷ 60 = 6.75, so 7. In practice you take 8, because layers split evenly over powers of two and machines come with eight.

??? 4. Write down what your product does in the first five minutes after its model provider fails.
If the answer is "it shows an error", that's a decision too. Make it on purpose.

## In short

- Cut every layer inside a machine, between layers across machines. Best of all, don't cut.
- Experts save calculation, not memory.
- Your own GPUs pay off when they're busy. Count the people too.
- Cache, send less, write less. Change the model last.
- Have a tested second choice, and a smaller version of the product.

@files scale/breakeven.py scale/bill.py

### Learn it another way

- Stanford CS336, [Parallelism](https://www.youtube.com/watch?v=SzpOcwdIL0Y) (video): the spring 2026 lecture on splitting training across machines
- Hugging Face, [The ultra-scale playbook](https://huggingface.co/spaces/nanotron/ultrascale-playbook): splitting models in every direction, with measurements
- Google, [2026 AI research breakthroughs](https://blog.google/innovation-and-ai/technology/ai/2026-google-year-in-review/) (December 2026): specialized eighth-generation TPUs split by workload — training (`TPU 8t`), inference (`TPU 8i`), massive-context density (`TPU 8i Max`), and confidential compute (`TPU 8tx`)
- DeepSeek, [DeepSeek-V3 technical report](https://arxiv.org/abs/2412.19437) (2024): a very large mixture of experts, described openly
