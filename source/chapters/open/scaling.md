You've picked a 70-billion-weight model. Your GPU has 80 GB of memory. Does it fit?

## Will it fit?

Multiply the number of weights by the size of each one.

@code open/scaling.py#lines:1-99 scaling.py: try it yourself

@run open/scaling.py

At full precision it doesn't fit on one card. At 8 bits it just does, with little left for the KV cache. The largest one needs a dozen cards, and now they have to work **together** on every single word.

There are two ways out of this table: make the model smaller, which was the quantization chapter, or split it across machines, which is this one. Splitting raises new questions: which way to cut, how much time the cards spend talking to each other, and what happens when one fails. After that comes the bill, and the three or four changes that usually cut it most.
