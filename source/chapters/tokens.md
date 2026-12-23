Models don't read letters or words. They read **tokens**: numbered pieces of text. Everything you pay for, every limit you hit, and a surprising number of odd mistakes come from that one step, so it is worth building once with your own hands.

## Why not letters, or whole words?

Whole words fail on the first word nobody has seen: a new product name, a typo, a variable called `usr_idx2`. Single letters never fail, but a page becomes thousands of steps, and models slow down and lose the thread as sequences grow.

Tokenizers take the middle road. Common words become one piece, rare words break into several, and nothing is ever unreadable, because in the worst case text falls apart into raw bytes.

@fig bpe_merges Each step glues the most frequent neighbouring pair into one new token. Common words end up as one piece.

## Build a tokenizer

The usual method is **byte-pair encoding**. Start with bytes. Find the pair that appears side by side most often. Glue it into a new token. Repeat.

@code tokens/bpe.py#train bpe.py: learning the merges

To tokenize new text, replay the merges in the order they were learned. To go back, look each number up.

@code tokens/bpe.py#use bpe.py: text to numbers and back

@run tokens/bpe.py

Four things in that output explain a lot of real behaviour.

**The first merges build `" agent"` letter by letter, with its leading space.** Spaces belong to the front of tokens in most tokenizers. That is why a trailing space at the end of a prompt can give odd results: the model expects the space to arrive with the next word.

**Text like the training text is cheap; unfamiliar text is expensive.** The two English sentences are nearly the same length, but the second costs far more tokens. The same happens to your data if it is full of ids, codes or minified JSON.

**`Agent` and ` agent` share nothing.** To the tokenizer they are unrelated numbers. The model learns that they mean the same thing, but only from examples.

**Hindi costs one token per byte here.** Our tokenizer never saw Devanagari, and each character takes about three bytes. Production tokenizers do much better than this toy because they train on many languages, but the unevenness remains. If your users write in Indian languages, count tokens on real messages before you estimate cost.

### Mistakes that come from tokens

| You see | The reason | What to do |
|---|---|---|
| Miscounts letters in a word | It sees pieces, never the letters | Use code for spelling and counting |
| Slips on long arithmetic | Digits are grouped unevenly | Give it a calculator tool |
| Cost is double the estimate | Code, ids or another language | Measure with the real tokenizer |
| Cut off mid-sentence | The output limit is in tokens, not words | Raise the limit, or ask for less |

As a rough guide, English prose is about four characters per token. Use it for sketches only.

## From numbers to meaning: embeddings

Token 4,512 isn't "bigger" than token 97. The number is only a name. So the first thing a model does is swap each one for a list of numbers, a **vector**, that it learned during training. Similar words end up with similar vectors.

@fig embed_space Embeddings put text with the same topic close together. Exact codes and ids blur, which is why ids are searched by keyword.

How can that come from text alone? Because words used in the same company tend to mean similar things. You can watch it happen without any neural network: count which words appear next to each other, then compress the counts.

@code tokens/embed.py#embed embed.py: meaning from counting

@run tokens/embed.py

Nobody told the program that a bank and a lender are alike. It never saw them together either. It saw both *approve loans* and *reject credit*, and that was enough.

**Cosine similarity** measures the angle between two vectors: 1 means the same direction, 0 means unrelated. It ignores length, which is why it is the usual choice for text.

Modern embedding models do this for whole passages, using a transformer in place of counts. The idea is unchanged: text goes in, a point comes out, and near means similar. Three warnings follow directly from how they learn:

- **Opposites sit close together.** "Approved" and "rejected" appear in the same sentences. Similarity means *same topic*, not *same claim*.
- **Exact codes blur.** `INV-1041` and `INV-1014` look nearly alike. Search for ids with keywords.
- **Vectors from two different models can't be compared.** Change the model and you must re-embed everything.

## Interview questions

??? Why do language models use subword tokens?
Whole words can't handle new words and need a huge vocabulary. Characters handle everything but make sequences very long, and attention gets costly with length. Subwords keep common words as one token and split rare ones, so the vocabulary stays fixed, sequences stay short and nothing is unknown.

??? Why might the same request cost three times more in Hindi than in English?
Billing is per token. Tokenizers learn merges from their training text, which is mostly English, so English compresses well. Devanagari takes three bytes per character and has had fewer merges, so the same meaning becomes more tokens. I'd measure on real messages, compare models since their tokenizers differ, and keep fixed instructions in whichever language is cheaper if quality holds.

??? A similarity search returns "loan rejected" for "loan approved". Is it broken?
No. The two are about the same topic and appear in the same contexts, so their vectors are close. Embeddings find candidates. Deciding whether one really answers the question needs a reranker or the model itself, reading both texts together.

## Exercises

??? 1. Predict, then check: what happens to the token count of `"the agent reads the file"` if you train with 5 merges instead of 30?
It rises, because only part of the frequent words has been glued together. Change the number in `bpe.py` and see. Then try 200 merges: the count falls further, but the tokenizer has started to memorise whole phrases of its tiny training text, which is useless on anything else. That is overfitting, which the first part of the book covers.

??? 2. Add the sentence "the doctor approved the loan" three times to the corpus in `embed.py`. Which similarity moves, and why?
`bank ~ doctor` rises. The doctor now keeps the same company as the bank. Embeddings reflect the text they were trained on, including its mistakes and its bias.

@files tokens/bpe.py tokens/embed.py
