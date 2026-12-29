@include open/fine-tuning

## Is it the right tool?

Try the cheap things first. A clear prompt with five good examples takes an afternoon. Often it's enough.

@old2 ft-when Facts that change belong in search. Behaviour can be trained.

| The problem | Try first |
|---|---|
| It doesn't know our products | search, or put them in the prompt |
| It ignores the format | structured output, then examples |
| The tone is off | examples in the prompt |
| It's right, but the prompt is 6,000 tokens long, a million times a day | **fine-tuning** |
| A large model does it well, and a small one would be 20 times cheaper | **fine-tuning** |
| A narrow skill that's hard to describe but easy to show | **fine-tuning** |

There must also be a way to tell better from worse. Build the test set *before* you train. Without one, you'll have a new model and an opinion.

## Tune a real one

Here's a complete example, small enough to run on a laptop. A network has learned to read handwritten digits. Now it gets a new job: the same digits in a mirror. We have only 200 examples.

There are two ways to train. Either every weight moves, or the big tables `W` stay frozen and only the thin ones, `A` and `B`, move:

@code tune/lora.py#thin lora.py: the LoRA step. The model uses W + A × B

@run tune/lora.py

There's a lot in this table.

**Before tuning**, it reads 43% of mirrored digits and 98% of normal ones.

**Training all weights** works: 94%. But look at the last column. Normal digits fell from 98% to 81%. The new lesson overwrote part of the old one. This is **catastrophic forgetting**, and it happens with language models too: tune one hard on legal letters, and it may get worse at arithmetic.

**LoRA** with rank 4 reaches the same 94% with 3,328 numbers instead of 85,002. That's 4%. Rank 1 gets most of the way with under 1%.

And does LoRA forget? While it's switched on, yes, even more here: 62%. But the original weights were never touched. **Switch it off and you're back at 98%.** That's the last row. You can keep one large model in memory and dozens of small adapters for different jobs, and choose one per request.

@old ft-lora The big table stays frozen. Two thin ones learn the change.

Why does something so small work? The change needed for a new job is much simpler than the knowledge already there. Two thin tables can express a simple change. If it isn't simple, raise the rank.

**QLoRA** also stores the frozen part in 4 bits, because it's only read, not changed. That's how a model with 8 billion weights can be tuned on one modest GPU.

@old2 ft-lora Where the memory goes in each method.

## The examples are the work

This kind of training has several names: **supervised fine-tuning**, SFT, or **instruction tuning** when the examples are instructions with good answers. It's the step that turns a raw model into a chat model, which the chapter on chat models shows from the beginning. Here you add your own examples to a model that has already been through it.

Training takes an hour. The examples take weeks, and they decide the result.

- **Quality before quantity.** 500 examples you've read beat 50,000 you haven't. The model copies your mistakes faithfully.
- **Show the real mix**, with the rare and awkward cases, in the proportions you'll meet.
- **Include "no".** If every example has an answer, the model learns never to say "that isn't in the document".
- **Remove duplicates, and keep the test apart.** Split by customer or document, not by row.

Can a strong model write the examples? Yes, and it's common. Then let **code** check them: does it parse, do the numbers match, does the test pass? Throw away what fails. And check whether that model's terms allow it.

@old ft-data A strong model proposes, code decides what stays.

### The detail that ruins most first tries

A chat model was trained with special marks that say who's speaking. Your examples need exactly the same ones, and so does your server later. Get it slightly wrong and nothing crashes. The model is just mysteriously worse.

Let the tokenizer do it (`apply_chat_template`), print **one** finished example as text, and read it.

And train only on the assistant's words. The question is there to be read, not learned.

@old ft-templates Only the answer and its end mark count towards the loss.

Forget the end mark and you get the classic symptom: a tuned model that answers perfectly and then never stops.

## Turning the knobs

Start with these and change one at a time:

| Setting | Start with | Change it if |
|---|---|---|
| learning rate | 1e-4 to 2e-4 for LoRA | loss jumps: lower it |
| passes over the data | 1 to 3 | validation loss rises: fewer |
| rank | 16 | it can't learn the training data: higher |
| batch | what fits; add up small ones | the loss is very noisy: larger |

@old ft-hparams Symptom first, then the knob.

@old ft-sft Where the two lines part, the model starts learning by heart. Take the checkpoint before that.

Before the real run, train on **ten** examples until the loss is near zero. If that fails, there's a bug, and you've found it in two minutes instead of six hours.

## Teaching preferences

