@include open/networks

## What's inside one unit

A unit does very little. It multiplies each input by a weight, adds the results and a fixed number (the **bias**), and passes the total through a simple bend.

@old perceptron One unit. In our example both weights were 1 and the bias was −0.5.

The bend matters more than it looks. Without it, a layer only multiplies and adds. Two layers of multiplying and adding are the same as one, so a hundred layers would be no better than a single line. The bend is what makes depth useful. It's called the **activation function**.

The hard "fires or doesn't" step we used has a problem: it's flat, so a small change to a weight changes nothing and gives no hint about which way to move. Trainable networks use something with a slope. The most common is **ReLU**: keep positive numbers, turn negative ones into zero.

@old activations Four common bends. Large language models mostly use smooth relatives of ReLU.

Put units side by side and you have a layer. Put layers in a row and you have a network.

@old mlp Every line is one weight. This small one already has more than thirty.

## Who is to blame?

The network answers 6. You wanted 10. Which weight should change, and by how much?

Here's the smallest network that has the problem: two weights, one after the other.

@code networks/nudge.py#net nudge.py: two weights in a row

**The slow way: nudge each weight and watch.** Raise the first weight by a tiny amount, run the network again, and see how the loss moves.

@code networks/nudge.py#nudge nudge.py: try each weight in turn

It works, and it needs one run of the network **per weight**. For a billion weights that's a billion runs, for a single step.

**The fast way: pass the blame backwards.** Run the network once and keep the values in between. Then start from the mistake and walk back, asking at each part: "if you changed a little, how much would the next part change?" Multiply as you go.

@code networks/nudge.py#chain nudge.py: one pass back, every weight answered

@run networks/nudge.py

Both ways give −48 and −16. The fast way got them all in one pass, whatever the number of weights. That's **backpropagation**, and it is why training large networks is possible at all.

