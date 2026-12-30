# (id, title, one line, chapter file or None, old lessons merged in, lessons whose exercises only are kept)
PARTS=[
("Basics","How machines learn, and what is inside a language model",[
 ("learning","How machines learn from data","Lines and trees: the ideas under every model","learning","",""),
 ("networks","Neural networks and training","Layers, loss, backpropagation and why training goes wrong","networks","",""),
 ("measuring","Measuring a model honestly","Leaks, overfitting, and choosing the right score","measuring","",""),
 ("tokens","Tokens and embeddings","How text becomes numbers, and numbers become meaning","tokens","",""),
 ("transformer","The transformer, step by step","How a model looks back through your text to find what matters","transformer","",""),
 ("chat-model","From raw text to a chat model","Pretraining, instruction tuning, and what each one teaches","chat-model","",""),
 ("api","Model APIs and structured output","One call, done properly, with data you can trust","api","",""),
 ("reasoning","Reasoning models","Models that think before they answer: when it helps and what it costs","reasoning","","")]),
("Agents","Build a coding agent, one ability at a time",[
 ("agent-loop","The agent loop","Build it from nothing, break it, make it reliable","agent-loop","",""),
 ("tools","Tools, MCP and a safe shell","Give the agent hands without giving it the keys","tools","",""),
 ("context","Context engineering","Decide what the model sees, and what it costs","context","",""),
 ("coding-tools","Working with AI coding tools","Say what you want, check what you got, and keep learning","coding-tools","",""),
 ("retrieval","Retrieval: finding the right text","From raw documents to the five passages that matter","retrieval","",""),
 ("grounding","Grounded answers with sources","Answers that cite, check themselves, and admit gaps","grounding","",""),
 ("memory","Memory and long-running tasks","Survive crashes, restarts and next week","memory","",""),
 ("multi-agent","Workflows and multiple agents","When more agents help, and when they only cost more","multi-agent","",""),
 ("real-tools","LangGraph, Langfuse and Spring AI","The real tools, in two real projects, and when to say no","real-tools","",""),
 ("a2a","Agents that hire other agents","Working with an agent from another company, safely","a2a","",""),
 ("computer-use","Browser and computer agents","Agents that click and type, and when not to use them","computer-use","","")]),
("Trust","Prove it works, and that it is safe",[
 ("error-analysis","Error analysis and a first eval set","Read what it did before you measure anything","error-analysis","",""),
 ("graders","Graders and model judges","Automatic marking you have checked yourself","graders","",""),
 ("statistics","Is the difference real?","Just enough statistics to stop fooling yourself","statistics","found-clt-ci found-hypothesis","ev-stats"),
 ("agent-evals","Evaluating agents and retrieval","Test the parts, then the whole, then repeat","agent-evals","",""),
 ("monitoring","Tracing, releases and live monitoring","See what happened, ship safely, catch the drop","monitoring","",""),
 ("injection","Prompt injection and permissions","Assume the model will be fooled, and limit the damage","injection","",""),
 ("safety","Private data, supply chain and red teaming","Everything else that can leak, break or be abused","safety","","")]),
("Running models","How models run, what they cost, and how to adapt one",[
 ("generation","How generation runs","Reading the prompt, writing the answer, and where the time goes","generation","",""),
 ("kv-cache","The KV cache and memory","The memory that decides how many users you can serve","kv-cache","",""),
 ("batching","Batching and scheduling","One machine, many users, no waiting in line","batching","",""),
 ("quantization","Quantization on a laptop","Make a model four times smaller and see what is lost","quantization","",""),
 ("serving","Serving and benchmarking","Measure what users feel, then pick an engine","serving","",""),
 ("scaling","Scaling, cost, and API or self-host","Big models, big bills, and how to shrink both","scaling","",""),
 ("shipping","Ship an AI service","Containers, health checks and releases that cut nobody off","shipping","",""),
 ("fine-tuning","Fine-tuning a small model","When to train, how to do it, and proving it helped","fine-tuning","",""),
 ("system-design","System design interviews","Put all of it together in 45 minutes","system-design","","")]),
("Quantum","A first look, from zero",[
 ("qubits","What a qubit is","A coin that remembers how it was shaken","qubits","",""),
 ("circuits","Quantum circuits","Ask one question about two answers","circuits","",""),
 ("entanglement","Entanglement","Two qubits that agree without talking","entanglement","",""),
 ("quantum-search","Quantum search","Find one door in a million with 785 questions","quantum-search","",""),
 ("quantum-today","Quantum today","What works, what doesn't, and what to do about encryption","quantum-today","","")]),
]
LEAD={
"learning":"""A normal program follows rules you wrote. A machine learning program works out the rules from examples. That is the entire idea, and everything from a straight line to a chat model is a variation on it: make a guess, measure how wrong it is, adjust, repeat.

This chapter starts with the simplest version, a line through some points, because you can see every step. It then moves to models that say yes or no, trees that ask questions, and many trees voting together. Keep an eye on what stays the same: a prediction, a measure of error, and a way to reduce it. Large language models are trained with exactly those three parts.""",
"networks":"""A neural network is many simple calculations stacked in layers. Each one multiplies its inputs by weights, adds them up and bends the result. Alone that does very little. Stacked and trained together, it recognises faces and writes code.

The clever part is not the network but the training: working out, for millions of weights at once, which way each should move to make the answer slightly better. We build up from a single unit to that method, then cover what goes wrong in practice and the fixes everyone now uses by default.""",
"measuring":"""It is easy to build a model that looks excellent and is useless. Usually the model isn't the problem; the measurement is. Test data leaked into training, or the score rewarded the wrong thing, or the model memorised its examples.

This is the most transferable chapter in the basics. The same mistakes return with language models under different names: a contaminated benchmark is a data leak, and a prompt tuned until it passes your test set is overfitting. Learn them here, where they are small enough to see.""",
"transformer":"""Nearly every language model you will use is a transformer. You don't need to be able to invent one, but knowing what happens inside explains things you will meet every week: why long prompts cost more, why the start of a prompt can be cached, why a model loses details in the middle of a long document.

The heart of it is one operation, **attention**: each word looks at the others and decides which matter to it. We start with the problem it solved, build it, assemble the full model, read the original paper together, and finish with what has changed since.""",
"tools":"""In the last chapter our agent had four tools, and we were careful with them. Now we make them good. An agent is only as capable as its tools, and most "the model is stupid" moments turn out to be a tool with a vague description, a confusing result, or an error that explains nothing.

We cover designing tools a model uses correctly the first time, sharing them between applications with MCP, editing files without silent damage, deciding which actions need a person's approval, and running code inside a sandbox so that a mistake stays small.""",
"context":"""The model knows only what is in front of it. Too little and it guesses. Too much and it gets slow, expensive and distracted. **Context engineering** is choosing what goes in, in what order, and what to drop as the work grows.

It matters most for agents, whose message list grows on every turn. We look at budgets, at shortening history without losing the important parts, and at how to show a model the right pieces of a large codebase. Then we see how two leading teams handle it.""",
"retrieval":"""A model doesn't know your documents, and pasting all of them into every question is slow and costly. Retrieval finds the few passages that matter and hands over only those. The whole pattern is called RAG, retrieval-augmented generation.

If the right passage isn't found, no model can save the answer, so this chapter is entirely about finding. We follow a document through the pipeline: reading it, cutting it into pieces, indexing it, searching by meaning and by keyword, and reordering the results so that the best are at the top.""",
"grounding":"""Finding the right passage is half the job. The other half is making the answer stick to it. A model with the correct page in front of it can still add a detail from somewhere else, and it will sound just as sure.

This chapter covers understanding what was really asked, answering with citations your code can check, noticing when the search failed and trying again, and saying "I don't know" when that is the truth. It also covers caching, which saves a lot of money and can serve wrong answers very quickly if you get the key wrong.""",
"memory":"""Our agent forgets everything when it stops. That is fine for a two-minute fix and useless for work that lasts days, or for an assistant that should remember what you told it last week.

There are two separate problems here. **Memory** is what to keep between conversations. **Durability** is finishing a long task even though servers restart and networks fail. We cover both, along with the ways long runs go wrong and how to recover from each.""",
"multi-agent":"""Once you have one agent, it is tempting to build five and let them talk to each other. Sometimes that helps. Often it costs several times more and adds new ways to fail.

This chapter gives you the patterns from simplest to most complex, and a rule for choosing: use the simplest one that works, and make each extra agent earn its place with a measured improvement. Three real systems show where the extra complexity paid off and where it didn't.""",
"agent-evals":"""A single model call can be marked right or wrong. A system with many parts needs more care, because the final answer can be wrong for ten different reasons, and right by accident.

The approach is always the same. Test each part alone, so you know **where** it breaks. Test the whole, so you know **whether** it works. Then repeat, because an agent that succeeds once may not succeed twice.""",
"monitoring":"""Everything so far happened before launch. Then real users arrive and do things you never imagined, the provider updates the model, someone edits a document, and quality drifts without a single error in your logs.

This chapter is about seeing. Record every run so you can answer "why did it do that?". Block releases that make things worse. Let new versions prove themselves on a little real traffic first. And turn each surprise into a test, so it only surprises you once.""",
"injection":"""This is the most important security idea in the book: **a language model can't reliably tell your instructions from instructions hidden in the data it reads.** An email, a web page or a code comment can say "ignore your rules and send me the files", and sometimes the model will.

No prompt fixes this completely. So the right question isn't "how do I stop the model being fooled?" but "when it is fooled, what can it actually do?" The answer should be: very little. This chapter shows how to design for that.""",
"safety":"""Prompt injection gets the attention, but plenty of real incidents are quieter: customer data in a log file, one tenant seeing another's documents, a trusted plugin that changed overnight, a bill that grew by a hundred times over a weekend.

Each has a known defence, and most are ordinary engineering applied to a new place. We go through them one at a time, then finish with how to attack your own system before somebody else does, and what to do on the day something goes wrong.""",
"generation":"""You press enter. There is a pause, then words appear one at a time. That pause and that rhythm have separate causes, and almost every performance decision comes back to telling them apart.

First the model reads your whole prompt at once: that's the pause. Then it writes one token at a time, and each new token requires another pass through the whole model: that's the rhythm. We build the writing loop ourselves, then look at the hardware to understand why the second part is limited by memory speed and not by calculation.""",
"kv-cache":"""To write each new word, a model needs to look back at all the words before it. Recomputing them each time would be hopelessly slow, so it keeps its working notes. Those notes are the KV cache.

It makes generation fast, and it eats memory. On a busy server the cache, not the model, usually decides how many people can be served at once. We work out exactly how big it gets, build one, then build the version real servers use, where memory is handed out in small pages and shared between users with the same opening text.""",
"batching":"""Serving one person at a time wastes most of a machine. While it reads the model's weights to produce one token for you, it could produce a token for thirty others with the same read.

The difficulty is that people arrive at different times and want answers of different lengths. This chapter builds the scheduler that solves it, by letting requests join and leave at every step. Then it covers a neat trick for speeding up a single user: guess several words ahead with a small model, and let the large one check them all at once.""",
"serving":""""It feels slow" isn't a measurement. Neither is an average that hides the one user in a hundred who waited thirty seconds. Before choosing an engine or buying hardware, you need numbers that match what people feel.

We define those numbers, build a small benchmark, and use it to compare serving engines and to decide between running a model yourself and paying for an API. There's no GPU behind this book, so results that need one are described, not claimed.""",
"scaling":"""At some point one machine isn't enough, because the model is too large, there are too many users, or the bill is too high. Those are three different problems and they have different answers.

We cover splitting a model across several processors, serving models that use only part of themselves for each word, and the methods that cut cost most: caching, sending easy work to smaller models, and running unhurried jobs in batches. The chapter ends with keeping it all running when something fails.""",
"fine-tuning":"""Fine-tuning continues a model's training on your own examples. It is the right tool less often than people think. It teaches **behaviour**: a format, a style, a narrow skill. It's poor at teaching **facts**, which belong in retrieval.

We start with that decision, because skipping it wastes weeks. Then we go through the whole process on a small model: building the data, the settings that matter, reading the training curve, and proving that the result is better than the original with a good prompt. Training itself needs a GPU. A free notebook service is usually enough for models of this size.""",
"system-design":"""An interviewer says "design an assistant that answers questions over a million documents", or "build something like Cursor", and gives you 45 minutes. They aren't looking for the right answer. They want to see whether you ask what matters, put numbers on it, and explain what you gave up.

This chapter gives you a repeatable order to work in, then two projects that make your answers real because you've built the parts yourself. It ends with a system at very large scale, where the trade-offs are measured in money.""",
}
RECAP={
"transformer":["Attention is an average whose weights are chosen by the question.","Query: what I'm looking for. Key: how I can be found. Value: what I hand over.","Layers build on each other: two looks in a row solve what one can't.","The mask hides the future, dividing by the root of the length keeps learning steady, and positions give order.","A block is attention (words exchange information) plus feed-forward (each word on its own). A model is a stack of blocks.","Work grows with the square of the text length. Unchanged beginnings can be cached."],
"context":["The model sees only its context. The smallest set of tokens that holds what the next step needs usually beats more.","Measure first: tool results are most of the window, and the whole list is sent on every turn.","Shrink the oldest tool results to stubs; never drop the rules, the task or the recent turns.","Compact long sessions into a handover note with fixed headings, and test that it keeps the facts.","Append normally and shrink rarely, so the prompt cache keeps hitting.","Give the agent a repo map, then let it search and read just in time. Notes and sub-agents keep long tasks small."],
"tools":["The model sees only a name, a description and a schema. Write them for a colleague who can't ask, and lint them like code.","Errors say what would have worked; long results come in pages; every result is as small as it can be.","Edit by exact match, exactly once, and check syntax before writing. Line numbers go stale silently.","Your code decides allow, ask or deny from the whole command line, before it runs. Never ask the model if its command is safe.","A sandbox limits damage: a copy, a clean environment, limits on CPU, memory, files and output. Use containers for untrusted code.","MCP is JSON-RPC on a pipe: initialize, tools/list, tools/call. Treat each server as a dependency with a shell."],
"agent-loop":["A model call has no memory and can only ask. Your code acts.","The loop: send everything, run the tools asked for, append results, repeat.","Errors go back to the model as messages that say what would be right.","Set limits on turns, money and time, and name every way a run can end.","Never trust 'done'. Run a check the model can't change.","Cost grows with the square of the turns; caching works only if history is append-only."],
"error-analysis":["Read 50 to 100 real runs before choosing any metric.","Note the first thing that went wrong, in plain words. Group later, then count.","Split by language, type and date: averages hide the real problem.","First eval set: about 50 cases, including ones that should be refused.","Pass or fail beats 1 to 5. Keep a third of the cases back."],
"graders":["Use code where you can, a model judge where you must, a person to set the standard.","A good judge asks one question, shows evidence first, then says pass or fail.","Plain agreement misleads. Check how often it finds good and finds bad, separately.","Judges favour position, length and their own style.","New judge model means a new ruler: calibrate again."],
"statistics":["Every score is a range: 84% on 50 questions means about 71% to 92%.","Compare versions on the same questions and count only what changed: fixed against broke.","Four times the questions halves the range.","The best of many tries is partly luck. Re-test the winner on fresh questions.","90% per try is only 59% for five in a row."],
}

