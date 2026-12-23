A flat of 55 m² rents for ₹24,000 and one of 85 m² for ₹36,000. What would you pay for 60 m²? You probably said about ₹26,000. Nobody gave you a rule. You found one in the examples.

That is machine learning, and the computer finds the rule the same way you would if you had to do it slowly: guess, see how wrong you are, adjust, repeat.

## Watch a machine learn

Here are five flats. The first guess is deliberately silly: size doesn't matter, rent is zero.

@code open/learning.py#lines:1-99 learning.py: try it yourself

@run open/learning.py

The average miss falls from 30.6 to 0.84 in five small corrections, and the result agrees with your guess. The number it learned, 0.427, is called a **weight**. Our rule has one. A large language model has billions, and they are found by the same loop.

Three parts matter, and they return in every chapter:

- a **prediction** (rent = weight × size),
- a **measure of error** (how far off, on average),
- a **way to improve** (move the weight in the direction that shrinks the error).

The rest of this chapter changes the first part. Lines can't describe everything, so we go from lines to yes-or-no answers, then to trees, then to many trees working together.
