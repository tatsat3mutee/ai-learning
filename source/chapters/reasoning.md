Add these up and tell me only the **last digit**: 7, 4, 9, 6, 8, 5. No writing, answer in one second.

Hard. Now allow yourself notes: 7 and 4 make 1, and 9 makes 0, and 6 makes 6, and 8 makes 4, and 5 makes **9**. Every step was easy.

You didn't get smarter between the two tries. You got **room to work**.

## Give a small network some paper

Does that hold for a neural network? Let's test it. The same small network is used in two ways. In one it must give the answer at once. In the other it learns only "digit plus digit", and may write its last note down and read it again.

@code reasoning/steps.py#compare steps.py: at once, or step by step

@run reasoning/steps.py

With two or three numbers there's no difference. With six, answering at once is a pure guess (10%), and writing the steps gives 100%.

A larger network with more examples would push the first column up. But the lesson stays: one pass through a network is a fixed amount of work. If the problem needs more, the model must get more passes. And it gets one pass per **token it writes**. So writing *is* thinking time.

@fig rs_paper One pass is a fixed amount of work. Each written step buys another pass.

## From "think step by step" to reasoning models

People first got this with a prompt: "think step by step". It helped. Then models were **trained** to do it. They try a problem many times and are rewarded when the result checks out, as described in the fine-tuning chapter. They learn to plan, to test an idea, to notice a mistake and go back.

These are **reasoning models**. Most leading models today work this way, and many decide by themselves how long to think. You set how hard they try, usually with a setting called **effort**: low, medium, high and so on.

Thinking isn't knowledge. It works with what's in the prompt and what was learned in training. If the model doesn't know your return policy, an hour of thinking only gives you a well-argued guess.

| Thinking helps with | Thinking hardly helps with |
|---|---|
| maths, logic, planning | looking up a fact |
| finding the cause of a bug | sorting a message into a folder |
| a task with many conditions | rewriting a sentence |
| deciding the next step in a long job | anything a clear example already solves |

## What does it cost?

The thinking is written like any other text, so you pay the **output** price for it, even when you never see it. And you wait for it.

Here's an imagined test run, to show how to read such a table. Your numbers will be different, and you should measure them.

@code reasoning/effort.py#effort effort.py: cost for each right answer

@run reasoning/effort.py

Look at the easy tasks first. More effort changes nothing except the price: 1.1 cents becomes 64, for the same 95%.

On the hard ones, *medium* is worth it and *high* may be. The last step pays four times more for two extra points and takes over eight minutes.

So "how good is this model?" no longer has one answer. It has a **curve**: this good for this much money and time. When you compare models, compare curves. When someone shows you a score, ask at what effort.

A practical order:

1. Start in the middle.
2. Try one step lower. If your test set doesn't notice, stay there.
3. Go higher only for the kinds of task where the tests show a gain.
4. Use different settings for different jobs. Sorting mail and finding bugs don't need the same one.

And don't use effort to repair a bad prompt. If the model misunderstood the task, it will misunderstand it for longer.

## The empty answer

This one surprises nearly everyone. You set a limit of 4,000 tokens, because your answers are short. Then some answers come back **empty**.

@code reasoning/cutoff.py#cutoff cutoff.py: one limit covers thinking and answer

@run reasoning/cutoff.py

The limit counts the thinking too. On the hard question, the model used all 4,000 tokens to think and had none left to speak. You paid for all of it.

@fig rs_limit The thinking comes first and fills the same limit.

So:

- **Leave plenty of room.** OpenAI's guide suggests reserving at least 25,000 tokens at the start and then adjusting.
- **Check the stop reason** on every reply, as in the last chapter. Never treat an empty text as an answer.
- **Limit the effort, not the tokens,** when you want to save. A cut-off thought is money thrown away.

## Many tries, or a real check?

Another way to buy quality is to ask several times. Does a majority vote help? It depends on something people forget.

@code reasoning/votes.py#votes votes.py: three ways to use more tries

@run reasoning/votes.py

- **When mistakes are all different**, the right answer wins the vote, although each try is right only 45% of the time.
- **When there's one popular mistake**, voting makes things *worse*. More tries only make the wrong answer more certain.
- **With a real check**, such as running the tests, five tries reach 95% even with the popular mistake. You need just one right attempt, and something that recognises it.

The same model makes the same kind of mistake again and again, so the middle row is common. If you have extra money to spend, spend it on a check first.