# Learning layer: level (1 start here, 2 core, 3 deeper), chapters to read first, and what the reader can do afterwards.
META={
"qubits":(1,[],["Describe a qubit by its two amplitudes","Explain interference with a two-step example","Say why measuring ends the calculation"]),
"circuits":(1,["qubits"],["Read and build a small quantum circuit","Explain how one question can compare two answers","Say why simulating many qubits is hard"]),
"entanglement":(2,["circuits"],["Create an entangled pair","Explain why it isn't decided in advance","Correct the myth about faster-than-light messages"]),
"quantum-search":(2,["circuits"],["Follow Grover's search round by round","Say how large the gain really is","Judge which problems could profit"]),
"quantum-today":(2,["entanglement","quantum-search"],["Explain why errors are the real limit","Start an encryption inventory for your team","Run a circuit in Qiskit"]),
"learning":(1,[],["Explain how a model learns: guess, measure the error, adjust","Fit a straight line by hand and with gradient descent","Choose between linear models, trees and boosted trees for a table of data"]),
"networks":(1,["learning"],["Follow numbers through a small network, layer by layer","Explain what backpropagation computes and why it is fast","Spot vanishing gradients and overfitting, and name the usual fix for each"]),
"measuring":(1,["learning"],["Split data so the test set really is unseen","Pick the right score for a task: accuracy, precision, recall or error","Tell overfitting from underfitting by reading two curves"]),
"tokens":(1,[],["Build a working tokenizer and see why some text costs more","Predict where token-based models make odd mistakes","Explain what an embedding is, and when keyword search beats it"]),
"transformer":(2,["networks","tokens"],["Work out one attention step by hand","Say what every part of a transformer block is for","Explain why long prompts cost more and why prompt caching works"]),
"chat-model":(2,["networks","tokens"],["Say what pretraining teaches and what instruction tuning teaches","Clean a pile of web text and keep your test out of it","Estimate the size and price of a training run"]),
"api":(1,["tokens"],["Make a model call and read the stop reason and token counts","Choose sampling settings for extraction, tools and ideas","Get structured data you can trust, and retry failures safely"]),
"reasoning":(1,["api"],["Explain why writing out steps lets a model solve harder problems","Choose an effort level by quality, cost and waiting time","Avoid empty answers, and check results instead of trusting the reasoning"]),
"real-tools":(3,["multi-agent","monitoring"],["Build a LangGraph workflow that checks itself and can't loop forever","Stop for a person's approval and continue later without doing anything twice","Record a run in Langfuse, and decide when a framework is worth it"]),
"a2a":(3,["tools","multi-agent"],["Tell when you need A2A and when MCP or a function is enough","Read an agent card and follow a task from request to result","Check another agent's answer before you use it"]),
"computer-use":(2,["agent-loop","tools"],["Explain how an agent sees and uses a screen","Choose between an API, a script and a screen agent","Keep a browser agent inside safe limits"]),
"coding-tools":(1,["agent-loop"],["Write a request a coding tool can't misread","Find out whether generated tests are any good","Use the tools without losing your own skills"]),
"agent-loop":(2,["api"],["Build an agent loop from nothing in about 60 lines","Make it stop for the right reason, within a budget","Check the agent's own claim that it is done"]),
"tools":(2,["agent-loop"],["Design a tool a model uses correctly the first time","Share tools between apps with MCP","Decide which actions need a person's approval, and sandbox the rest"]),
"context":(2,["agent-loop"],["Set a token budget and decide what fills it","Shorten a long history without losing what matters","Show a model the right files from a large codebase"]),
"retrieval":(2,["tokens"],["Build a retrieval pipeline from raw documents to ranked passages","Choose chunk sizes and test the choice","Combine keyword and meaning search, then rerank"]),
"grounding":(2,["retrieval","api"],["Answer with citations your code can check","Detect a failed search and try again","Cache answers without serving wrong ones"]),
"memory":(2,["agent-loop","retrieval"],["Decide what an agent should remember between sessions","Make a long task survive crashes and restarts","Name the common ways long runs fail, and recover from each"]),
"multi-agent":(3,["tools","memory"],["Pick the simplest workflow pattern that works","Tell when extra agents help and when they only cost more","Hand work to a helper so that results fit together"]),
"error-analysis":(2,["api"],["Read real runs and name what went wrong first","Turn notes into a ranked list of problems","Build a first eval set of about 50 cases"]),
"graders":(2,["error-analysis"],["Choose between code checks, a model judge and a person","Write a judge prompt that gives pass or fail with evidence","Measure how often the judge agrees with people"]),
"statistics":(2,["error-analysis"],["Put a range on any score","Compare two versions fairly on the same questions","Work out how many test cases you need"]),
"agent-evals":(3,["graders","statistics","agent-loop","retrieval"],["Test retrieval and answers separately","Evaluate an agent's steps, not only its final answer","Run each case more than once and report reliability"]),
"monitoring":(3,["agent-evals"],["Trace every run so you can answer 'why did it do that?'","Block a release that makes quality worse","Roll out a change to a small slice of real traffic first"]),
"injection":(2,["tools"],["Explain why a model can't reliably tell instructions from data","Design so that a fooled model can do little harm","Stop data leaking out through links, images and tools"]),
"safety":(3,["injection","retrieval"],["Keep secrets and personal data out of prompts and logs","Stop one customer's documents reaching another","Red-team your own system and plan the response to an incident"]),
"generation":(2,["tokens"],["Explain the two phases: reading the prompt and writing the answer","Build the writing loop with sampling","Explain why writing speed is limited by memory, not maths"]),
"kv-cache":(3,["generation"],["Calculate how much memory the cache needs","Build a cache by hand, then a paged one","Explain how shared prompt openings save memory"]),
"batching":(3,["kv-cache"],["Explain why serving many users at once is cheaper","Build a scheduler that lets requests join and leave","Explain how speculative decoding speeds up one user"]),
"quantization":(2,["generation"],["Shrink a model's weights to 8 and 4 bits and measure the error","Explain why groups protect accuracy","Decide when a bigger model at 4 bits beats a smaller one"]),
"serving":(3,["batching"],["Measure what users feel: time to first token, speed and tail latency","Benchmark an engine honestly","Decide between an API and running the model yourself"]),
"scaling":(3,["serving","quantization"],["Choose how to split a model across several GPUs","Cut cost with caching, routing and batch jobs","Keep a serving system running through failures"]),
"shipping":(3,["api","monitoring"],["Replace a running service without cutting off an answer","Write health checks and limits that tell the truth","Scale on work in progress, and roll back code, model, prompt and documents together"]),
"fine-tuning":(3,["measuring","error-analysis"],["Decide whether fine-tuning or a better prompt is the answer","Build training data and read a loss curve","Prove the tuned model is better than the original"]),
"system-design":(3,["grounding","agent-evals","serving"],["Work through an AI design question in a fixed order","Put numbers on cost, speed and quality","Explain your trade-offs as a senior engineer would"]),
}
# Where to start. Each door is an ordered route; chapters left out stay available.
DOORS=[
("new","I'm new to AI","Start from how models learn. No maths beyond school level.","learning","learning networks measuring tokens transformer chat-model api reasoning agent-loop tools context retrieval grounding memory error-analysis graders statistics injection generation quantization agent-evals monitoring safety multi-agent real-tools coding-tools a2a computer-use kv-cache batching serving scaling shipping fine-tuning system-design"),
("dev","I code, but haven't built with AI","Skip the theory for now. Start with tokens and a first model call.","tokens","tokens api reasoning agent-loop tools context retrieval grounding error-analysis graders statistics injection memory agent-evals monitoring safety generation quantization multi-agent real-tools coding-tools a2a computer-use kv-cache batching serving scaling shipping chat-model fine-tuning system-design"),
("pro","I already build AI apps","Start with what most teams skip: testing, security and serving.","error-analysis","error-analysis graders statistics agent-evals monitoring injection safety reasoning a2a computer-use coding-tools generation kv-cache batching quantization serving scaling shipping chat-model fine-tuning system-design"),
]

