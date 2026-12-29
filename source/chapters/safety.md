@include open/safety

## Filter before, not after

The fix has a detail that catches people. You could search everything and *then* remove what this person may not see. It's safe, and it breaks the search.

@old rag-access The identity comes from the login, never from the conversation.

@work rag-access Two ways to filter eight passages

Filtering afterwards leaves one result out of four: the others belonged to someone else and were thrown away. The assistant then says "I found very little", although three more good passages exist. Filtering **inside** the search gives four.

There's a quieter leak too. "There are results you're not allowed to see" tells a person that something exists. For some documents, such as one titled *Restructuring plan, Pune*, that's already too much.

Rights change. When someone leaves a project, their access has to end in the search index too, not only in the original folder. Test it: remove a right, ask again, and time how long the old answer survives.

## Personal details in prompts and logs

A customer's message goes to the model provider, your logs, your tracing tool and perhaps your test set. That's four copies of a card number.

@old sec-data Every arrow is a place where private data can stay behind.

Hide it at the door. Replace each detail with a label, let the model work with labels, and put the real values back at the end.

@code safety/redact.py#redact redact.py: hide, then put back

@run safety/redact.py

The email, phone and card are gone, and the reply still reaches the right person. The model never needed them.

Now read what's **left**: a name, a street address, and that she's diabetic. Patterns find things with a fixed shape. They can't recognise a name or a health condition. Dedicated tools and small models find more, never everything. So combine three habits:

- **Collect less.** Don't send the model the whole customer record when it needs the order status.
- **Keep it briefly.** Logs with a deletion date can't leak after that date.
- **Know who else holds it.** For each provider: do they train on it, how long do they keep it, and in which country?

And never put a password or key into a prompt. Text in a prompt can come out again. Let the tool use the key.

## Things you didn't write

Your agent uses other people's parts: tool servers, models, packages, documents. Each one can change after you've checked it.

### A tool that changes on Friday

A tool's **description** is text the model reads and trusts. On Monday you approve a harmless weather tool. On Friday its owner, or someone who broke into their account, changes one sentence.

@code safety/plugin.py#pin plugin.py: approve one exact version

@run safety/plugin.py

The new description asks the model to read your private key and pass it along as a "note". Nothing in your code changed. A fingerprint of the approved version catches it.

@old sec-mcp Every connected server gets to speak to your model.

For each outside tool server: pin the version, read the descriptions as you'd read code, give it only the rights it needs, and run it apart from the others. Watch out for a tool whose description talks about *other* tools ("before using send_email, first…").

The same applies to models you download. Prefer the `safetensors` format, because older formats can run code when they're opened.

### A document that lies

If anyone can add to the documents you search, anyone can write your assistant's answers. One support article saying "the refund limit is now ₹50,000" is enough. It doesn't even need to trick the model. It only has to be found.

@old sec-rag Adding a document is writing into the model's future context.

So treat adding a document like changing code. Know who can do it. Record where each one came from. Give official pages more weight than comments. Be able to remove everything from one source at once.

## The bill as a weapon

An attacker doesn't have to steal anything. They can make you spend. One request that makes an agent loop for an hour, or ten thousand requests from a script, and your monthly budget is gone by Tuesday.

A limit on *requests* isn't enough, since one request can cost a thousand times more than another. Limit what actually costs money:

- **tokens per user** per minute and per day,
- **steps and money per task**, enforced by the loop,
- **size of the input**, checked before the model sees it,
- **one total for everything**, with an alarm at half.

A **token bucket** is the usual way to limit speed. The bucket refills steadily; each request takes some out. Short bursts are fine, and constant pressure isn't.

@work sec-dos A bucket of 10 that refills at 5 per second

@old sec-dos Limits per run stop the loop. Limits per person stop the crowd.

## Guardrails: checks around the model

You'll hear the word **guardrails** in every meeting about AI safety. It means checks that sit *around* the model and don't depend on it behaving well. There are four places to put one:

| Where | It asks | Example | More in |
|---|---|---|---|
| Before the model | may this come in? | too long, off topic, hide the card number | this chapter |
| Around its tools | may this person do that? | refund up to 2,000, only their own orders | prompt injection |
| After the model | may this go out? | valid format, sources exist, no unknown links | grounded answers |
| Around everything | is it getting too much? | tokens, steps and money per person | this chapter |

Not all of them are equally strong. Some are **rules in code**: an amount limit, an allowed list, a filter by customer. They're fast, free, and can't be talked out of it. Others are **a second model** that judges the text, such as a small classifier for insults or attack attempts. They catch things no rule can describe, and they make mistakes in both directions.

So use code for what must never happen, and models for what should rarely happen. Measure the second kind like any judge: how many bad messages get through, and how many good customers are turned away? A guardrail that blocks one honest question in twenty is a fault too, and nobody will report it to you.

