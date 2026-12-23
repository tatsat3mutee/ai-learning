You want to run a model with 8 billion weights on your laptop. It needs about 15 GB, and you have 11 GB free. It doesn't fit.

What if you rounded every number in it? Not `0.4217` but "about 0.4". You'd throw away three quarters of the file. Would anything still work?

Surprisingly, almost everything does. The model shrinks to roughly 4 GB, runs **faster**, and answers nearly as well. This is called **quantization**. In this chapter you'll do it by hand, then shrink a model that works until it breaks. No GPU needed.

## Why smaller is also faster

To produce one token, the processor reads **every weight** from memory. On most machines, reading is the slow part and arithmetic is quick. So speed is roughly:

@fig bandwidth Generation reads every weight for every token, so speed is roughly memory speed divided by model size.

> **tokens per second ≈ memory speed ÷ size of the weights**

A laptop that reads 50 GB per second can manage at most about 3 tokens per second with a 15 GB model, and about 12 with a 4.2 GB one. Same machine, same model, four times the speed, only because there is less to read. The real figure will be a bit lower than this ceiling.

## The idea in four numbers

Take the largest weight in a group, and let it be the largest small integer. Everything else is rounded to fit. Keep the integers and one **scale** to convert back.

@fig quant_scale Each group shares one scale. A weight is rebuilt as integer times scale, which is close but not exact.

@code quant/quantize.py#quant quantize.py: weights to small integers

@run quant/quantize.py

The first lines show the whole trick. `0.42` is stored as `3`, with a scale of `0.130`, and comes back as `0.39`. A small error on each weight, and because errors go both ways, much of it cancels when thousands are added together.

## Why groups matter

Now the table. One scale for the whole matrix at 4 bits gives an error of 98%: the matrix is destroyed. The cause is a handful of large weights. The scale stretches to cover them, and every ordinary weight rounds to zero.

Give each block of 32 weights its own scale and the error falls to 10%. A large weight now spoils only its own 31 neighbours. The cost is a few extra bytes per block, which is why "4-bit" files are really about 4.5 bits per weight.

That is the central trade in every quantization format: **smaller groups, better quality, slightly bigger file**.

## Shrink a real model until it breaks

An error of 10% in the weights sounds bad. But nobody cares about weights. We care about **answers**. So let's take the small transformer from the transformer chapter, the one that finds the colour of the door, round its weights harder and harder, and test it on 2,000 new puzzles.

@code quant/real.py#shrink real.py: round, then test

@run quant/real.py

Three things to see.

**For a long time nothing happens.** At 8, 6 and even 4 bits it still answers every puzzle correctly, although every weight in it is slightly wrong. The model has room to spare.

**Then it falls off a cliff.** From 3 bits to 2, with one scale per table, it drops from 96% to 23%, which is worse than guessing among the three colours. There was no gentle warning in between. That's why "it was fine at 4 bits" says nothing about 3.

**Small groups move the cliff.** With one scale per 8 weights, 2 bits still gives 84%.

The lower part shrinks only one piece at a time. The word table is the most sensitive here. In larger models it's often the first and last layers, and good formats keep those at higher precision.

Be careful with one conclusion: this model is tiny and its job is easy. A large model on hard work has less room to spare. The *shape* of the result, flat and then a cliff, is what to remember.

@widget bits

### Reading the names

| Name | Meaning |
|---|---|
| FP16, BF16 | 16 bits, the usual starting point |
| INT8, FP8 | 8 bits, close to no loss on most tasks |
| Q4_K_M (GGUF) | About 4 to 5 bits in small groups, with the sensitive layers kept larger. The usual laptop choice |
| Q2, Q3 | Under 4 bits. Damage often becomes noticeable |
| AWQ, GPTQ | 4-bit methods for GPUs that use sample text to protect the weights that matter |

Better methods don't treat all weights equally. They run sample text through the model, see which weights carry large signals, and round those more carefully.

## What gets worse, and how to notice

Loss isn't spread evenly. Casual chat hardly changes. The first things to suffer are usually long chains of reasoning, exact arithmetic, rare facts, less common languages, and strict output formats.

General benchmark averages hide that. So test on **your** task: run your eval set on the original and the small version with the same questions, and count what was fixed and what broke, as in the statistics chapter. If your set has Hindi cases, look at those separately.

**A bigger model at 4 bits usually beats a smaller one at 16.** If you have 5 GB to spend, an 8B model at 4 bits is normally a better use of it than a 2B model at full precision. Check on your task, but start there.

## The other thing in memory

Weights aren't everything. While generating, the model also keeps a cache for each token of the conversation, covered in the KV cache chapter. On long conversations it can grow to gigabytes. If a model loads and then fails after several turns, that is usually why. Leave a couple of gigabytes free, or lower the context limit.

