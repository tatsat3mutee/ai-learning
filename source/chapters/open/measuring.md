Someone shows you a fraud detector that is right 98% of the time. Would you buy it?

## The 98% model that is useless

Here are 1,000 payments, 20 of them fraud, and two detectors.

@code open/measuring.py#lines:1-99 measuring.py: try it yourself

@run open/measuring.py

The first "detector" is one line that always says *fine*. It scores 98% and catches nothing. The second scores **lower** and catches 16 of the 20. It pays for that with 34 false alarms, and whether that's a good deal depends on what a false alarm costs you.

So a single score can point you to the worse model. This chapter is about asking the right question of a model: right **about what**, on data it has **never seen**, compared with doing something **simple**? The same three questions decide whether you can trust a language model, later in the book.
