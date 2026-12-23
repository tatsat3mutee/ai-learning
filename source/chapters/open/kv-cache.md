To write word 1,200, a model has to take all 1,199 earlier words into account. Then it writes word 1,201 and has to do it again. Does it really reread everything each time?

## The notes that save 99% of the work

Count the words it would have to process, with and without keeping notes.

@code open/kv-cache.py#lines:1-99 kv-cache.py: try it yourself

@run open/kv-cache.py

The transformer chapter showed that each word makes a key and a value, and that these never change once written, because a word can't see what comes after it. So the model stores them. That store is the **KV cache**, and it's why chat is usable at all.

The price is in the last line. The notes take real memory, for every person, for as long as their conversation is open. On a busy server the cache, not the model, usually decides how many people fit. This chapter works out its size, builds one, then builds the kind real servers use, which shares notes between people whose prompts start the same way.
