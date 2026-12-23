Read this, then answer the question:

> The key is **red**. The door is **blue**. The cup is **green**. What colour is the **door**?

You said blue. You didn't guess from the word "door", because doors come in every colour. You looked back, found the place where the door was mentioned, and took the colour next to it.

A **transformer** does the same thing, and the looking back is called **attention**. Below is a very small transformer that was trained on puzzles like this one. It's running in this page. The puzzle is shortened to seven words, and the last word is the question.

@widget attention

Try a different question. Then switch to layer 1 and tap a colour. By the end of this chapter you will know what every number in that picture means, and you will have built it. Large language models do far more, but this same step, repeated many times, is at the heart of them.

**You need** Python and NumPy. No GPU: the model trains in about four seconds on a laptop.

## Words become lists of numbers

A model can only multiply and add, so each word first becomes a list of numbers, called a **vector**. The model keeps a table with one row for every word it knows. To read "door", it takes out the row for "door".

Nobody fills in that table by hand. It starts random, and training changes it until words that behave alike have similar rows. The tokens chapter showed the same idea at a larger scale.

One thing is missing. The row for "door" is the same wherever "door" appears, but here the *place* matters: "blue" describes the door because it comes right after it. So the model has a second table, with one row for each place in the text, and adds the two together.

@fig tf_vectors Two tables, added together. Our model uses 16 numbers per word; Llama 3.1 8B uses 4,096.

Here is the puzzle generator. Each puzzle has three things, three colours and a question.

@code transformer/data.py#puzzle data.py: endless puzzles, always with the answer inside

## Two ideas that don't work

Before attention, try the simpler things. Seeing them fail shows what attention is for.

**Look only at the last word.** The model sees "door" and must name a colour. It has nothing to go on, so it picks one of the six colours it knows and is right about one time in six.

**Mix all the words together equally.** Average the vectors of everything so far. Now the model knows that red, blue and green were mentioned, so it stops guessing black or pink. But an average is like a bag: it holds the words, not who belongs to whom. It's right one time in three.

@fig tf_average The average gives every word the same weight. Attention, taken here from the trained model, puts almost everything on one.

What we want is an average where the weights are **chosen by the question**. That's attention, in one sentence.

## Attention, step by step

Each word makes three small vectors from its own numbers. The names come from searching a library:

- a **query**: what am I looking for?
- a **key**: what do I have to offer?
- a **value**: what will I hand over if you pick me?

To answer, the last word compares its query with every key. A good match gets a high score. The scores become shares that add up to 100%, and the result is a mix of the values in those shares.

### Do it by hand

Use two numbers per key, small enough to check on paper. Suppose the first number means "belongs to the key" and the second means "belongs to the door".

@fig tf_qkv The question "door" wants the second number to be high. Blue has it, green has a little, red has none.

@code transformer/by_hand.py#hand by_hand.py: the whole of attention

@run transformer/by_hand.py

Follow one row. The query is (0, 2) and the key of "blue" is (0, 2), so the score is 0×0 + 2×2 = 4. "Red" scores 0. After turning scores into shares, blue gets 77% of the mix. The function that turns scores into shares is called **softmax**: it makes every number positive, exaggerates the differences, and scales the total to 1.

### Where do queries and keys come from?

In the example I chose the numbers. In a model, each word's vector is multiplied by three tables of weights, one for queries, one for keys and one for values. Those weights are learned. Training tries a puzzle, sees how wrong the answer was, and moves every weight slightly in the direction that would have helped. Nobody tells the model to look at colours. It finds out that looking there is what works.

Doing this for all words at once is one line of matrix multiplication, and that's the formula you will see everywhere:

> **Attention(Q, K, V) = softmax(Q Kᵀ ÷ √d) V**

Read it from the inside. `Q Kᵀ` compares every query with every key. `÷ √d` keeps the scores from getting too large. `softmax` turns them into shares. `V` is what gets mixed.

Here it is inside our model. Match each line to the steps above:

@code transformer/model.py#forward model.py: the full forward pass

## Why one layer isn't enough

Train the model with parts switched off and compare:

@run transformer/ladder.py

One layer of attention does no better than the average. Look at what it's missing. The question "door" can look at "blue", but nothing in the vector for "blue" says *whose* colour it is. "Blue" only knows that it's blue.

A second layer fixes this, because the first one can prepare:

1. **In layer 1, every colour looks back one word** and mixes in what it finds. Now "blue" carries "blue, belongs to a door".
2. **In layer 2, the question looks for "belongs to a door"** and finds it.

@fig tf_two Two looks, one after the other. Neither can solve the puzzle alone.

