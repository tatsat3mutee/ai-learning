Shake a coin in a closed box. Open it: heads or tails, half the time each. Shake it **twice** before opening. Still half and half. Shaking a shaken coin changes nothing.

Now do the same with a **qubit**. One "shake" gives 0 or 1, half the time each. Two shakes give **0 every single time**.

@code quantum/coin.py#coin coin.py: shake once, shake twice

@run quantum/coin.py

A coin can't do that. If it were secretly 0 or 1 after the first shake, the second one would mix it up again. So something else must be going on in the box. That something is the whole subject.

## Two numbers instead of one

A coin is described by a chance: 50% heads. A qubit is described by **two numbers**, one for 0 and one for 1. They're called **amplitudes**, and they can be **negative**.

To get the chance of an answer, square its amplitude. After one shake both are 0.71, and 0.71² = 0.5. That's the fifty-fifty.

The shake is called the **H gate** (H for Hadamard). It does this:

- From a certain 0: make both amplitudes +0.71.
- From a certain 1: make them +0.71 and **−0.71**.

Now follow the second shake by hand. There are two ways to end at 1:

| Way | Amplitude |
|---|---|
| 0 → 0 → 1 | 0.71 × 0.71 = **+0.5** |
| 0 → 1 → 1 | 0.71 × −0.71 = **−0.5** |
| together | **0** |

They cancel. There's no way left to get 1, so you always get 0. The two ways to 0 are both +0.5 and add up to 1.

This cancelling is called **interference**. Water waves do it, and noise-cancelling headphones do it. Ordinary chances can't, because there's no such thing as a −50% chance.

If you remember one sentence about quantum computing, take this one: *it's about arranging that wrong answers cancel.*

## Move one yourself

@widget qubit

Try these three things:

1. Press **H** once, then measure. Press **H** twice, then measure.
2. Press **X**, then **H**. Look at the sign of the second number. Then **H** again.
3. Drag the arrow to a place where 0 comes up about 85% of the time.

The arrow is the qubit. Pointing up means a certain 0, pointing down a certain 1, and sideways means fifty-fifty. A gate turns the arrow. That's all a one-qubit gate ever does.

(Real qubits can also turn forwards and backwards, out of the page, so the full picture is a ball, called the Bloch sphere. The circle is enough for everything in this part.)

## A minus sign you can't see

Two qubits, prepared differently. One has amplitudes +0.71 and +0.71, the other +0.71 and −0.71. Squaring removes the sign, so both should look the same when measured.

@code quantum/sign.py#sign sign.py: same chances, different states

@run quantum/sign.py

Measured directly, you can't tell them apart. After one more H, one always gives 0 and the other always gives 1.

So the sign is **real information**, hidden from a direct look. The **Z gate** changes only this sign. Quantum programs work on signs that nobody can see, and use H at the end to turn them into an answer that you can.

## Looking changes it

When you measure, you get a plain 0 or 1, and the amplitudes are gone. The qubit is now simply that answer. Measure again, and you get the same one.

This has consequences that surprise programmers:

- **You can't print a variable** halfway to see what's going on. Looking ruins the run.
- **You can't copy a qubit.** It's been proven impossible in general (the *no-cloning theorem*). No backups.
- **One run gives one answer.** To see the chances, run the same thing a thousand times and count. Each run is called a **shot**.

And a popular sentence is wrong: "a qubit is 0 and 1 at the same time, so it tries everything at once". When you look, you get *one* answer, at random. If that were all, it would be an expensive coin. The trick is to make the wrong answers cancel **before** you look.

## Interview questions

??? What is a qubit, in two sentences?
A system described by two amplitudes, one for 0 and one for 1, whose squares add up to 1. Measuring gives 0 or 1 with those squared chances, and destroys the state.

??? What is the difference between superposition and just not knowing?
If we only didn't know, applying H twice would still give a random result. A qubit returns to a certain 0, because its amplitudes interfere. Ordinary uncertainty has no minus signs and can't cancel.

??? Why can't you debug a quantum program by printing the state?
Reading the state is a measurement, which gives one bit and destroys the amplitudes. You debug small cases on a simulator, check known inputs, and compare counts over many shots.

??? What does the Hadamard gate do?
It turns a certain 0 or 1 into an equal mix, with a plus or minus sign that records which one it was. Applied again, it turns the sign back into a certain answer.

## Exercises

??? 1. In `coin.py`, start with X (so the qubit is 1), then apply H twice. What do you measure?
Always 1. H twice always brings you back to where you started. H is its own undo.

??? 2. Which gates turn 0 into 1 without using X? Use only H and Z.
H, Z, H. H makes both signs plus, Z makes the second one minus, and H turns that into 1. You saw exactly this in `sign.py`.

??? 3. In the box above, how would you prepare a qubit that gives 1 in 25% of the runs?
The amplitude of 1 must be 0.5, since 0.5² = 0.25. That's an arrow turned 60° from the top. In code: `gate(start(1), turn(60), 0)`.

## In short

- A qubit is two amplitudes. Chance = amplitude squared.
- Amplitudes can be negative, so ways to an answer can cancel.
- Gates turn the arrow. H goes between certain and undecided.
- A sign can't be seen directly, and still changes what happens next.
- Measuring gives one plain answer and ends it.

@files quantum/sim.py quantum/coin.py quantum/sign.py

### Learn it another way

- 3Blue1Brown, [But what is quantum computing?](https://www.3blue1brown.com/lessons/grover/) (video, 36 minutes): the best single video to start with
- IBM, [Basics of quantum information](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information): a full free course by John Watrous, with videos and proper maths
