@include open/measuring

## Seen or new?

A student who has seen the exam paper scores 100%. That tells you nothing. Models are the same, so the first rule is: **test on examples the model has never seen.**

Split your data into three parts before you do anything else.

| Part | Used for | Compare it to |
|---|---|---|
| Training | learning the weights | the lessons |
| Validation | choosing settings, comparing versions | practice exams |
| Test | one final, honest number | the real exam |

Why isn't one held-out part enough? Because you look at it many times. Try fifty settings, keep the best, and part of that "best" is luck on those particular examples. The test set stays closed until the end.

### Too simple, too clever

Here are twelve noisy points from a smooth wave, fitted with a straight line, a gentle curve and a very wiggly one.

@old ml-bias-var The left one misses the pattern. The right one hits every point and still has it wrong.

@work ml-bias-var Error on the points it saw, then on new ones

The columns are the wiggliness, the error on seen points, and the error on new points. The wiggly curve has the *lowest* error on what it has seen, 0.004, and the *highest* on new points, 0.99. If you'd looked only at the first number, you would have chosen the worst model.

- **Underfitting** (too simple): bad on both.
- **Overfitting** (too clever): great on seen, bad on new.

@old2 ml-bias-var As a model gets more flexible, the seen error keeps falling. The new error falls, then turns up.

One remedy is to charge the model for being complicated. Add a small penalty for large weights to the loss, so it uses them only when they really help. This is **regularisation**. The *ridge* kind shrinks all weights a little. The *lasso* kind pushes unhelpful ones to exactly zero, so it also picks your columns for you.

## The leak

This is the most expensive mistake in the field, and it's easy to make. Watch it happen on data that contains **nothing at all**: random numbers, with labels from coin flips. No method can honestly beat 50%.

@code measuring/leak.py#leak leak.py: the same model, one step in a different place

@run measuring/leak.py

87% on coin flips. The model was tested on rows it hadn't trained on, so where did it cheat? In the step before. The 20 "best" columns were chosen by looking at **all** rows, including the test rows. With 5,000 random columns, some will match those labels by chance, and those are the ones that got picked.

Choose the columns inside each training part and the magic disappears.

The rule: **anything that learns from data must learn from the training part only.** That includes choosing columns, filling gaps with an average, and scaling.

@work ml-scaling Scaling done right: the average and spread come from the training rows

Other leaks to look for:

- **The same person on both sides.** Split by customer, not by row.
- **The future.** To predict next month, train on earlier months. A random split lets the model see tomorrow.
- **A column that knows the answer**, such as "refund date" when you predict refunds.
- **Duplicates.** The same document in slightly different form, once on each side.

If a result looks too good, suspect a leak before you celebrate.

## Right about what?

Back to fraud. "How often is it right?" was the wrong question, because fraud is rare. Ask two better ones.

- **Precision:** when it raises an alarm, how often is it real?
- **Recall:** of all the real frauds, how many did it catch?

@old ml-class-metrics Every answer lands in one of four boxes. Both questions are read from it.

Work it out for the detector at the start. It raised 50 alarms and 16 were real, so precision is 16/50 = 32%. There were 20 frauds and it caught 16, so recall is 16/20 = 80%. The lazy one that always says "fine" has a recall of zero, and now you can see it.

### You choose the balance

Most models give a score, not a yes or no. You decide where the line is. Lower it and you catch more, with more false alarms. So precision and recall pull against each other, and which matters more isn't a maths question. It's a money question.

@code measuring/threshold.py#threshold threshold.py: what does each line cost?

@run measuring/threshold.py

Here a missed fraud costs ₹5,000 and a wrongly blocked customer ₹150. The cheapest line is at 55. It catches 95% of the fraud and is right only one time in four, and that's **fine**, because false alarms are cheap. If each wrongly blocked customer cost ₹3,000, the best line would move up.

The usual setting of 50% has no special meaning. Choose the line from costs, on validation data.

@widget threshold

If you need one number, **F1** combines precision and recall and is low when either is low. To compare models without choosing a line, people use the area under a curve. Prefer the precision–recall curve when what you're looking for is rare. The ROC curve looks flattering then, because the huge pile of easy "fine" cases counts in its favour.

## A good test, a rare problem

A check catches 95% of bad cases and is wrong on only 5% of good ones. It raises an alarm. How likely is the alarm to be real?

Most people say 95%. It depends on something you weren't told: how common the problem is.

@code measuring/base_rate.py#base base_rate.py: the same check, three situations

@run measuring/base_rate.py

