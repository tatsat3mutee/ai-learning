How many times does the letter **r** appear in "strawberry"? You looked at the letters and counted three. For years, strong language models got this wrong, while writing good code in the same conversation.

They weren't being careless. They **never saw the letters**. To a model, that word may arrive as three numbers, such as `496 | 675 | 15717`, and none of them says which letters are inside.

Those numbered pieces are called **tokens**. Everything you pay for, every limit you hit and many odd mistakes come from this one step. So let's build it.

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

## The same facts, a third of the tokens

Our first tokenizer learned from four sentences. This one learns from 150,000 characters of Python's documentation, which is still tiny, but enough to behave like the real thing. Then we write the same 20 orders in three ways.

@code tokens/formats.py#compare formats.py: one set of facts, three spellings

@run tokens/formats.py

The table needs less than a third of the tokens of the indented JSON. JSON repeats every field name 20 times, and the indentation costs extra. If you send lists of records to a model, this is one of the easiest savings there is. (Check that the model still reads it correctly. For a few nested records, JSON is clearer.)

Look at the lower part too:

- Common words are one piece. "Unbelievable" falls into seven.
- An id is cut into almost single characters. A page of ids costs a fortune and means nothing to the model. Send short numbers instead, and translate them back in code.
- Numbers break into digits here. Many real tokenizers group them in threes, so `1234567` may become `123|456|7`. The groups don't line up between two numbers, which is one reason long sums go wrong.

@widget tokens

### Tokens nobody typed

Some tokens don't come from text at all. They mark where the system's instructions start, whose turn it is and where the answer ends. The API adds them for you. They cost a few tokens per message, and they matter when you run your own model: a wrong marker makes a good model behave strangely.

## From tokens to money

You can now estimate a bill before you build. Take a support assistant with 200,000 messages a month. The prices are examples.

@code tokens/bill.py#bill bill.py: what the first estimate forgets

@run tokens/bill.py

The first estimate was $966 and the honest one $5,652. Nothing went wrong. The plan had simply forgotten the instructions, the history that's sent again with every message, and the languages customers write in.

So before you promise a cost: take 50 real conversations, count them with the provider's own counter, and multiply. (Caching brings the repeated part down a lot. The API chapter shows by how much.)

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

## Use it: sort messages without training anything

Near means similar. That's already enough for something useful. Give three example messages for each folder, and put every new message where its nearest example is.

@code tokens/sort.py#sort sort.py: nearest example wins

@run tokens/sort.py

No training, nine examples, and six of the eight normal messages land in the right folder. Now look at the ones that went wrong, because they teach more.

- "Where is my shipment" went to *money*. *Shipment* sits near *invoice* and *payment*, since they appear in the same business texts.
- "Please update my phone number" went to *delivery*. There was no example about changing details other than the email.
- The last two **don't belong anywhere**, and were sorted anyway, one with a very high score of 0.94. A nearest example always exists.

And look at the **lead**, the distance to the second-best folder. It's often tiny. A sensible rule is: sort only when both the score and the lead are high, and give the rest to a person or a larger model. Where to draw those lines? Measure on labelled messages, as in the measuring chapter.

These are averaged word vectors, the simplest kind. A real embedding model would do better on the same nine examples. The three failures (near but wrong, no example, belongs nowhere) stay with you.

## Interview questions

??? Why do language models use subword tokens?
Whole words can't handle new words and need a huge vocabulary. Characters handle everything but make sequences very long, and attention gets costly with length. Subwords keep common words as one token and split rare ones, so the vocabulary stays fixed, sequences stay short and nothing is unknown.

??? Why might the same request cost three times more in Hindi than in English?
Billing is per token. Tokenizers learn merges from their training text, which is mostly English, so English compresses well. Devanagari takes three bytes per character and has had fewer merges, so the same meaning becomes more tokens. I'd measure on real messages, compare models since their tokenizers differ, and keep fixed instructions in whichever language is cheaper if quality holds.

??? A similarity search returns "loan rejected" for "loan approved". Is it broken?
No. The two are about the same topic and appear in the same contexts, so their vectors are close. Embeddings find candidates. Deciding whether one really answers the question needs a reranker or the model itself, reading both texts together.

??? How would you cut the token cost of a prompt without losing information?
Measure which part is large. Then compact formats for tables, short ids, shorter instructions, fewer and better passages, and summaries of old turns. Put what never changes first so it can be cached. After each step I'd run the test set, because shorter isn't always clearer.

??? When would you use embeddings for classification instead of a language model?
When there are many messages, the folders are clear, and speed or cost matters. It's cheap and easy to correct by adding examples. I'd send uncertain ones, with a low score or a small lead, to a language model or a person.

## Exercises

??? 1. Predict, then check: what happens to the token count of `"the agent reads the file"` if you train with 5 merges instead of 30?
It rises, because only part of the frequent words has been glued together. Change the number in `bpe.py` and see. Then try 200 merges: the count falls further, but the tokenizer has started to memorise whole phrases of its tiny training text, which is useless on anything else. That is overfitting, which the first part of the book covers.

??? 2. Add the sentence "the doctor approved the loan" three times to the corpus in `embed.py`. Which similarity moves, and why?
`bank ~ doctor` rises. The doctor now keeps the same company as the bank. Embeddings reflect the text they were trained on, including its mistakes and its bias.

??? 3. "Where is my shipment" lands in the wrong folder. Add "track my shipment" as a delivery example. Fixed? Now try "where is my package".
Neither fixes it. The first changes nothing in the result, because "shipment" still sits closest to the invoice example. The second even breaks two messages that were right before, since "where is my" pulls in unrelated questions. Guessing at examples is unreliable here, so test every one on *all* messages, and use a better embedding model when the simple one keeps failing.

??? 4. Take a JSON payload you send to a model at work. Count its tokens, then write it as a table and count again.
The more rows and the longer the field names, the more you save.

## In short

- Models read numbered pieces, not letters. That explains cost, limits and spelling mistakes.
- Common text is cheap. Ids, code and many languages are expensive.
- The same facts can cost three times more in another format.
- Estimate with real conversations: instructions, history and language included.
- Embeddings turn meaning into closeness: same topic, not same claim.
- Something is always nearest. Decide when near isn't near enough.

@files tokens/bpe.py tokens/formats.py tokens/bill.py tokens/embed.py tokens/sort.py

### Learn it another way

- Andrej Karpathy, [Let's build the GPT tokenizer](https://www.youtube.com/watch?v=zduSFxRajkE) (video): the full story, with all its odd corners
- Jay Alammar, [The illustrated Word2vec](https://jalammar.github.io/illustrated-word2vec/): how meaning becomes numbers, in pictures
