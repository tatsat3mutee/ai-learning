A model with 8 billion weights needs about 15 GB at normal precision. Your laptop may not have that. Store each weight in 4 bits and it fits in roughly 4 GB, runs faster, and answers almost as well. This chapter explains how so much can be thrown away, and how to tell when too much was.

Everything here runs on an ordinary CPU.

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

## Try it on your own machine

1. Install [Ollama](https://ollama.com) or [llama.cpp](https://github.com/ggml-org/llama.cpp).
2. Pick a model whose 4-bit size is well under your free memory. The table in the output gives a guide: about 1 GB for a 1.7B model and 4 to 5 GB for an 8B.
3. Run ten of your own questions. Note the tokens per second.
4. Run the same ten on a larger or less compressed version. Compare answers, not impressions.

I haven't run these downloads for this page, since there is no model access here. The arithmetic above is computed; your own measurements are the real result.

## Interview questions

??? Why does quantization speed up generation, even when the arithmetic is still done at higher precision?
Generating one token means reading all the weights, and that reading is the bottleneck, not the arithmetic. With 4-bit weights there is about a quarter as much to read. They are expanded just before use, which is cheap by comparison.

??? What is the difference between one scale per tensor and one per group?
With one scale, the largest weight sets the step size for all of them, so a few outliers wipe out the detail in the rest. With groups, each small block has its own scale and an outlier only hurts its neighbours. It costs a few extra bytes per block and makes 4 bits usable.

??? A 4-bit model passes your benchmark but users complain. Where do you look?
At what the benchmark doesn't cover. I'd compare the two versions on the same real questions, split by type: long reasoning, other languages, strict formats, long conversations. I'd also check it isn't something else that changed with the new file, such as the chat template or a shorter context limit, which is a common cause and has nothing to do with precision.

## Exercises

??? 1. Your laptop has 16 GB of memory, about 9 GB free, and reads 60 GB per second. Can you run an 8B model at 8 bits? At 4 bits? How fast?
At 8 bits it needs 7.5 GB, which leaves too little for the cache and everything else: possible but tight, at most about 8 tokens per second. At 4 bits it needs 4.2 GB, which is comfortable, at most about 14 per second. Choose 4 bits.

??? 2. In `quantize.py`, remove the twenty large weights and run it again. Which row changes most?
4 bits with one scale. Without outliers the single scale fits the data far better. Real models do have outliers, so the version with them is the honest test.

@files quant/quantize.py
