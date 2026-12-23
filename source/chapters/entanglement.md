Asha and Ravi play a game against you. They sit in different rooms and can't talk. You give each a card with 0 or 1 on it, and each must answer 0 or 1.

They win if their answers are **equal**. One exception: if **both** cards are 1, their answers must be **different**.

They may agree on any plan beforehand. How often can they win?

## The limit is 75%

Let's try every plan there is. There are only 16.

@code quantum/game.py#rules game.py: the best plan without qubits

The best is 75%. For example "always say 0" wins unless both cards are 1. Flipping coins together doesn't help either. It isn't a matter of cleverness. It's arithmetic.

Now let them share **two qubits**, prepared together before they went to their rooms.

@run quantum/game.py

**85.4%.** They still can't talk. Nobody cheats. And this has been tested in laboratories many times, with the two sides too far apart for any signal to pass in time. The 2022 Nobel Prize in Physics went to people who did such experiments.

## Two qubits, one state

What did they share? Make it yourself: H on the first qubit, then a CNOT.

@code quantum/pair.py#pair pair.py: two gates, and they belong together

@run quantum/pair.py

There are four amplitudes, one for each of 00, 01, 10 and 11. Only two aren't zero. So each qubit alone is a fair coin, and yet the two **always agree**.

This is **entanglement**: there is one state for the pair, and no separate state for each half. Two qubits that were simply prepared apart (last line) show all four answers.

Your first thought may be: "They're like a pair of gloves. I open my box, see the left one, and know that yours is the right one. Nothing strange." That's a good thought, and it's what the game **rules out**. Gloves are decided beforehand. Anything decided beforehand is just a plan, and no plan beats 75%.

## How do they do it?

They each turn their own qubit by an angle that depends on their card, and then measure.

@code quantum/game.py#quantum game.py: each turns only their own qubit

Two turns that are close together give nearly equal answers. Two that are far apart give mostly different ones. The angles are chosen so that three card combinations are 45° apart, and the fourth, where they must *differ*, is 135° apart. That gives 85.4% in all four cases, and it has been proven that no quantum plan does better.

@widget pair

Turn the two arrows and watch how often the answers agree. Find the angle between them at which they agree **half** the time.

## Can they send a message?

No, and this misunderstanding is everywhere.

Look at the last line of the output. Whatever card Ravi has, and whatever he does, Asha sees 0 in **50%** of the cases. She can't notice anything. Only when they meet later and compare lists do they see the pattern.

So entanglement gives you **agreement without communication**. It isn't a faster telephone.

## What is it good for?

- **Computing.** Without entanglement, a quantum computer is easy to simulate, because each qubit can be stored separately. It's a necessary ingredient of any advantage, though not enough on its own.
- **Secure keys.** Two people can make a shared secret and notice if anyone listened, because listening is measuring, and measuring disturbs it.
- **Protecting information.** Error correction spreads one qubit over many entangled ones, so that losing one loses nothing. That's the last chapter of this part.
- **Moving a qubit.** "Teleportation" uses an entangled pair and an ordinary message to rebuild a state somewhere else. The original is destroyed, and nothing travels faster than the message.

## Interview questions

??? What is entanglement?
Two or more qubits with a joint state that can't be written as separate states for each. Each one alone looks random, while together their results are correlated more strongly than any plan agreed beforehand could manage.

??? Can entanglement send information faster than light?
No. Each side's results are random whatever the other does. The correlation shows only when both lists are compared, and that needs an ordinary message.

??? How do we know the results weren't decided in advance?
Bell's theorem: anything decided in advance wins the card game (the CHSH game) at most 75% of the time. Experiments reach values above that and close to the quantum limit of about 85.4%.

??? How do you create an entangled pair?
Start with 00, apply H to the first qubit and then CNOT from the first to the second. That gives equal amplitudes for 00 and 11, called a Bell state.

## Exercises

??? 1. In `pair.py`, add an X on the second qubit at the end. What do you measure now?
Only 01 and 10. The two always *differ*. It's just as entangled as before.

??? 2. In `game.py`, set Ravi's angles to 0 and 0. What's the winning rate?
Exactly 75%, the same as without qubits. Entanglement alone does nothing. They need the right angles too.

??? 3. In the box, set both arrows to the same angle, whichever you like. How often do they agree?
Always, at any angle. That's the part that a pair of gloves can also do. The difference appears only at angles in between.

## In short

- H then CNOT makes two qubits that belong together.
- Each alone is random. Together they agree.
- It isn't a decision made beforehand: 85.4% beats the 75% limit for any plan.
- It can't send a message.
- Without it, a quantum computer could be simulated easily.

@files quantum/sim.py quantum/pair.py quantum/game.py

### Learn it another way

- John Watrous, IBM Qiskit, [Entanglement in action](https://www.youtube.com/watch?v=GSsElSQgMbU) (video): teleportation, and the game from this chapter
- Nobel Prize, [The 2022 prize in physics](https://www.nobelprize.org/prizes/physics/2022/popular-information/): the experiments, told for everyone
- Matuschak and Nielsen, [Quantum Country](https://quantum.country/): a careful text that helps you remember what you read