That isn't a story about what the model might do. We can open the trained model and read the shares:

@run transformer/look.py

Nobody programmed this. We gave it puzzles and answers, and it worked out the two-step search by itself. Researchers found the same two-step pattern in large language models and named it an [induction head](https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html). They link it to one of the most useful things these models do: picking up a pattern from your prompt and continuing it.

It also shows why real models are deep. Each layer works on what the layers before it already figured out.

### How it learns

Training is the same loop as in the neural networks chapter: predict, measure the surprise, move the weights.

@code transformer/model.py#train model.py: guess, measure, adjust, repeat

## Three details that make it work

### No looking ahead

A language model learns by predicting the next word. If it could see that word, it would copy it and learn nothing. So each word may look only at itself and at earlier words. This rule is the **causal mask**.

@fig tf_mask Each row is one word. It may look left, never right.

The rule has a valuable side effect. What the model works out for the first thousand words can't depend on word 1,001, so it can be stored and reused. That's what makes the KV cache and prompt caching possible.

### Dividing by the square root

Scores are sums, and longer vectors make bigger sums. Big scores push softmax to an extreme where one word gets everything. The model then has no reason to try looking elsewhere, and learning stalls.

@run transformer/scaling.py

Without scaling, the winner's share climbs to 97% before any learning has happened. Dividing by the square root of the vector's length keeps it steady at any size.

### Word order

Attention itself has no idea of order. It compares a query with a set of keys, and a set has no first or last.

@run transformer/order.py

Without places, "dog bites man" and "man bites dog" are the same to the last word. Adding the place vectors separates them. Newer models use a neater method, **rotary positions** (RoPE), which turns the queries and keys by an angle that depends on their place. What matters then is how far apart two words are, not where they stand in the text.

## Several heads at once

Our puzzle needs one kind of link. A sentence needs many at the same time. In "the engineer who fixed the servers said she was tired", one link ties "she" to "engineer", another ties "said" to its subject, another keeps track of the topic.

So a real layer runs several attentions side by side, called **heads**. Each has its own query, key and value weights, so each can learn to look for something different. Their results are joined and mixed by one more table of weights.

Heads don't make the layer bigger. The vector is divided among them: Llama 3.1 8B splits 4,096 numbers into 32 heads of 128 each.

## The rest of the block

Attention gathers information. Something has to work on what was gathered. That's the **feed-forward** part: two or three matrix multiplications applied to each word separately. Attention plus feed-forward make one **block**, and a model is a stack of blocks.

@fig tf_block One block. Words talk to each other in the blue box and nowhere else.

Two helpers hold the stack together:

- **Residual connections.** The input of each part is added to its output. A part only has to learn what to *add*, and nothing from earlier layers gets lost on the way. Without this, very deep stacks are extremely hard to train.
- **Normalisation.** Before each part, a word's numbers are rescaled to a steady size, so they don't grow or fade from layer to layer.

Our puzzle model leaves out the feed-forward part, because looking things up doesn't need it. In large models it holds most of the weights, and much of what a model knows about the world appears to be stored there.

## The whole model

@fig tf_whole From text to the next word, then round again.

After the last block, each word's vector is compared with every word in the vocabulary, which gives one score per word. Softmax turns the scores into probabilities, one word is picked, it's added to the text, and everything runs again for the next one. A long answer is this loop, hundreds of times.

You now know enough to count the weights of a real model from its published settings:

@code transformer/size.py#size size.py: every table in the model, added up

@run transformer/size.py

Eight billion weights, and you can say where each of them is.

## What this explains at work

**Why long prompts cost more than you expect.** Every word is compared with every earlier word. Ten times the text means a hundred times the comparisons, as the numbers above show.

**Why writing is slow and reading is fast.** The prompt goes through in one pass. The answer needs one full pass per token, because each new word depends on the last.

**Why the start of a prompt can be cached.** Thanks to the mask, the first part of your prompt gives the same result whatever follows it. Keep instructions at the front and unchanged, and providers can reuse them.

**Why details get lost in long documents.** Shares always add up to 100%. The more words there are, the more things compete for them, especially passages that look like the right one.

**Why it can follow examples in a prompt.** The two-step lookup you just watched is part of the answer. No weights change when you give examples. The model looks them up.

## What has changed since 2017