Examples show *one* good answer. Sometimes what you know is different: of these two answers, this one is better. **DPO** learns from such pairs. It raises the chance of the preferred answer compared with the other, while staying close to the original model.

@old ft-dpo Sample answers, compare them, train on the pairs.

@work ft-dpo One pair, by hand

Use it after normal tuning, when the model can do the job and you want to steer *how*. Watch for shortcuts: if the better answers are usually longer, it learns "long", not "good".

When code can score the result, as in maths, programming or strict formats, there's **reinforcement learning** (GRPO is a common method): the model tries many times and is rewarded for what passes. It's how reasoning models learn to reason. It's powerful, needs much more computing, and it will find every loophole in your scoring.

@old ft-when From a raw model to a tested skill.

## Did it help?

Compare four systems on the same test set, which nobody has trained on.

@old ft-eval The second bar is the one people forget.

1. the original small model,
2. the original small model **with your best prompt**,
3. the tuned model,
4. a large model with a good prompt.

If the tuned model doesn't clearly beat number 2, throw it away. If it comes near number 4 at a tenth of the price, you've won.

Then check what it may have lost: general questions, other languages, refusing what it should refuse. Tuning can weaken a model's safety behaviour even with harmless examples, so test that on purpose.

Finally, keep it alive. Save the data, settings and base model version together. In a year there'll be a better base model, and you'll want to repeat the work in a day.

@old ft-ship One tuned model on a laptop, or one server with many adapters.

@old ft-project The whole project. Each gate can stop it, and that's a good thing.

## Interview questions

??? When would you fine-tune instead of using RAG or prompting?
For behaviour, not facts: a strict format or style, a narrow repeated skill, or to move a job from a large model to a small, cheap one. I'd first try a strong prompt with examples. Facts that change go into retrieval. The two combine well.

??? How does LoRA work, and why is it popular?
It freezes the original weights and learns their change as the product of two thin matrices. Far fewer numbers are trained, so it needs less memory, trains quickly, and gives small adapter files that can be switched per request or removed.

??? What is catastrophic forgetting, and how do you limit it?
New training overwrites old abilities. In a small experiment, full tuning on mirrored digits cut accuracy on normal ones from 98% to 81%. Mix in general examples, use a low learning rate and few passes, or use an adapter that you can switch off. And test the old skills.

??? How many examples do you need?
For format and style, a few hundred good ones often do. Harder skills need thousands. I'd train on a quarter, a half and all of the data. If the score is still rising, more data will help. If it's flat, better data will.

??? Your tuned model never stops writing. Why?
Most likely the end-of-turn token was missing from the training text or excluded from the loss, or the server uses a different chat template from training. Print one processed example and compare.

??? What's the difference between supervised (instruction) tuning, DPO and reinforcement learning?
Supervised tuning copies good answers. DPO learns from pairs which of two answers is preferred. Reinforcement learning lets the model try, and rewards results, which suits tasks that code can check. They're often used in that order.

## Exercises

??? 1. Count the numbers LoRA trains for an 8B model at rank 16 on the four attention tables.
@work ft-lora 24 million instead of 8 billion

??? 2. In `lora.py`, give the tuning 50 normal digits as well as the 200 mirrored ones. What happens to the last column?
Normal digits recover most of the way, at a small cost for the mirrored ones. Mixing in old work is the simplest cure for forgetting.

??? 3. Write ten training examples for one narrow job at your work. How long did it take, and how many would you be proud of?
That gives you a realistic estimate for 500.

??? 4. A colleague shows you a tuned model that scores 91%, against 84% for the original. What do you ask?
Which prompt did the original get? Was the test set kept apart, by document? How many test cases, and is the difference larger than luck? What got worse?

## In short

- Facts go into search, behaviour can be trained. Try a good prompt first.
- LoRA trains a few percent of the numbers and can be switched off.
- All tuning risks forgetting. Test the old skills.
- The examples are the work. Read them.
- Use the exact chat format, and train on the end mark.
- Compare with the *prompted* original, not the bare one.

@files tune/lora.py

### Learn it another way

- Mark Hennings, [LoRA and QLoRA explained in depth](https://www.youtube.com/watch?v=t1caDsMzWBk) (video): how they work, and what the settings do
- Hu and others, [LoRA](https://arxiv.org/abs/2106.09685) (2021): the original paper
- Rafailov and others, [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) (2023)
- Hugging Face, [TRL documentation](https://huggingface.co/docs/trl): the library most people use for all three methods