Here's the whole sum for a laptop, weights and notes together:

@code quant/fit.py#fit fit.py: will it fit, and how fast?

@run quant/fit.py

The 14B model at 4 bits fits with 1.4 GB left, which a longer conversation would use up. The 8B model at 4 bits is the comfortable choice. And notice that the 3B model at 16 bits is *slower* than the 8B at 4 bits, and larger too. Bits matter as much as the number of weights.

## Try it on your own machine

1. Install [Ollama](https://ollama.com) or [llama.cpp](https://github.com/ggml-org/llama.cpp).
2. Pick a model whose 4-bit size is well under your free memory. The table in the output gives a guide: about 1 GB for a 1.7B model and 4 to 5 GB for an 8B.
3. Run ten of your own questions. Note the tokens per second.
4. Run the same ten on a larger or less compressed version. Compare answers, not impressions.

I haven't run these downloads for this page, since there is no model access here. The arithmetic above is computed; your own measurements are the real result.

## When not to

- **You train or fine-tune.** Small steps in learning get lost in the rounding. Keep the learning part at 16 bits. QLoRA does this: the frozen model in 4 bits, the small trained part in 16.
- **The model is already tiny.** A 1B model has less room to spare, and you save little.
- **Mistakes are expensive and you haven't tested.** Try 8 bits first: half the size, and usually no measurable loss.
- **You could use an API.** If the machine isn't the problem, don't make the model smaller for its own sake.

## Interview questions

??? Why does quantization speed up generation, even when the arithmetic is still done at higher precision?
Generating one token means reading all the weights, and that reading is the bottleneck, not the arithmetic. With 4-bit weights there is about a quarter as much to read. They are expanded just before use, which is cheap by comparison.

??? What is the difference between one scale per tensor and one per group?
With one scale, the largest weight sets the step size for all of them, so a few outliers wipe out the detail in the rest. With groups, each small block has its own scale and an outlier only hurts its neighbours. It costs a few extra bytes per block and makes 4 bits usable.

??? A 4-bit model passes your benchmark but users complain. Where do you look?
At what the benchmark doesn't cover. I'd compare the two versions on the same real questions, split by type: long reasoning, other languages, strict formats, long conversations. I'd also check it isn't something else that changed with the new file, such as the chat template or a shorter context limit, which is a common cause and has nothing to do with precision.

??? Your boss wants 3 bits because 4 worked fine. What do you say?
Quality doesn't fall in a straight line. It's flat and then drops suddenly, and where it drops depends on the model and the task. I'd test 3 bits on our own cases, by type, before deciding, and point out that 3 bits saves only another gigabyte on an 8B model.

??? How do you choose between an 8B model at 8 bits and a 14B model at 4 bits?
They're about the same size, so speed is similar. I'd test both on our cases. The larger model at 4 bits usually wins on knowledge and reasoning; 8 bits is safer for strict formats and rare languages. Then I'd check what's left for the KV cache.

## Exercises

??? 1. Your laptop has 16 GB of memory, about 9 GB free, and reads 60 GB per second. Can you run an 8B model at 8 bits? At 4 bits? How fast?
At 8 bits it needs 7.5 GB, which leaves too little for the cache and everything else: possible but tight, at most about 8 tokens per second. At 4 bits it needs 4.2 GB, which is comfortable, at most about 14 per second. Choose 4 bits.

??? 2. In `quantize.py`, remove the twenty large weights and run it again. Which row changes most?
4 bits with one scale. Without outliers the single scale fits the data far better. Real models do have outliers, so the version with them is the honest test.

??? 3. In `real.py`, try 2 bits with one scale per 4 weights. Better or worse than 84%? What did you pay?
Not better: 81% here, which is close enough to 84% to be chance. And you paid a lot for it: with one 16-bit scale per 4 weights, the scales take twice the space of the weights themselves. Always compare the real file size.

??? 4. In `fit.py`, enter your own laptop: memory, what's in use, and memory speed. What's the largest model you could run?
Search for your model's memory bandwidth. Many ordinary laptops reach 50 to 100 GB per second, and some with shared memory several hundred.

## In short

- Store small whole numbers and a scale. Most of the information survives.
- Less to read means faster writing. Smaller is quicker.
- Small groups protect against a few large weights.
- Quality stays flat, then falls suddenly. Test on your own cases, not on averages.
- Count the weights *and* the notes before you download.
- Start at 4 bits on a laptop, and 8 on a server.

@files quant/quantize.py quant/real.py quant/fit.py

### Learn it another way

- Maarten Grootendorst, [A visual guide to quantization](https://newsletter.maartengrootendorst.com/p/a-visual-guide-to-quantization): the methods in pictures
- Dettmers and others, [QLoRA](https://arxiv.org/abs/2305.14314) (2023): training on top of a 4-bit model