## Working with a model that thinks

**Say what, not how.** Older prompts spelled out each step. A reasoning model often plans better than your list. Give it the goal, the limits, the format and what "done" means:

> Find why this test fails. Don't change the test. You're done when the full test suite passes. Report the cause in two sentences.

**Delete "think step by step".** It already does.

**Ask it to check itself against something outside.** "Run the tests before you answer" is useful. "Double-check your answer" much less.

**In an agent, send the thinking back.** When the model asks for a tool, its reply contains a thinking part, often hidden or encrypted. Return it unchanged together with the tool's result. Drop it, and the model forgets why it asked; some providers reject the request. Changing earlier messages can also make it invalid.

**Watch the context.** Old thinking takes up room in long conversations. Check what your provider keeps and what it counts.

**Show people something.** Thirty silent seconds feel broken. Show a short status line, or a summary if the provider offers one.

### Can you trust the reasoning you see?

Not fully. What you're shown is often a summary. And studies of reasoning models found that they don't always mention what really influenced their answer, such as a hint they were given. So read it for ideas when you debug. Don't use it as proof that the answer is right, or that a rule was followed. Check the *result*.

## Interview questions

??? What is a reasoning model?
A model trained to work through a problem in its own text before answering, usually with reinforcement learning on tasks whose results can be checked. Each token it writes is another pass through the network, so it can solve problems that don't fit into a single pass. It costs output tokens and time.

??? When would you turn reasoning down or off?
For lookups, sorting, extraction, short rewrites and anything where the first word must come fast. I'd confirm on a test set that quality doesn't fall, and set the effort per type of task.

??? Your model sometimes returns an empty answer. Why?
Probably the output limit was used up by the thinking. The stop reason shows it. Raise the limit or lower the effort, and make the code treat that stop reason as a failure instead of passing on empty text.

??? How do you compare two reasoning models fairly?
At several effort settings, on my own tasks, with quality, cost per correct answer and time for each. A model may win at low effort and lose at high. I'd compare whole curves and pick a point that fits our budget and waiting time.

??? Does majority voting improve accuracy?
Only when the mistakes differ between tries. If the model has a favourite wrong answer, voting strengthens it. A real check, such as tests or a calculation, is stronger, because one right attempt is enough.

??? Can you use the model's reasoning as an explanation for an audit?
No. The visible reasoning may be a summary and may leave out what actually mattered. For an audit I'd record inputs, sources, rules applied in code, and the checks that passed.

## Exercises

??? 1. In `steps.py`, give the first network 256 hidden units instead of 64. Which row changes?
Four numbers improve from 59% to 77%, and six stay at a pure guess. A bigger network does more in one pass, and there's always a slightly longer problem it can't do.

??? 2. In `votes.py`, set the chance of the popular mistake to 0.5. Do 15 votes help or hurt now?
Here 45% of the tries are right and about 27% fall for the popular mistake, so the right answer is the most common one. Voting helps, though less than when every mistake is different.

??? 3. Take five real tasks from your work. For each, guess the lowest effort that will do, then test it.
Most people guess too high for at least two of them.

??? 4. Your agent makes 20 calls per task at high effort. Where would you save first?
Look at which calls need thought. Often it's the plan at the start and the check at the end. Reading files in between can run at low effort, if the provider lets you change it without losing the cache.

## In short

- One pass is a fixed amount of work. Writing steps buys more.
- Thinking helps with working things out, not with knowing things.
- You pay for all of it, and it counts towards the output limit.
- Compare models by curve: quality for a given cost and time.
- A real check beats many votes.
- Give the goal and what "done" means. Then check the result, not the story.

@files reasoning/steps.py reasoning/votes.py reasoning/effort.py reasoning/cutoff.py

### Learn it another way

- Stanford CME295, [LLM reasoning](https://www.youtube.com/watch?v=k5Fh-UgTuCo) (video): a full university lecture on the subject
- OpenAI, [Reasoning models](https://developers.openai.com/api/docs/guides/reasoning.md): effort levels, limits and prompting advice
- Anthropic, [Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking): the same for Claude, including tools and caching
- Wei and others, [Chain-of-thought prompting](https://arxiv.org/abs/2201.11903) (2022): where writing out the steps became popular
- Chen and others, [Reasoning models don't always say what they think](https://arxiv.org/abs/2505.05410) (2025): why the visible reasoning isn't proof
