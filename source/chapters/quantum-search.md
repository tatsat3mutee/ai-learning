Eight closed doors. Behind one is a prize. You may ask "is it this one?" as often as you like. How many questions do you need?

About four on average, and eight if you're unlucky. For a million doors, half a million questions.

A quantum computer needs **two** questions for eight doors, and about 785 for a million.

## Watch it happen

@widget grover

Press **Next** slowly, and watch the bars:

1. **Start.** All doors have the same small amplitude. Measure now, and you're just guessing.
2. **Ask.** The question turns the sign of the right door. Its bar now points *down*. All chances are still the same!
3. **Mirror.** Every bar is reflected at the average. The average is a bit lower than most bars, so those shrink a little. The one pointing down jumps far up.
4. Repeat.

Here's the same thing in numbers:

@code quantum/grover.py#grover grover.py: turn the sign, mirror at the average

@run quantum/grover.py

After one round, the right door has a 78% chance, and after two, 95%. This is **Grover's algorithm**, from 1996.

## Too much spoils it

Look at rounds 3 and 4 above. The chance falls to 33%, then to 1%. The algorithm **overshoots**.

That's unlike anything in ordinary programming, where searching longer never makes you less likely to have found it. Here you turn the state towards the answer, step by step, and if you keep turning, you turn past it. So you must know **when to stop**: after about 0.8 × √(number of doors) rounds.

## How good is that, really?

The lower table shows it: 65,536 doors, 201 questions instead of about 32,768. The number of questions grows with the **square root**. Four times as many doors need only twice the questions.

That's impressive, and it's worth being sober about three things.

**It isn't exponential.** "Tries all the answers at once" would need one question. Grover needs √N, and it's proven that nothing can do better for a plain search.

**A database isn't the use case.** To search your data, it would first have to be loaded, which takes longer than searching it normally. And databases have indexes. Grover fits problems where you can *check* an answer by a calculation, such as "does this key open the lock?"

**Each quantum question is slow.** Real quantum steps are thousands of times slower than ordinary ones, and need error correction on top. A square-root gain can easily be eaten up by that. For most practical sizes, an ordinary computer will stay faster for a long time.

## Where the big gains are

| Problem | Best known gain | Why |
|---|---|---|
| Factoring large numbers (Shor, 1994) | enormous | the problem has a hidden rhythm, and interference finds rhythms |
| Simulating molecules and materials | enormous for some | nature is quantum itself |
| Searching without structure (Grover) | square root | nothing to hold on to |
| Sorting, spreadsheets, web pages | none | nothing to cancel |
| Training language models | no proven practical gain | huge data must be loaded, and results read out |

**Shor's algorithm** is the famous one. Breaking today's common encryption (RSA) means factoring a number with hundreds of digits. Ordinary computers would need longer than the universe has existed. A large, error-corrected quantum computer would need hours or days. No such machine exists yet. The next chapter says what that means for you today.

The pattern: a large advantage needs **structure** that interference can use. "It's a hard problem" isn't enough.

## Interview questions

??? Explain Grover's algorithm without formulas.
Give all candidates the same amplitude. Repeat: turn the sign of the right one, then mirror all amplitudes at their average. Each round makes the right one larger and the others smaller. Stop after about 0.8 times the square root of the number of candidates, then measure.

??? Does a quantum computer try all answers in parallel?
It can prepare a state that includes all of them, but measuring gives only one, at random. The work is in making wrong answers cancel. If it simply tried everything at once, search would take one step instead of √N.

??? Would you use Grover to speed up a database?
No. Loading the data costs more than an ordinary search, and an index answers in a few steps. It's for problems whose answers can be checked by computing, and even there the slow quantum steps may cancel the gain.

??? Which problems profit most?
Those with structure that interference can use: factoring and related problems, and simulating quantum systems such as molecules. For problems without structure, the gain is at most quadratic.

## Exercises

??? 1. In the box, press Next until the chance falls again. How many rounds until it's high once more?
For eight doors, the chance is high after round 2, almost zero after round 4, and nearly 100% at round 6. It keeps turning, like the hand of a clock.

??? 2. How many questions for a billion doors? And if each quantum question takes 10,000 times longer than an ordinary one, who wins?
About 24,800 questions, instead of 500 million. Multiply by 10,000, and it's as if it took 248 million. Only twice as fast, before error correction. That's why the size of the constant matters.

??? 3. Think of a slow problem at your work. Is there structure that waves could use, or is it just a lot of data?
Nearly always it's a lot of data. Better ordinary software is the answer then.

## In short

- Turn the sign, mirror at the average, repeat, and stop in time.
- √N questions instead of N. Good, not magical.
- Doing more rounds than needed makes it worse.
- Large gains need structure: factoring, molecules.
- Loading large data is a problem of its own. It isn't a faster computer for everything.

@files quantum/sim.py quantum/grover.py

### Learn it another way

- 3Blue1Brown, [Grover's algorithm](https://www.3blue1brown.com/lessons/grover/) and the [follow-up](https://www.3blue1brown.com/lessons/grover-clarification) (videos): the same picture as an arrow that turns
- IBM, [Fundamentals of quantum algorithms](https://quantum.cloud.ibm.com/learning/en/courses/fundamentals-of-quantum-algorithms): Grover and Shor in full
