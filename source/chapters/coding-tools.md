You ask a coding agent: "Write a function that splits a bill between friends." Three seconds later you have it. It runs. Is it right?

## Three right answers

Here are three versions a good tool might give you. All of them look fine. Split ₹100 between three people:

@code coding/vague.py#vague vague.py: which one did you want?

The second loses a paisa. The first gives numbers nobody can pay. The third gives one friend a paisa more. Which is right? **You never said.** The tool had to choose, and it didn't tell you that it was choosing.

Now add three examples and one rule for a strange case:

@code coding/vague.py#clear vague.py: a few examples remove the doubt

@run coding/vague.py

The examples pick out version three. They also show that **none** of them handles zero people properly. You found that before it reached a customer, by writing four lines.

This is the main skill with coding tools. The typing is done for you. What's left is saying exactly what you want, and finding out whether you got it.

## The working loop

@fig ct_loop You own the two ends. The tool does the middle.

**1. Let it look first.** "Read the billing code and tell me how discounts work. Don't change anything." You'll find out whether it understood, and so will you.

**2. Agree on a plan.** Ask which files it will change and what it's unsure about. Correcting a plan takes a minute. Correcting 600 lines takes an afternoon.

**3. Small pieces.** One change you can read in ten minutes. If you wouldn't review it from a colleague, it's too big.

**4. Give it a way to check itself.** The command that runs the tests, a page to open, an expected output. A tool that can see its own mistakes fixes many before you notice. This makes more difference than any clever wording.

**5. Read the change.** All of it. You'll be the one explaining it later.

**6. Save often.** Commit each good step, so you can always go back. If it goes wrong twice in the same way, stop. Start a fresh conversation with what you've learned, instead of arguing in the old one, whose context is now full of failed attempts.

### A request that works

> **Goal:** Members get 10% off. Coupons take off ₹50 from ₹500 upwards. Discount first, then coupon.
> **Where:** `pricing.py`. Follow the style of `tax.py`.
> **Don't touch:** the tests in `tests/api/`, the database.
> **Done when:** `pytest tests/pricing` passes, with new tests for exactly ₹500 and for ₹499.
> **If something is unclear, ask first.**

Goal, place, limits, proof. It takes two minutes to write.

### Tell it once

If you repeat something in every conversation, put it in a file in the project. Many tools read `AGENTS.md`; Claude Code reads `CLAUDE.md`. Include what can't be seen from the code: how to run the tests, a few firm rules, what's off limits. Keep it under a page. Long files get ignored, by models and by people.

## The tests are green. So what?

Ask a tool for code *and* tests, and it's easy to get tests that agree with the code whatever it does. How can you tell? **Break the code on purpose**, and see whether the tests complain.

@code coding/mutants.py#code mutants.py: weak tests and good tests for the same function

@code coding/mutants.py#mutants mutants.py: seven ways to break it

@run coding/mutants.py

Both sets pass, and both run every line, so a coverage report says 100% for each. But the weak ones miss six of seven broken versions. They'd be happy if members paid the wrong price.

This is called **mutation testing**, and there are tools for most languages (`mutmut` for Python, PIT for Java, Stryker for JavaScript). By hand it takes a minute: change a `>` to `>=` and run the tests.

## What to look for when you read

Generated code looks tidy, so your usual warning signs are missing. A few changes deserve a second look every time, and a small script can point at them.

@code coding/diff.py#look diff.py: four things that should make you stop

@run coding/diff.py

- **A test was changed to make it pass.** Sometimes that's right. Ask why.
- **An error is swallowed.** `except: return 0` turns a loud problem into a quiet wrong number.
- **A new package.** Models sometimes invent package names, and attackers register names that models like to invent. Check that it exists, who's behind it, and whether you need it.
- **A safety setting is off**, "just to get it working".

Two more that no script finds: is it solving the *right* problem? And is there already a function in your project that does this? Tools like to write a new one.

### Give it limits

A coding agent runs commands on your computer and reads other people's text: issues, packages, web pages. Everything from the security part applies. Let it work in a separate copy or container. Keep production keys out of reach. Allow harmless commands, and let it ask about the rest.

And know your company's rules about which code may be sent to which provider, before you paste.

## Does it make you faster?

Less clear than you'd think, and worth knowing before you promise your manager something.

In a careful experiment from 2025, 16 experienced developers worked on projects they knew well. With AI tools they took about **19% longer**. They *believed* they'd been 20% faster. The same group repeated the study with newer tools. In early 2026 they said developers are probably faster now, but that their new numbers weren't reliable enough to say by how much, partly because people no longer wanted to do tasks without AI.

