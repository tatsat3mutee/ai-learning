Someone hides a function from you. It takes 0 or 1 and gives back 0 or 1. You want to know one thing: does it give the **same** answer for both, or **different** ones?

How many times must you ask it? Twice, clearly. Ask f(0), ask f(1), compare. There's no way around it.

With a qubit, **once is enough**.

## Ask once

@code quantum/ask_once.py#ask ask_once.py: H, one question, H

@run quantum/ask_once.py

All four possible functions, one question each, always right. This is **Deutsch's algorithm**. The idea goes back to the physicist David Deutsch in 1985, and it was the first sign that a quantum computer could beat an ordinary one at anything.

How does it work? You know every part already:

1. **H** makes both inputs possible.
2. **The question** turns the *sign* of each input for which the function says 1.
3. **H** turns the signs into an answer.

If the function says the same for both, both signs are equal, and H brings back a certain 0. If they differ, one sign is minus, and H gives a certain 1.

Be careful about what we did *not* get. We don't know f(0), and we don't know f(1). We learned only whether they agree. Quantum computers don't hand you all the answers at once. They're good at one thing about all the answers **together**.

## Read a circuit

People draw these programs as **circuits**. Each line is a qubit. Time goes from left to right. Boxes are gates.

You need surprisingly few:

| Gate | What it does |
|---|---|
| **H** | certain ↔ undecided |
| **X** | swaps 0 and 1 |
| **Z** | turns the sign of 1 |
| **CNOT** (●—⊕) | flips the second qubit *if* the first is 1 |

It isn't programming with variables and loops. It's closer to sheet music: a fixed list of what happens, on which line, in which order.

## Build your own

@widget circuit

Tap a gate, then tap a place on a line. The bars show the chance of each answer, live. A bar pointing down has a **minus** sign.

Start with these:

1. **H on the first line.** Two bars.
2. **H on every line.** Eight equal bars. Three qubits, eight answers.
3. **H, Z, H on one line.** The answer is a certain 1.
4. **H on the first line, then a CNOT.** Only 00 and 11 are left. The next chapter is about this one.

## Why it can't simply be simulated

You just used a simulator. Why build a real machine at all? Look at how much a simulator must remember: one number for each possible answer.

@code quantum/size.py#size size.py: each extra qubit doubles it

@run quantum/size.py

Each qubit you add **doubles** the memory. A laptop manages around 30. At 50 you need a supercomputer, and at 100 there isn't enough computer on Earth.

A real machine doesn't store these numbers. It *is* them. That's where the possible advantage comes from.

Possible, not automatic. You still get only one answer per run. And clever simulators do much better than this table on many circuits, by finding structure in them. So "it has more than 50 qubits" doesn't mean "it's useful".

## Every step can be undone

One rule has no equal in ordinary code: until you measure, **every gate can be reversed**. H undoes H, X undoes X. Nothing is ever deleted.

That's why there's no "set to zero" and no `x = 5` in the middle of a circuit. An ordinary AND takes two bits and returns one, so it forgets something, and that isn't allowed. Quantum circuits keep the inputs and write the result onto an extra qubit. This costs space, and it's one reason real algorithms need more qubits than you'd expect.

## Interview questions

??? What does Deutsch's algorithm show?
That one question can reveal a property of a function (same or different) that needs two questions classically. It doesn't reveal the individual values. It's a tiny example of the general pattern: prepare all inputs, mark with signs, interfere, measure.

??? Why does simulating n qubits take so much memory?
The state has 2ⁿ amplitudes, one per possible answer, and in general none can be left out. Each additional qubit doubles that. Circuits with little entanglement or special structure can be simulated far more cheaply.

??? Why must quantum gates be reversible?
The physics between measurements loses no information, so every gate has an inverse. Operations that forget, such as AND, are rewritten to keep their inputs and put the result on an extra qubit.

??? What does a CNOT do when the control qubit is undecided?
It ties the two together. The target flips only in the part of the state where the control is 1, so the result is a single joint state in which the two answers agree.

## Exercises

??? 1. In the circuit box, put X on the first line and then H, Z, H on it. What's the answer, and why?
A certain 0. H, Z, H does the same as X, so together that's X twice: back to the start.

??? 2. In `ask_once.py`, remove the last H. What do you measure for "copy"?
0 or 1 at random, for every function. The answer is in the signs, and without the last H you can't see them.

??? 3. Build a circuit where all eight answers are equally likely except that 111 has a minus sign. What do the *chances* look like?
Exactly the same as without the sign. Marking an answer isn't the same as finding it. You'll see in the search chapter what's still missing.

## In short

- The pattern: make everything possible, mark with signs, let wrong answers cancel, measure.
- You learn something about all answers together, never all the answers.
- A circuit is read from left to right, one line per qubit.
- Each qubit doubles what a simulator must store.
- Until you measure, every step can be undone.

@files quantum/sim.py quantum/ask_once.py quantum/size.py

### Learn it another way

- John Watrous, IBM Qiskit, [Quantum circuits](https://www.youtube.com/watch?v=30U2DTfIrOU) (video): the proper lesson. It uses some linear algebra.
- [Quirk](https://algassert.com/quirk): a circuit simulator you can drag gates into, much larger than ours
- [IBM Quantum Composer](https://quantum.cloud.ibm.com/composer): the same idea, and it can send your circuit to a real machine