Follow the first weight by hand. The answer is 4 too low, so the loss changes by −8 for each unit the answer rises (that's 2 × −4). The answer changes by 3 for each unit the hidden value rises, because the second weight is 3. The hidden value changes by 2 for each unit of the first weight, because the input is 2. Multiply: −8 × 3 × 2 = −48.

The minus sign says "raise this weight and the loss falls". So we raise it. One small step moves the answer from 6 to 9.35.

@old backprop Forward: compute and remember. Backward: multiply the local slopes.

You will never write this by hand at work. PyTorch records the forward pass and does the backward one for you (`loss.backward()`). But you'll read training curves and error messages about gradients, and now you know what they are.

## The discount problem, learned

Back to the shop. I chose those weights by hand. Can a network find its own?

@code networks/xor.py#train xor.py: forward, blame, adjust

@run networks/xor.py

Watch the rows. At step 0 it answers about 0.65 to everything. At step 100 it says "around 50%" to everyone, which is the best you can do before discovering the pattern. By step 500 it has the pattern, and the rest is getting surer.

The last lines are worth remembering. **One** hidden unit never learns it, from any starting point. **Two** are enough in theory, yet fail in 3 of 20 tries, because some random starts get stuck. With **four**, it always works. Extra units don't only add ability; they make learning easier. That's one reason real networks are much larger than the problem strictly needs.

@widget net

## When training goes wrong

Three things break most often. Each has a symptom you can see.

### 1. The signal fades or explodes

Backpropagation multiplies along the way. Multiply thirty numbers below 1 and almost nothing is left. Multiply thirty numbers above 1 and it explodes. This program measures how much of the correction reaches the first layer.

@code networks/deep.py#deep deep.py: how much correction arrives?

@run networks/deep.py

With sigmoids and thirty layers, one part in 10,000,000,000,000,000,000 arrives. The first layers learn nothing. With ReLU and starting weights that are too large, it's a billion times too strong, and training turns into `NaN`. With ReLU and weights of the right size, it stays close to 1.

Four habits keep it healthy, and you'll find them in every modern network:

- **Bends that don't flatten out**, such as ReLU.
- **Starting weights of the right size.** Libraries do this for you.
- **Normalisation**: rescale the values inside the network so they stay in a normal range. Transformers use LayerNorm or RMSNorm.
- **Shortcuts** (residual connections): add each layer's input to its output, so the correction has a direct road back. Without these, networks with a hundred layers don't train.

@old gradient-problems Each layer multiplies the correction by less than one, so the first layer hardly hears it.

If the gradient does jump, a simple safety net is to cap its size. That's **gradient clipping**.

### 2. The steps are the wrong size

In the last chapter one learning rate suited the problem. Large networks are harder: some directions are steep, others almost flat. A step that's right for one is wrong for the other.

@code networks/optim.py#valley optim.py: a long, narrow valley

@run networks/optim.py

Plain steps have to be small enough for the steep walls, so they crawl along the floor. Go a little too fast (0.05) and the result explodes.

**Momentum** remembers where it was heading, like a ball rolling downhill. Steps across the valley cancel out, and steps along it add up. **Adam** goes further and gives every weight its own step size, based on how large its recent gradients were.

@old optimizers Adam combines a remembered direction with a step size per weight.

Its variant **AdamW** is the usual default for language models. Start there. Begin with a short **warm-up**, where the learning rate climbs from near zero, then let it fall slowly.

### 3. It memorises

The network does well on its training data and badly on anything else. You saw this with the deep tree. You spot it by keeping some examples aside and plotting both losses.

@old regularization The training loss keeps falling. Stop where the other line turns up.

What helps, in the order I'd try it: more or better data, stopping early, **weight decay** (pull weights gently towards zero), and **dropout** (switch off random units during training so that none becomes indispensable).

## From a score to a sentence

A language model ends with a layer that gives one score to every token it knows, perhaps 100,000 of them. Softmax turns the scores into shares that add to 100%. The loss is the surprise at the true next token, the same penalty as in the last chapter.

One practical detail shows up in many bug reports. Softmax raises *e* to each score, and *e* to the 1,000 is too large for a computer to hold. Subtract the highest score first: the shares stay the same, and nothing overflows.

@work loss Softmax that survives large scores

So training a language model is this chapter at a larger scale: predict the next token, measure the surprise, pass the blame back through every layer, adjust with AdamW. The transformer chapter supplies the layers.

## Interview questions

??? What does backpropagation do, and why is it fast?
It finds how much each weight contributed to the error. It runs the network once, keeps the values, then goes backwards multiplying local slopes. All gradients come out of one backward pass, which costs about as much as a couple of forward passes, instead of one run per weight.

??? Why does a network need activation functions?
Without them, any stack of layers collapses into a single linear layer. It could never learn "one or the other, but not both", for example.

??? What are vanishing gradients, and what fixes them?
Going back through many layers multiplies many numbers. If they're below 1, the correction for early layers shrinks to almost nothing. ReLU-type activations, sensible starting weights, normalisation and residual connections all help. In transformers, residual connections and normalisation do most of the work.

??? Your loss became NaN. What do you check?
The learning rate first: divide it by ten. Then clip gradients, and check the data for empty or infinite values. After that, look for a logarithm of zero or a softmax without the overflow fix, and for number formats with too little range, such as 16-bit floats.

??? Training loss is falling and validation loss is rising. What does that mean?
Overfitting. The model is learning its examples rather than the pattern. Go back to the best checkpoint, then add data, stop earlier or regularise. If *neither* loss falls, that's a different problem: the model is too small, the learning rate is wrong, or there's a bug.

??? How do you check that a training loop has no bug?
Try to overfit ten examples on purpose. A correct loop reaches almost zero loss quickly. If it can't, something is broken, and there's no point in running it on the full data.

## Exercises

??? 1. In `nudge.py`, change the first weight to −1. What are the gradients now? What does this tell you about ReLU?
The hidden value would be −2, so ReLU outputs 0, and both gradients are zero. The unit is switched off for this input and learns nothing from it. If that happens for every input, the unit is dead for good. "Leaky" ReLU lets a little through to avoid this.

??? 2. Train a single unit on AND with the oldest learning rule: when wrong, move the line towards the right answer.
@work perceptron AND is easy. Now change y to [0, 1, 1, 0] and watch it never finish.

??? 3. In `deep.py`, call `first_layer_push(30, "relu", 0.02, skip=True)`. How does a shortcut change what reaches the first layer?
The result is above 1 even though the weights are far too small. The correction takes the direct road. Without the shortcut, the same weights leave almost nothing.

??? 4. Give the discount network a learning rate of 0.05, then 50. Describe what you see before you explain it.
At 0.05 it spends the first thousand steps answering about 50% to everyone, and may still not be done at 5,000. At 50 the first few jumps throw it to "always yes", where the sigmoids are flat, and it never comes back.

## In short

- A unit adds up weighted inputs and bends the result. Without the bend, depth is useless.
- Backpropagation finds every weight's share of the blame in one backward pass.
- Fading or exploding signals are fixed with good starting weights, normalisation and shortcuts.
- Start with AdamW, a warm-up, and a learning rate you have actually tested.
- Keep data aside, and watch both losses.
- Before a long run, check that your loop can memorise ten examples.

@files networks/nudge.py networks/xor.py networks/deep.py networks/optim.py

### Learn it another way

- 3Blue1Brown, [Neural networks](https://www.3blue1brown.com/topics/neural-networks) (video): the clearest pictures of gradient descent and backpropagation
- Andrej Karpathy, [Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html) (video): builds backpropagation from nothing in Python