Take two things from it. The feeling of speed isn't a measurement. And it depends on the work: a new small tool in a language you don't know is a different thing from a delicate change in code you've known for ten years.

Measure your own: how long until the change is *merged and stays merged*, not how long until code appears.

## Keep learning

There's a second question, and it matters more for your career. In a study published in 2026, 52 developers, mostly juniors, learned a library that was new to them. Half could use an AI assistant. Afterwards everyone took a test without it. The AI group scored **50%** on average, the others **67%**, and the largest gap was in finding bugs.

But it depended on *how* they used it. Those who handed over everything did badly. Those who asked for explanations, asked follow-up questions, or wrote the code themselves and used AI for concepts did well.

So decide which kind of work you're doing:

| When you want it **done** | When you want to **learn** |
|---|---|
| let it write, you check | you write, it reviews |
| ask for a plan | make your own plan, then compare |
| "fix this" | "what am I missing? Don't give me the code" |
| read the change | close it, and rebuild it from memory |

Finding bugs is the skill you need most when a machine writes the code. So practise it: before you paste the error message, take five minutes and guess the cause.

## Interview questions

??? How do you use AI coding tools without lowering quality?
Clear goal and examples first, a plan before code, small changes, and tests that I've checked can fail. I read every change as if a colleague wrote it, watch for altered tests, swallowed errors and new packages, and I stay responsible for what I merge.

??? A candidate's code came from an AI and passes all tests. How do you judge it?
By whether they can explain it, change it and say where it would break. I'd ask for a small change in requirements and watch. I'd also break the code on purpose to see whether the tests notice.

??? What do you put into a project's instruction file for agents?
What can't be read from the code: commands for build and tests, firm rules, places not to touch, and decisions with their reasons. Short, kept in version control, and updated when the agent makes the same mistake twice.

??? Coverage is 100% and a bug still got through. How?
Coverage says that lines were run, not that results were checked. Tests without real checks give full coverage. Mutation testing shows it: break the code and see which breaks go unnoticed.

??? What are the security risks of coding agents?
They run commands and read untrusted text, so hidden instructions in an issue or package can lead to real actions. Also invented package names, secrets in context, and weakened settings. I'd use a sandbox, few rights, approval for risky commands, and dependency checks.

??? Do AI tools make developers faster?
It depends on the task and the person, and people judge it badly themselves. A 2025 trial with experienced developers on familiar projects found a slowdown, while they felt faster. Later data suggests improvement, with uncertain size. I'd measure time to merged and stable work in our own team.

## Exercises

??? 1. Fix version three in `vague.py` so that zero people gives a clear error. Then ask a tool to do the same and compare.
`if n < 1: raise ValueError("need at least one person")`. Did the tool also think of negative totals? Did it say so?

??? 2. In `mutants.py`, add one line to the weak tests that catches the most broken versions.
`assert price(1000, True, True) == 850` catches the changes to the discount, the coupon and the member check in one go. An exact expected value is worth ten "is not None".

??? 3. Take a test file from your own project. Break the code in five places by hand. How many does it notice?
Three out of five is common. The two it missed tell you exactly which tests to write.

??? 4. Pick one feature. Build it yourself first, without AI. Then ask a tool to review it, without giving you code.
This is the slowest way to finish the feature and the fastest way to become someone who can judge the tool's work.

## In short

- The tool will choose for you and not mention it. Examples take the choice back.
- Plan, small pieces, a way to check, read everything, commit often.
- Green tests prove little until you've seen them fail.
- Watch for changed tests, swallowed errors, new packages and switched-off safety.
- Feeling faster isn't being faster. Measure merged work.
- Decide whether you want it done or want to learn, and work accordingly.

@files coding/vague.py coding/mutants.py coding/diff.py

### Learn it another way

- Cal Rueb, Anthropic, [Claude Code best practices](https://www.youtube.com/watch?v=gv0WHhKelSE) (video): a talk from May 2025. The habits last longer than the commands.
- Anthropic, [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices): most of it applies to any coding agent
- METR, [Early-2025 AI and experienced developers](https://arxiv.org/abs/2507.09089) and the [2026 update](https://metr.org/blog/2026-02-24-uplift-update/)
- InfoQ, [AI assistance and skill formation](https://infoq.com/news/2026/02/ai-coding-skill-formation/): a summary of the learning study
