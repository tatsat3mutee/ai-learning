You press enter. There's a short pause, then words appear one by one. Which takes longer: reading your 2,000-token prompt, or writing a 300-token answer?

## Reading is fast, writing is slow

Here are speeds you might see for a small model on one GPU.

@code open/generation.py#lines:1-99 generation.py: try it yourself

@run open/generation.py

The answer was almost seven times shorter than the prompt and took nineteen times as long. Reading happens all at once: every word of the prompt goes through the model together. Writing can't, because each new word depends on the one before, so 300 tokens mean 300 trips through the whole model.

The two phases have names, **prefill** and **decode**, and almost every performance decision starts by asking which one is slow. In this chapter we build the writing loop, then look at the hardware to see why the second phase waits for memory, not for arithmetic.