The [original paper](https://arxiv.org/abs/1706.03762) described a translation model with two halves: an encoder to read one language and a decoder to write the other. Most of today's language models keep only the decoder. The step you built is unchanged, and the parts around it have improved:

| Part | 2017 | Common today | Why |
|---|---|---|---|
| Shape | Encoder and decoder | Decoder only | One simple task, "continue this", covers everything |
| Positions | Added to the words | Rotary (RoPE) | Distance matters more than absolute place |
| Normalisation | After each part | Before each part | Deep stacks train more reliably |
| Keys and values | One set per head | Shared by groups of heads | Smaller cache, so more users per machine |
| Feed-forward | One for everything | Often a **mixture of experts** | Many large parts, only a few used per word |
| Attention | All earlier words | Some layers use a sliding window or a linear method | Cheaper for very long texts |

A **mixture of experts** has many feed-forward parts in each block, and a small router picks a few for each word. The model can hold more knowledge without doing more work per word. The scaling chapter covers what that means for serving.

## Interview questions

??? Explain attention to someone who has never seen it.
When you read "key red, door blue, cup green, what colour is the door?", you look back for the door and take the colour beside it. Attention lets each word do that. It asks a question (query), compares it with a label on every earlier word (key), and collects content (value) mostly from the best matches.

??? Why three vectors, query, key and value? Wouldn't one do?
What a word is looking for, how it can be found, and what it passes on are different things. In our puzzle "blue" should be *found* by "belongs to a door" but should *hand over* "blue". One shared vector would force those to be the same.

??? Why divide by the square root of the key size?
Scores are sums of many products, so they grow with the vector's length. Large scores make softmax give nearly everything to one word, and then the gradients vanish and learning stalls. Dividing by √d keeps the spread of the scores constant.

??? What does the causal mask do, and what does it make possible?
It stops each position from seeing later ones, so the model can learn to predict the next token at every position at once. Because earlier results never depend on later tokens, their keys and values can be stored and reused. That's the KV cache and prompt caching.

??? Why do transformers need position information?
Attention treats its input as a set. Without positions, reordering the earlier words changes nothing for the last word. Models add position vectors or, more often now, rotate queries and keys by an angle that depends on position.

??? What is the difference between attention and the feed-forward part?
Attention moves information between words. Feed-forward works on one word at a time and never looks at the others. In large models most weights are in the feed-forward parts.

??? Why does doubling the prompt more than double the attention work?
Each token is compared with all earlier ones, so the number of pairs grows with the square of the length. Other parts of the model grow in step with the length, so the total lies in between, and the square dominates for very long prompts.

## Exercises

??? 1. In the hand example, change the query. What do the shares look like when the question is "key"? And when the query is all zeros?
A query of zeros matches everything equally, so attention becomes a plain average.
@code transformer/exercises.py#ex1

??? 2. Write the causal mask yourself. With all scores equal, what should each row look like?
@code transformer/exercises.py#ex2

??? 3. Llama 3.1 8B shares keys and values: 32 heads use 8 sets. How much does that save, in weights and in cache per token?
@code transformer/exercises.py#ex3

@run transformer/exercises.py

??? 4. Give the puzzles four things and four colours instead of three. Does the same two-layer model still learn it?
Change `r.sample(..., 3)` to 4 in `data.py` and `LEN` to 9 in `model.py`. The chance level drops to 25%. The method the model has to find is the same, so watch whether it needs more training steps.

## In short

- Attention is an average whose weights are chosen by the question.
- Query: what I'm looking for. Key: how I can be found. Value: what I hand over.
- Layers build on each other. Two looks in a row solve what one can't.
- The mask hides the future, scaling keeps learning steady, and positions give order.
- A block is attention, which looks at other words, plus feed-forward, which works on one. A model is a stack of blocks.
- The work grows with the square of the text length, and unchanged beginnings can be cached.

@files transformer/data.py transformer/autograd.py transformer/model.py transformer/ladder.py transformer/look.py transformer/by_hand.py transformer/scaling.py transformer/order.py transformer/size.py transformer/exercises.py transformer/test_transformer.py

### Learn it another way

- Jay Alammar, [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/): the classic picture-by-picture version
- Georgia Tech, [Transformer Explainer](https://poloclub.github.io/transformer-explainer/): GPT-2 running live in your browser
- Google DeepMind, [AI Research Foundations](https://github.com/google-deepmind/ai-foundations): free eight-course curriculum with hands-on labs from n-grams to transformers, fine-tuning, alignment and acceleration
- Andrej Karpathy, [Let's build GPT from scratch](https://www.youtube.com/watch?v=kCc8FmEb1nY) (video): the same build in PyTorch, on Shakespeare
- Vaswani and others, [Attention Is All You Need](https://arxiv.org/abs/1706.03762) (2017): the original paper, readable now that you know the parts
