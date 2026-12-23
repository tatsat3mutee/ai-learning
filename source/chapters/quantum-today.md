Your circuit works perfectly in the simulator. You run the two-gate pair from the entanglement chapter on a real machine, and next to 00 and 11 you also find a few 01 and 10. They should be impossible.

Nothing is wrong with your code. Real qubits make **mistakes**.

## One mistake in a thousand

A good quantum gate today fails about once in a thousand times, some a little less, some more. That sounds fine. But you've seen in this book what happens to small errors in long chains.

@code quantum/noise.py#alone noise.py: how long can a circuit be?

@run quantum/noise.py

At one error in a thousand, a circuit with 1,000 steps comes through clean 37% of the time. The famous algorithms need **millions or billions** of steps. That's the gap between today's machines and the promises. It isn't about the number of qubits. It's about **errors**.

## The way out

The lower part of the output shows the idea. Store one bit several times and let the majority decide. At 1% error, three copies bring it down to 0.03%.

Now look at the last line. At 60% error, more copies make it **worse**. There's a **threshold**: below it, adding copies helps; above it, it hurts.

Qubits can't be copied, as you know, and they also suffer from wrong signs. So the real method spreads one good **logical qubit** over many **physical** ones that are entangled, and checks them again and again without looking at the information itself. The threshold idea stays the same.

Whether real hardware could get below that threshold was an open question for decades. In December 2024, Google showed it: a larger code had *fewer* errors, by about half for each step up in size. It was one logical qubit that only had to remember, not compute. But it worked.

## Where things stand

*(Checked in December 2026. This section will age fastest.)*

- **Machines** have around 100 to 150 qubits, from IBM, Google and others, and anyone can use some of them over the internet.
- **Logical qubits** are being demonstrated in small numbers. In July 2026, IBM and the University of Chicago reported a calculation on 70 qubits that could *detect* errors. Detecting means throwing away bad runs, not yet repairing them. Google's 2026 review reports magic state cultivation, a way to prepare the special states that some gates need, with [40 times fewer errors](https://blog.google/innovation-and-ai/technology/ai/2026-google-year-in-review/). It also says it sold MIT access to an on-premises quantum computer.
- **"Quantum advantage"** has been claimed several times, for tasks chosen because they're hard for ordinary computers. Each time, others look for a faster ordinary method, and sometimes find one. Useful advantage, on a problem somebody would pay for, isn't settled.
- **The plan:** IBM is aiming for a machine with 200 logical qubits in 2029. Useful chemistry and breaking encryption need more than that. Plans have slipped before.

So: real progress, and not yet useful for your daily work. Be suspicious of anyone who says otherwise, in either direction.

### What about AI?

"Quantum AI" sells well. To be plain: there's no proven practical advantage for training or running language models. Loading large data into a quantum computer is slow, and that alone cancels most ideas. The help goes the other way today: ordinary AI is used to design and correct quantum hardware.

## The part you should do now

One effect of quantum computing is already in your working life, although no machine can do it yet: **encryption**.

A large quantum computer could break RSA and elliptic curves, which protect nearly all web traffic, logins and signatures. And someone can **record** encrypted traffic today and open it later. This is called *harvest now, decrypt later*. If your data must stay secret for ten or fifteen years, it's a problem now.

New methods exist and run on ordinary computers. NIST published the first standards in August 2024: **ML-KEM** for exchanging keys, **ML-DSA** and **SLH-DSA** for signatures. Its plan retires the old methods in steps, with 2030 and 2035 as the key years.

If you build software, four steps make sense:

1. **Make a list**: where do we use RSA or elliptic curves? Certificates, tokens, libraries, partners.
2. **Mark what must stay secret longest.** Start there.
3. **Make the method easy to change**, by configuration and not by code.
4. **Update your libraries.** Much of this arrives through TLS and your cloud provider.

(Symmetric encryption such as AES-256 is fine. Grover's square root only halves its strength.)

## Run it on a real machine

This is easier than most people think, and it's free to try. First on your own computer:

@code quantum/real_qiskit.py#qiskit real_qiskit.py: the entangled pair in Qiskit

@run quantum/real_qiskit.py

Do you recognise the two steps? Everything you learned with our small simulator carries over.

For the real machine, open an account on the [IBM Quantum Platform](https://quantum.cloud.ibm.com/). Its free plan included about 10 minutes of machine time per 28 days when I checked, which is enough for many small circuits. The site shows the current code for sending a job. Then compare your counts with the perfect ones. The few 01 and 10 you find are the noise from the start of this chapter, and now you know what they are.

## How to go on

- **Two hours a week, for curiosity:** the 3Blue1Brown videos, then the free IBM course *Basics of quantum information*.
- **Seriously:** linear algebra first (vectors, matrices, complex numbers). Then the four IBM courses in order.
- **For your job:** the encryption list above. It's the quantum skill companies need right now.

## Interview questions

??? Why aren't quantum computers useful yet?
Errors. Gates fail about once in a thousand times, while useful algorithms need millions of steps or more. Error correction can fix that, but costs many physical qubits for each logical one. Large corrected machines are still being built.

??? What is the difference between physical and logical qubits?
A physical qubit is one device that makes mistakes. A logical qubit is spread over many physical ones, with constant checks, so that its error rate is far lower. When someone quotes a number of qubits, ask which kind.

??? Should our company worry about quantum computers?
Not about computing, but about encryption: yes. Data recorded today could be read later. I'd list where we use RSA and elliptic curves, start with long-lived secrets, and plan the move to the NIST standards.

??? Will quantum computers speed up AI?
There's no proven practical advantage for today's models. Loading data and reading out results are bottlenecks. I'd follow the research, and wouldn't plan a product around it.

??? A vendor says their 1,000-qubit machine will transform your business. What do you ask?
What's the error rate per two-qubit gate? How many logical qubits? On which problem did it beat the best ordinary method, and who checked? What does it cost per useful answer?

## Exercises

??? 1. In `noise.py`, find the error per step at which a circuit with 1,000,000 steps succeeds 90% of the time.
About one in ten million: (1 − 10⁻⁷) to the power 1,000,000 ≈ 90%. That's ten thousand times better than a gate that fails once in a thousand.

??? 2. Look up which signature and key method your company's main website uses. (Click the lock in the browser, or use `openssl s_client`.) Is it ready?
Many sites already use a mixed key exchange with ML-KEM in it (often shown as X25519MLKEM768). Certificates usually still use RSA or elliptic curves.

??? 3. Find a news article about a quantum breakthrough from this year. Which of the four vendor questions does it answer?
Usually one, sometimes none. Now you can read such articles in two minutes.

## In short

- The limit is errors, not the number of qubits.
- Below a threshold, more qubits mean fewer errors. That has been shown.
- Useful machines are years away, and nobody knows exactly how many.
- No proven gain for AI.
- Encryption is the part to act on now: list, prioritise, make it changeable.
- You can run your first circuit on a real machine today, for free.

@files quantum/noise.py quantum/real_qiskit.py

### Learn it another way

- Qiskit, [Global Summer School 2026](https://www.youtube.com/playlist?list=PLcYB0kKPI4a8) (videos): a full lecture series that starts from the fundamentals
- IBM, [Quantum learning](https://quantum.cloud.ibm.com/learning/en): all courses, free
- Help Net Security, [NIST's countdown to retire old encryption](https://www.helpnetsecurity.com/2026/10/28/nist-post-quantum-cryptography-migration-roadmap/) (October 2026)
- Scott Aaronson, [Shtetl-Optimized](https://scottaaronson.blog/): a researcher who takes both the hype and the dismissals apart