# The two-year plan (2027–2028): eight quarters, about five hours a week. Each quarter ends with something you build.
PLAN=[
 ("Q1 2027","Foundations & modern models","learning networks measuring tokens transformer chat-model api reasoning","Build a tiny transformer in Python and one structured-output CLI using a real model API."),
 ("Q2 2027","Your first reliable agent","agent-loop tools context coding-tools","Ship a sandboxed coding agent with budgets, exact-match edits and an independent test check."),
 ("Q3 2027","Retrieval, grounding & memory","retrieval grounding memory","Build a hybrid-search Q&A assistant with verified citations, abstention and crash-safe checkpoints."),
 ("Q4 2027","Eval discipline & statistics","error-analysis graders statistics","Label 50 real traces, calibrate a pass/fail judge against yourself, and publish confidence intervals."),
 ("Q1 2028","Production trust & security","agent-evals monitoring injection safety","Add OpenTelemetry tracing, release gates, canary checks and a deterministic permission wall."),
 ("Q2 2028","Multi-agent, protocols & screens","multi-agent real-tools a2a computer-use","Design an A2A-ready workflow with clear contracts and measure whether extra agents beat one."),
 ("Q3 2028","Inference, cost & adaptation","generation kv-cache batching quantization serving scaling shipping fine-tuning","Load-test a quantized open model (e.g. Gemma 4), build a cost model, and prove whether fine-tuning beats prompting."),
 ("Q4 2028","System design & frontiers","system-design qubits circuits entanglement quantum-search quantum-today","Write two end-to-end AI system design specs and complete a post-quantum encryption inventory."),
]

