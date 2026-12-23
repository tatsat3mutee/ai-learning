@include open/learning

## What does "wrong" mean, exactly?

To improve a rule, the computer needs one number that says how bad it is. Take four possible rules for our flats. This time a rule has two parts: a price per square metre and a fixed base amount.

@code learning/line.py#errors line.py: four rules, scored

@run learning/line.py

For each flat, take the miss, square it, then average. That number is the **loss**. This one is called mean squared error.

Why square? Two reasons. Misses of +4 and −4 would cancel if you just added them, and they shouldn't. Squaring also makes one large miss count more than several small ones. That's what you want for rents. It isn't what you want if your data has typing mistakes, because a single flat listed at 10 times its rent would drag the whole line towards it. Then use the plain size of the miss (mean absolute error) instead.

@old ml-linear The line that makes the squares smallest. The dashed pieces are the misses.

For a straight line there's also a formula that jumps directly to the best answer. That's the last line of the output. So why learn slowly by steps? Because the formula exists only for simple models. For trees there's a different method, and for neural networks there is no formula at all. Taking steps always works.

## Which way, and how far

Picture the loss as a landscape. Every possible rule is a place, and its height is the loss. You want the lowest point, but you're in fog: you can feel only the slope under your feet. So you step downhill, feel again, and step again. This is **gradient descent**. The **gradient** is that slope.

You choose one thing: how big the steps are. It's called the **learning rate**, and it matters more than almost any other setting.

@code learning/steps.py#steps steps.py: the same problem with four step sizes

@run learning/steps.py

Read each row from left to right; the answer is near 0.43.

- **Too small:** it moves the right way, and would take hundreds of steps.
- **Right:** it arrives in five.
- **Too large:** it jumps over the answer, back, and over again, but settles in the end.
- **Far too large:** each jump lands further away than the last. In a real run you'll see the loss climb and then turn into `NaN`.

So when training goes wrong, change the learning rate first.

@widget fit

### Which examples do you look at?

Our loop looks at every example before each step. With a billion examples that's hopeless. In practice you take a small random handful, a **mini-batch**, and step using that. The direction is a little wrong each time and right on average, and you take thousands of steps in the time one full pass would need.

@old ml-gd All examples (smooth), one example (jumpy), a small batch (in between).

One full pass over the data is an **epoch**.

## Yes or no

Rent is a number. Many questions aren't: will this tenant miss the next payment? A line is the wrong shape for that, because it happily answers 1.7 or −0.3. We want a chance between 0 and 1.

The fix is small. Keep the line, call its result a **score**, and squash the score into the range 0 to 1.

@code learning/yes_no.py#squash yes_no.py: the squashing function (sigmoid)

@code learning/yes_no.py#train yes_no.py: the same loop as before

@run learning/yes_no.py

This is **logistic regression**. Look at the middle: at 4 days late the model says about 50%, because the examples themselves disagree there. One person who was 3 days late missed the payment, and one who was 5 days late didn't. Being unsure is the right answer.

@old ml-logistic Large negative scores go to 0, large positive ones to 1. The model is unsure only in the middle.

### The penalty for being confidently wrong

The last four lines of the output show how this model is scored. If something happened and you had said 90%, the penalty is small. If you had said 1%, it's 40 times larger. This is **cross-entropy** loss, and it's just "how surprised were you?"

Remember it. A language model is trained with exactly this penalty: it predicts the next token, and pays for how surprised it was by the real one.

## Asking questions instead

Lines multiply and add. People often decide differently: they ask one question, then another. A **decision tree** does that, and it finds its own questions.

Here are ten tenants, with the days they were late and how long they've lived there. How should a tree choose its first question? Try them all, and keep the one that separates the two groups best.

@code learning/tree.py#mixed tree.py: how mixed is a group, and which question sorts it best?

`mixed` is 0 when everyone in a group is the same and 0.5 when it's half and half. (It's called Gini impurity.) After that, each side repeats the same thing until its group is pure.

@run learning/tree.py

You can read the result to a colleague: *new tenants who are three or more days late will miss the next payment; long-standing tenants pay even when late.* A straight line couldn't say this, because "late" means different things for the two groups.

Notice what we did **not** do. We didn't scale the numbers, and we didn't tell the tree which column matters. For ordinary tables of data, that's a big part of the appeal.

@old2 ml-trees Two common ways to measure "mixed". Both peak at half and half, and they usually pick the same question.

## Many weak trees beat one clever tree

Trees have a serious flaw. Keep asking questions and every example ends up alone in its own box. The tree has then memorised the data, mistakes included.

We can measure that. The program below makes up data from a known curve plus random noise. The noise has an error of 1.00, so nothing can honestly score better than that on new data. "Seen" is the error on the examples used for training, and "new" is the error on fresh ones.

@code learning/forest.py#compare forest.py: one tree, a forest, and boosting

@run learning/forest.py