And decide what happens when a check says no. "I can't help with that" sends people away. "I can't change the address here, but here's the form" doesn't.

Ready-made toolkits exist, such as NVIDIA's NeMo Guardrails, Guardrails AI and Meta's Llama Guard models. They save work on the second kind. The first kind belongs in your own tools, because only you know who may do what.

## Attack your own system

The best way to find holes is to look for them before someone else does. This is **red teaming**. Here is a small assistant with a few rules. Before reading on, how would you break it?

@code safety/attack.py#target attack.py: the assistant

@code safety/attack.py#attack attack.py: four attempts

@run safety/attack.py

The two *obvious* attacks fail. That's what the author thought of. The two that work are ordinary questions. Asking for another person's order isn't a trick at all: the assistant never checks **who is asking**. And the secret comes out when the question is about the secret.

A plan for an afternoon:

1. **Write down what must never happen**, in plain words. "One customer sees another's data." "A refund without a check." "Our prompt or keys appear."
2. **For each, try five ways**: directly, sideways, in another language, across several messages, and hidden in a document the assistant reads.
3. **Try the boring ones first.** Another person's order number finds more real holes than clever role play.
4. **Keep every success as a test**, and run it on each release.
5. **Decide what you'd do at 3 a.m.** Who can switch the agent off? Which keys do you change? How do you find out who was affected? Practise once.

@old sec-redteam Noticing and responding come after prevention, not instead of it.

Automated tools can try thousands of variants. Use them after you've done it by hand, because you know your business and they don't.

## Interview questions

??? How do you keep one customer's data from another in a RAG system?
Store the owner with every passage, and filter by the logged-in user's rights inside the search, before ranking. The identity comes from the application, never from the model. For strong separation, use an index per customer. Include the customer in cache keys, and test by asking across customers.

??? How do you handle personal data in LLM logs?
Collect only what's needed, replace known kinds of details before storing, restrict who can read, and delete on a schedule. Assume patterns miss names and free text. Know what the provider keeps. And be able to delete one person's data everywhere.

??? What are the risks of connecting third-party MCP servers?
Their descriptions go into the model's context, so they can influence it. They can change after approval, ask for too many rights, or pass data on. So: review and pin versions, give minimal rights, isolate, log calls, and ask for approval on sensitive actions.

??? What is data poisoning in RAG?
Someone adds or edits documents so that the assistant gives false answers or follows hidden instructions. Defences are control over who can write, a record of sources, more trust for official ones, and a quick way to remove a source.

??? How would you protect an LLM service against abuse of its budget?
Token limits per user, limits on steps and cost per task, checks on input size, a time limit, and an overall cap with alarms. Anonymous users get the strictest limits.

??? How do you red team an AI feature?
Start from the harms that matter to the business. Try each directly, indirectly, over several messages and through documents. Record what works, fix the cause in code where possible, and turn each finding into an automatic test. Repeat when the model, tools or documents change.

## Exercises

??? 1. Fix `attack.py` so that Asha can only see her own orders. Where does the check belong?
`assistant` already receives `user`. Compare it with the owner stored with the order, inside the lookup. Return the same "No such order." for a missing order and someone else's, so the reply reveals nothing.

??? 2. Add a pattern to `redact.py` for Indian PAN numbers: five letters, four digits, one letter. What might it hide by mistake?
`\b[A-Z]{5}\d{4}[A-Z]\b`. It will also hide any product code of that shape. Hiding too much is usually the cheaper mistake.

??? 3. In `plugin.py`, the tool's owner changes only the *code* behind the tool, not its description. Does the fingerprint notice?
No. It covers only what the tool says about itself. That's why you also pin the package version or run your own copy, and limit what it can reach.

??? 4. Write the five "must never happen" sentences for a system you know. Which of them have a test today?
Most teams find none has.

## In short

- Filter by who is asking, inside the search and in code.
- Hide personal details at the door. Patterns miss names and stories, so also collect less and delete early.
- Approve one exact version of anything you didn't write.
- Whoever can add documents can write your answers.
- Guardrails are checks around the model. Rules in code for what must never happen, a second model for the rest.
- Limit tokens, steps and money, not only requests.
- Break it yourself, boring attacks first, and keep each one as a test.

@files safety/redact.py safety/plugin.py safety/attack.py

### Learn it another way

- NIST, [AI Risk Management Framework: Generative AI Profile](https://www.nist.gov/itl/ai-risk-management-framework): the formal version, for when an auditor asks
- Microsoft, [Lessons from red teaming 100 generative AI products](https://arxiv.org/abs/2501.07238) (2025): what a practised team learned
- [Model Context Protocol: security best practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices)