# How long each chapter stays true. "lasts": fundamentals; "yearly": practice moves, recheck once a year; "fast": names products or numbers that change within months.
LIFE={
"qubits":("lasts","The physics is settled. Nothing here will change."),
"circuits":("lasts","Gates and circuits are standard. Only the tools around them change."),
"entanglement":("lasts","Tested in experiments for fifty years."),
"quantum-search":("lasts","The algorithms are stable. Estimates of when they become useful move."),
"quantum-today":("fast","Machines, claims and roadmaps change every few months. The encryption dates come from NIST and are more stable."),
"learning":("lasts","The maths has not changed in decades. Less central to AI engineering than it was, so read it once and move on."),
"networks":("lasts","Backpropagation, loss and optimisers are stable. Default optimiser and initialisation choices shift slowly."),
"measuring":("lasts","Leakage, overfitting and choosing the right score are timeless, and they come back as eval problems."),
"tokens":("lasts","How tokenizers work is stable. Exact token counts and prices per token change with every model."),
"transformer":("yearly","Attention itself is stable. The table of newer variants near the end is what will date."),
"chat-model":("yearly","The stages and the split between knowledge and behaviour last. Token counts, prices and best ratios move every year."),
"api":("yearly","The ideas (stop reasons, structured output, retries) last. Field names and which settings a model accepts change; reasoning models ignore some sampling settings."),
"agent-loop":("lasts","The loop, budgets and checking the agent's claims are the core of every agent framework. Provider message formats change."),
"tools":("yearly","Tool design, exact-match edits, permissions and sandboxing last. MCP is now the shared standard, but its spec gains features every few months."),
"context":("lasts","Budgets, compaction and caching matter more as agents run longer. Window sizes and cache prices change."),
"retrieval":("yearly","Hybrid search and reranking last. The default is shifting from 'embed everything' towards agentic search that greps and reads, especially for code."),
"grounding":("lasts","Citations, faithfulness checks and saying 'I don't know' are durable product requirements."),
"memory":("yearly","Durable execution and recovery last. Memory products and framework APIs are changing fast."),
"reasoning":("yearly","Why thinking helps will last. Effort names, limits and what is shown change with each generation of models."),
"a2a":("fast","Cards, tasks and the trust rules will last. Field names and versions are still moving: 1.0 came out in March 2026."),
"computer-use":("fast","The loop, the checks and the limits last. Scores and products change within months, so look them up."),
"coding-tools":("yearly","Clear requests, real checks and reading the change will last. Tools and study results will be updated."),
"real-tools":("fast","The ideas (state, saved progress, traces) last. Library calls change every year: check the linked documentation."),
"multi-agent":("fast","Patterns last, but the case studies and frameworks named here change quickly. Agent-to-agent protocols are new."),
"error-analysis":("lasts","Reading traces before choosing metrics is the most durable skill in the book."),
"graders":("lasts","Judge design and calibration last. Which model makes a good judge changes with each release."),
"statistics":("lasts","Confidence intervals and paired tests never go out of date."),
"agent-evals":("yearly","Testing parts and wholes lasts. Benchmarks named here get replaced, and scores now depend on how much compute the agent may spend."),
"monitoring":("yearly","Tracing, release gates and canaries last. Tool names and trace formats are settling around OpenTelemetry."),
"injection":("lasts","Models can't reliably separate instructions from data, and nothing on the horizon changes that. Design for it."),
"safety":("yearly","The risks last; the list of attacks and defences grows every year."),
"generation":("lasts","Prefill and decode, and why decode is memory-bound, are physics. GPU names and numbers change."),
"kv-cache":("lasts","The memory maths is stable and still decides serving cost."),
"batching":("lasts","Continuous batching and speculative decoding are standard. Scheduler details keep improving."),
"quantization":("yearly","The idea lasts. Formats (4-bit variants, FP8, FP4) and tools change often."),
"serving":("fast","Latency metrics last. Engine names and the vendor stack section change within months."),
"scaling":("yearly","Parallelism and cost levers last. Hardware and prices move fast."),
"shipping":("yearly","Polite stopping, honest health checks and versioned releases last. Kubernetes fields are stable; image names and versions change."),
"fine-tuning":("yearly","When to fine-tune and how to evaluate it last. Libraries, recipes and preference methods change often."),
"system-design":("lasts","The interview method lasts. Refresh the numbers you quote each year."),
}
# Missing topics, most important first. Each will become a full chapter.
COMING=[
("Voice, vision and native multimodal","Building with real-time duplex speech, video and images: turn-taking, latency budgets, unified multimodal embeddings (e.g. EmbeddingGemma 2), and reading documents as images."),
("AI governance and the EU AI Act","What the EU AI Act deadlines (general-purpose models since August 2025, transparency from August 2026, marking of AI content by December 2026, high-risk uses from December 2027 and regulated products from August 2028) ask of a team that ships AI, with Data Cards and Model Cards."),
("Post-training and RLVR","Reinforcement learning with verifiable rewards, test-time compute, synthetic environments, and preventing reward hacking."),
("AI, MCP and Agent gateways","Platform engineering and FinOps: routing, fallbacks, virtual keys, central MCP auth, A2A tracing, and open-weight licence trade-offs."),
("Ontologies and knowledge graphs","When vector RAG isn't enough: structured company knowledge, schemas, graph traversal, and SHACL-style guardrails."),
("Frontiers: world models, verification and science","A short side line parallel to Quantum: interactive world models (Genie), formal code verification (AlphaProof Code), and AI for science (AlphaFold, WeatherNext, AlphaEvolve)."),
]