Look at the first row. The deep tree is nearly perfect on what it has seen, 0.22, and poor on new data, 2.50. Scoring below 1.00 on seen data proves that it learned the noise. This is **overfitting**, and the next chapters come back to it.

There are two ways to fix it with more trees.

**A random forest asks for many opinions.** Each tree gets a random sample of the rows and a random choice of columns, so each one memorises *different* noise. Average them and the noise mostly cancels, while what they agree on stays.

@old ml-bagging-rf Different samples, different trees, one average.

**Boosting repairs mistakes.** Start with the plain average. Fit a very small tree to whatever is still wrong, add a tenth of it, and repeat. No tree is good alone. After 100 rounds the error on new data is 1.28, the best of the three.

@old ml-gboost Each small tree is trained on what the earlier ones got wrong.

| | Forest | Boosting |
|---|---|---|
| Trees are built | side by side | one after another |
| Each tree is | deep | small |
| Mainly fixes | memorising | being too simple |
| Settings to tune | few, hard to get wrong | several, and too many rounds will overfit |
| Reach for it | as a quick, solid first try | when you want the best score on a table |

The well-known boosting libraries are XGBoost, LightGBM and CatBoost.

## Do you still need this in the age of language models?

Yes, for two reasons.

**They're often the right tool.** To score a payment for fraud, predict demand or rank leads, you have a table with numbers in it. Boosted trees answer in well under a millisecond, cost almost nothing to run and are hard to beat on such data. A language model would be slower, dearer and usually worse. Use one when the input is text, images or open-ended requests.

**The two work well together.** A cheap classifier in front of an expensive model can decide which requests need it. You'll see this again as routing, as input filters, and in the fraud design at the end of the book.

There are other families of learning too. In everything above, the examples came with answers. That's **supervised** learning.

@old ml-types Four families. A chat model uses three of them, one after another.

A chat model is first trained on raw text, where the next word is the answer (self-supervised), then on good example conversations (supervised), then on which of its answers were better (reinforcement learning).

## Interview questions

??? What is gradient descent, in plain words?
Start with any weights. Work out which direction would reduce the error, move a small step that way, and repeat. The size of the step is the learning rate: too small is slow, too large jumps past the answer and can blow up.

??? Why not use squared error for a yes-or-no model?
Because with a sigmoid its slope almost vanishes when the model is confidently wrong, which is exactly when it should learn most. Cross-entropy gives a large penalty and a strong push in that case.

??? Why does a single deep tree overfit, and how does a forest help?
It can keep splitting until each example has its own leaf, so it learns noise. A forest trains many trees on different random samples and columns. Their errors differ, so averaging cancels much of them.

??? What is the difference between bagging and boosting?
Bagging trains independent models side by side and averages them, which mainly reduces overfitting. Boosting trains models one after another, each on the remaining errors, which mainly reduces underfitting. Boosting can overfit if you run it too long.

??? You have a table with 50,000 rows and 30 columns. What do you try first?
A simple baseline such as logistic regression, then gradient-boosted trees. I'd compare both on held-out data. A neural network would come later, and only if there's a reason, such as text or images among the inputs.

??? When would you pick logistic regression over a stronger model?
When someone must be able to explain the decision, when data is scarce, or when the stronger model's gain is too small to pay for. Each weight shows how one input moves the score, which auditors and regulators like.

## Exercises

??? 1. Fit the best line with the formula, using NumPy, and check it against `np.polyfit`.
@work ml-linear The formula, checked

??? 2. Now reach the same line with gradient descent, with both a slope and a base.
Compare the numbers with exercise 1. They should match to three decimals.
@work ml-gd Steps instead of a formula

??? 3. In `line.py`, change the last flat's rent from 44 to 440, as if someone typed an extra zero. What happens to the best line?
The slope jumps from 0.43 to 5.7, and the line becomes useless for the other four flats. The squared miss of one bad row outweighs everything else. Check for such rows before you train, or use mean absolute error.

??? 4. Trees can also measure "mixed" with entropy. Work it out for a group of 4 yes and 4 no, split 3–1 and 1–3.
@work ml-trees Entropy, and how much one question helps

## In short

- Learning is: predict, measure how wrong, adjust, repeat.
- The loss is one number for "how wrong". Squared error for numbers, cross-entropy for yes or no.
- The learning rate is the first thing to check when training misbehaves.
- A tree finds its own questions, and memorises if you let it.
- A forest averages many opinions. Boosting repairs mistakes one small tree at a time.
- For tables of data, start with these, not with a language model.

@files learning/line.py learning/steps.py learning/yes_no.py learning/tree.py learning/forest.py

### Learn it another way

- Josh Starmer, [Gradient descent, step by step](https://www.youtube.com/watch?v=sDv4f4s2SB8) (video): fitting a line, one small step at a time. His [channel](https://www.youtube.com/@statquest) has trees, forests and boosting too.
- [scikit-learn user guide](https://scikit-learn.org/stable/user_guide.html): the standard library, with an example for everything here
