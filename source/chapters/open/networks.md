A shop gives a discount if you are a member **or** you have a coupon, but not if you have both. Easy for you. Impossible for the straight-line models of the last chapter, however long you train them.

## The problem one unit can't solve

A single unit adds up its inputs and fires if the total is high enough. Adding a second fact can only push the total further the same way, so it can't say "yes to one, no to both". Three units can.

@code open/networks.py#lines:1-99 networks.py: try it yourself

@run open/networks.py

Read the last column. The first hidden unit spots "at least one", the second spots "both", and the output says "the first, but not the second". Neither hidden unit is the answer. Each is a useful **halfway fact**.

That's why networks have layers: early ones build halfway facts, later ones combine them. I chose these weights by hand, which works for three units and not for three billion. So the main question of this chapter is how a network finds its own weights. The answer is called backpropagation.