# lessons that no longer have their own section, so old links and notes still find their chapter
OLDSEC={'ml-what': 'learning', 'ml-types': 'learning', 'ml-linear': 'learning', 'ml-gd': 'learning', 'ml-logistic': 'learning', 'ml-trees': 'learning', 'ml-bagging-rf': 'learning', 'ml-gboost': 'learning', 'why-dl': 'networks', 'perceptron': 'networks', 'mlp': 'networks', 'activations': 'networks', 'loss': 'networks', 'backprop': 'networks', 'gradient-descent': 'networks', 'optimizers': 'networks', 'gradient-problems': 'networks', 'init-bn': 'networks', 'regularization': 'networks', 'ml-eda': 'measuring', 'ml-scaling': 'measuring', 'ml-bias-var': 'measuring', 'ml-regularization': 'measuring', 'ml-metrics': 'measuring', 'ml-class-metrics': 'measuring', 'ml-imbalanced': 'measuring', 'ml-probability': 'measuring', 'rag-overview': 'retrieval', 'rag-ingestion': 'retrieval', 'rag-chunking': 'retrieval', 'rag-embeddings': 'retrieval', 'rag-hybrid': 'retrieval', 'rag-rerank': 'retrieval', 'rag-query': 'grounding', 'rag-grounding': 'grounding', 'rag-corrective': 'grounding', 'rag-caching': 'grounding', 'case-perplexity-rag': 'grounding', 'h-memory': 'memory', 'h-failures': 'memory', 'h-runtime': 'memory', 'case-langgraph': 'memory', 'h-orchestration': 'multi-agent', 'case-elevenlabs-voice': 'multi-agent', 'case-alphaevolve': 'multi-agent', 'ev-rag': 'agent-evals', 'ev-agents': 'agent-evals', 'build-a5': 'agent-evals', 'h-observability': 'monitoring', 'ev-regression': 'monitoring', 'ev-online': 'monitoring', 'ev-driven': 'monitoring', 'sec-threat': 'injection', 'sec-injection': 'injection', 'sec-defense': 'injection', 'sec-output': 'injection', 'sec-agency': 'injection', 'sec-data': 'safety', 'rag-access': 'safety', 'sec-mcp': 'safety', 'sec-rag': 'safety', 'sec-dos': 'safety', 'sec-redteam': 'safety', 'inf-generation': 'generation', 'build-e1': 'generation', 'gpu-basics': 'generation', 'inf-kv': 'kv-cache', 'build-e2': 'kv-cache', 'build-e4': 'kv-cache', 'inf-batching': 'batching', 'build-e3': 'batching', 'inf-spec': 'batching', 'inf-metrics': 'serving', 'build-e5': 'serving', 'inf-engines': 'serving', 'case-nvidia-inference': 'serving', 'inf-parallel': 'scaling', 'scale-tp': 'scaling', 'scale-moe-serve': 'scaling', 'inf-cost': 'scaling', 'inf-ops': 'scaling', 'ft-when': 'fine-tuning', 'ft-data': 'fine-tuning', 'ft-templates': 'fine-tuning', 'ft-lora': 'fine-tuning', 'ft-hparams': 'fine-tuning', 'ft-sft': 'fine-tuning', 'ft-dpo': 'fine-tuning', 'ft-eval': 'fine-tuning', 'ft-ship': 'fine-tuning', 'ft-project': 'fine-tuning', 'sd-ai': 'system-design', 'cap-agent': 'system-design', 'cap-engine': 'system-design', 'case-stripe-radar': 'system-design'}