If one case in a thousand is bad, 98 alarms in 100 are false, from a check that is "95% accurate". Picture 100,000 people: 100 have the problem and 95 are caught. But 5% of the other 99,900 is 4,995 false alarms, and they bury the real ones.

@old ml-probability Once you know the alarm went off, only that circle matters. Most of it may lie outside the real cases.

This will matter to you directly. Suppose you put a filter in front of a chatbot to spot attacks, and one message in a thousand is an attack. Most of what it blocks will be innocent people. Ask how rare the thing is **before** you trust the alarm.

### When examples are rare

With 20 frauds in 1,000, a model can ignore them and still have a low loss. You can count mistakes on the rare kind more heavily (class weights), show it more of them, or show it fewer of the common kind. Do this to the **training** part only. The test must keep the real proportions, or its numbers describe a world that doesn't exist.

## When the answer is a number

For rents and forecasts, use an error people understand.

| Measure | Says | Watch out for |
|---|---|---|
| Mean absolute error | "off by ₹600 on average" | hides a few huge misses |
| Root mean squared error | the same unit, large misses count more | one bad row can dominate |
| R² | how much better than always guessing the average | can be high and still useless for your purpose |

Always compare with something simple: the average, last week's value, the rule you use today. "Off by 8%" means nothing until you hear that yesterday's number, copied, is off by 7%.

## The same mistakes, with language models

Nothing here goes away when the model gets larger. Only the names change.

| Here | With language models |
|---|---|
| Test rows leaked into training | The benchmark's questions were in the training text |
| Tuning on the test set | Rewording a prompt until your ten examples pass |
| One accuracy number | "It got 92% on our eval", with no look at which 8% |
| No baseline | Shipping an agent without trying a single good prompt |
| Rare cases hidden in the average | One language or customer failing while the total looks fine |

The Trust part of this book builds the tools for the right-hand column.

## Interview questions

??? Your model is 99% accurate. What do you ask?
How common is the thing it detects, and what does always giving the usual answer score? Then precision and recall for the rare class, how the data was split, and whether any information leaked. Finally, what each kind of mistake costs.

??? Explain precision and recall without formulas.
Precision: when it says "found one", how often is that true? Recall: of all the ones that exist, how many did it find? A nervous alarm has high recall and low precision. A cautious one is the reverse.

??? How do you know whether a model is overfitting?
Compare its error on training data with its error on held-out data. A large gap means it learned its examples. If both are bad, it's underfitting.

??? What is data leakage? Give an example that is easy to miss.
Information reaches training that won't be there in real use. An easy one to miss is choosing features or computing averages on the full data before splitting. In the experiment here, that alone turned coin flips into 87%.

??? Why do you need both a validation and a test set?
Every time you pick the best of several options on a set, you fit it a little. After many choices the validation score is too optimistic. The test set is used once, so it isn't.

??? How do you choose a threshold?
Put a cost on each kind of mistake, compute the total cost at each threshold on validation data, and take the cheapest. Check it again when costs or the share of positives change.

??? How would you split data for predicting next week's demand?
By time: train on the past, validate on the following weeks, test on the most recent ones. A random split would train on days after the ones being predicted.

## Exercises

??? 1. Compute precision, recall and F1 by hand for ten predictions, then check with code.
@work ml-class-metrics From four counts to three measures

??? 2. In `threshold.py`, set ALARM to 3000. Where is the cheapest line now?
It moves up to 65: 5 missed frauds and 11 false alarms cost ₹58,000, against ₹200,000 at 55. Same model, different business, different line.

??? 3. In `leak.py`, reduce the 5,000 columns to 50. Does the leak get better or worse? Why?
Much smaller. With fewer random columns there are fewer lucky matches to pick from. Leaks through selection grow with the number of things you try. The same is true when you try 200 prompts on 20 examples.

??? 4. Compute the usual measures for a model that predicts a number.
@work ml-metrics From errors to R²

## In short

- Test on data the model has never seen, and open the test set once.
- Low error on seen data proves nothing.
- Anything that learns must learn from the training part only. If it looks too good, look for the leak.
- When something is rare, use precision and recall, and choose the line from costs.
- Ask how rare it is before you trust an alarm.
- Always compare with something simple.

@files measuring/leak.py measuring/threshold.py measuring/base_rate.py

### Learn it another way

- Josh Starmer, [ROC and AUC, clearly explained](https://www.youtube.com/watch?v=4jRBRDbJemM) (video): what happens as you move the line, one step at a time
- scikit-learn, [Common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html): leaks, with code for each
- Google, [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml): practical advice on starting simple and measuring well
