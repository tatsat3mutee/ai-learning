@include open/batching

## A scheduler you can read

The loop of a serving engine fits on a page. At every step: remove whoever is finished, let in whoever is waiting and fits, then write **one** token for everyone seated.

@old build-e3 A free seat is taken on the next step.

@work build-e3 Fixed groups, then refilling at every step

16 requests, four seats. Refilling cuts the total from 244 steps to 171, and the average wait nearly in half. The seats were in use 80% of the time instead of 56%.

The gain depends on how *different* the answers are. If everyone wrote exactly 100 tokens, both ways would be equal. Real answers range from one word to several pages, so in practice the gain is large.

@old inf-batching Time goes to the right. Empty cells are wasted hardware.

@widget seats

"Fits" has two meanings, and the previous chapter explains why: there must be a free seat **and** enough free memory for the notes. In real engines memory usually runs out first.

## How full is too full?

More seats, more people served. So fill it to the brim? Watch what happens to waiting times as more people arrive. This simulated server has 32 seats.

@code batch/load.py#load load.py: people arrive at random

@run batch/load.py

At 3 people per second, everything's fine. At 3.5 the typical person still doesn't wait, but one in a hundred waits almost three seconds. At 4 the typical wait is over five seconds, and at 5 the queue simply grows until people stop coming.

The step from *fine* to *broken* was a third more traffic. That's how queues behave: they're calm for a long time, and then they aren't. So:

- **Find the bend in your own system** with a load test, and run at perhaps 70% of it.
- **Watch the queue, not how busy the GPU is.** A GPU at 100% can mean "efficient" or "drowning". The number of people waiting tells you which.
- **Turn people away early.** When the queue is long, a quick "please try again" is kinder than a 90-second wait, and it lets the rest be served.

## The person with the long prompt

Twenty people are happily receiving words. Someone pastes a 20,000-token document. Reading it takes the machine four seconds. What do the other twenty see?

@code batch/longprompt.py#long longprompt.py: read it whole, or in pieces

@run batch/longprompt.py

Read in one go, everyone's text freezes for four seconds. Read in pieces between the normal steps, the longest pause is 0.13 seconds, which nobody notices. The newcomer pays for it with a slightly later first word: 5.2 seconds instead of 4.

This is **chunked prefill**. Whether it's a good trade depends on your product: for a chat, smooth text matters. For a job that runs overnight, nobody's watching, so use large pieces.

Large services go one step further and use *separate machines* for reading and for writing. The two jobs want different hardware settings, and they stop disturbing each other. The notes have to be sent from one to the other, so it pays off only at scale.

## Guess ahead, check once

Batching helps many people. Can we speed up **one**?

Remember where the time goes: fetching the weights. One fetch can process several tokens as easily as one. The trouble was that you don't know the next tokens yet. So guess them.

A small, fast model writes, say, four guesses. The large model then checks all four **in a single pass**, as if reading a prompt. It keeps the guesses up to the first wrong one and adds its own word there.

@old inf-spec Three guesses accepted, plus one word from the large model.

This is **speculative decoding**. The surprising part is that the result has the same quality as the large model alone. The guesses change the speed, not the text: a wrong one is thrown away. (For random sampling, a careful acceptance rule keeps the probabilities exactly right.)

Does it pay? That depends on how often the guesses are right.

@code batch/guess.py#guess guess.py: words per unit of time

@run batch/guess.py

With good guesses (90%), eight at a time is 3.7 times faster. With poor ones (30%), eight at a time is **slower than not guessing**. So measure how many guesses are accepted, and choose the number to match.

Where do guesses come from? A small model of the same family, extra layers trained for it (Medusa, EAGLE, multi-token prediction), or simply **copying from the prompt**. The last one costs nothing and works very well for editing code or quoting documents, where much of the answer is already in the input.

One caution: it uses spare calculating power. On a quiet server there's plenty. On a full one, that power is already serving other people, and guessing can make everything slower.

## Who goes first?

First come, first served is fair and simple. Sometimes you want more:

- **Paying customers or live chats before background jobs.** Give background work the gaps, and let it be paused.
- **Limits per customer**, so one script can't fill all the seats.
- **People with the same beginning together**, so that they share cached notes.

Send work that can wait to a batch service. Providers often sell it at about half price, precisely because they can put it into the gaps.

## Interview questions

??? What is continuous batching, and why does it help so much?
The scheduler works at the level of single steps: finished requests leave and new ones join between any two tokens. Seats never wait for the longest answer. It helps because answers differ widely in length and because, while writing, one read of the weights can serve many requests.

??? Your GPU shows 100% use and users complain about slowness. What do you look at?
The number of waiting requests, the time to first token against the time per token, and memory use of the cache. A high first-token time with a queue means too little capacity. Slow tokens mean batches that are too large, or long prompts disturbing the rest.

??? What is chunked prefill?
Long prompts are read in pieces mixed with the writing steps, so other users' text doesn't freeze. The newcomer's first token comes a little later.

??? Explain speculative decoding. Does it change the output?
A cheap drafter proposes several tokens, and the large model checks them in one pass, keeping the correct beginning. The output distribution stays that of the large model. It helps when guesses are often right and there's spare compute, such as for one user or a lightly loaded server.

??? When would speculative decoding make things worse?
With low acceptance, too many guesses, or a busy server where the extra calculation takes capacity from others. The drafter also needs memory that could hold more users' caches.

??? How do you decide how much capacity to buy?
Load-test with realistic prompt and answer lengths, arriving at random. Find the highest rate at which 99 in 100 people still meet the target. Plan for the peak hour at about 70% of that, plus one spare machine.

## Exercises

??? 1. In `load.py`, double the seats to 64. At which arrival rate does it break now?
At about 6 a second instead of 3.5. That's less than double, because fuller batches make each step a little slower. And check whether the memory for 64 people's notes exists.

??? 2. Check the guessing formula with a simulation.
@work inf-spec Formula and simulation side by side

??? 3. In `longprompt.py`, how small can the pieces get before it stops making sense?
At 100 tokens per piece the pause is 0.05 s, but the newcomer waits 10 seconds. A few hundred to a couple of thousand is typical.

??? 4. Which of these jobs would you put in a batch queue: chat, nightly report, code completion, labelling 100,000 reviews?
The report and the labelling. For completion even half a second is too long.

## In short

- Refill seats at every step. Don't wait for the slowest.
- Queues are fine until suddenly they aren't. Stay below the bend.
- Watch who's waiting, not how busy the chip is.
- Read long prompts in pieces so nobody's text freezes.
- Guessing ahead speeds up one person, if the guesses are good and the machine has time to spare.

@files batch/load.py batch/longprompt.py batch/guess.py

### Learn it another way

- Yu and others, [Orca](https://www.usenix.org/conference/osdi22/presentation/yu) (2022): where step-by-step scheduling comes from
- Anyscale, [How continuous batching enables 23x throughput](https://www.anyscale.com/blog/continuous-batching-llm-inference): measured on real engines
- Leviathan and others, [Fast inference from transformers via speculative decoding](https://arxiv.org/abs/2211.17192) (2022)