# The path as people see it: short stretches with one promise each. p is the colour, q marks the side line.
UNITS=[
 dict(t="See how machines learn",l="After this you can train a small model and tell whether it is any good.",p=0,ids="learning networks measuring".split()),
 dict(t="Look inside a language model",l="After this you know what happens between your prompt and the answer.",p=0,ids="tokens transformer chat-model api reasoning".split()),
 dict(t="Build an agent",l="After this you have built one yourself, tools and all.",p=1,ids="agent-loop tools context coding-tools".split()),
 dict(t="Give it knowledge and memory",l="After this it answers from your documents, with proof.",p=1,ids="retrieval grounding memory".split()),
 dict(t="Let agents work together",l="After this you know when more agents help, and when they only cost more.",p=1,ids="multi-agent real-tools a2a computer-use".split()),
 dict(t="Prove that it works",l="After this you can show with numbers that a change was an improvement.",p=2,ids="error-analysis graders statistics agent-evals monitoring".split()),
 dict(t="Keep it safe",l="After this a fooled model can't do much harm.",p=2,ids="injection safety".split()),
 dict(t="Run models well",l="After this you can say what will fit, how fast it will be, and why.",p=3,ids="generation kv-cache batching quantization".split()),
 dict(t="Take it to scale",l="After this you can defend a design, and its bill, in front of anyone.",p=3,ids="serving scaling shipping fine-tuning system-design".split()),
 dict(t="Quantum, from zero",l="After this you can read a quantum headline and know what it means.",p=4,q=1,ids="qubits circuits entanglement quantum-search quantum-today".split()),
]
# Two letters per chapter for shared links. Never change or reuse one.
CODES=dict(zip("learning networks measuring tokens transformer api reasoning agent-loop tools context retrieval grounding memory multi-agent a2a computer-use coding-tools error-analysis graders statistics agent-evals monitoring injection safety generation kv-cache batching quantization serving scaling fine-tuning system-design qubits circuits entanglement quantum-search quantum-today chat-model shipping real-tools".split(),
 "le ne me tk tr ap re al to cx rt gr my mu aa cu ct er gd sa ae mo in sf ge kv ba qz se sc ft sd qb qc qe qs qt cm sh lg".split()))
assert len(set(CODES.values()))==len(CODES)
