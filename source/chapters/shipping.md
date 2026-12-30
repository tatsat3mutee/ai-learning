@include open/shipping

## What exactly are you releasing?

"Which version is live?" For normal software, the answer is one commit. For an AI service it's four things, and changing any one of them changes the answers.

| Part | Example | Who changes it without telling you |
|---|---|---|
| Code | commit `3f9c2e1` | nobody, if you use Git |
| Model | `provider/model-2026-11-03` | the provider, if you use a name without a date |
| Prompt | `refunds-14` | a colleague, if it lives in a web form |
| Documents | `docs-2027-01-07` | whoever edits the wiki |

Write all four down for every release, and let the service report them. When someone says "it was better last week", you can see what was different. And going back means going back to **all four**.

## A service that can say goodbye

Here's a complete small service, using only Python's standard library so that nothing is hidden. In real life you'd use a framework such as FastAPI. The parts are the same.

@code ship/service.py#handler service.py: three questions it can answer about itself, and the real work

It has two health addresses, and the difference between them matters more than anything else in this chapter:

- `/healthz`: **is this process working?** It asks nobody else.
- `/readyz`: **should new people be sent here?** It can say no while the process is perfectly healthy.

There are three limits as well. A question can't be endlessly long, or arrive endlessly slowly. Everything together, reading and answering, ends after 90 seconds, a number we'll need again soon. And only eight people are served at once: the ninth gets a clear "busy, try again in 2 seconds" at once. That's better than letting everybody wait, and much better than running out of memory and losing all nine.

One thing it leaves to others: a flood of thousands of connections. Each one costs this simple server a thread, even if it's refused. Limiting that is the job of the proxy in front, which every real service has.

Now the goodbye. When Kubernetes wants a copy to stop, it sends a signal called **SIGTERM**. Many programs simply die on it. Ours doesn't:

@code ship/service.py#stop service.py: leave in five steps

Step 2 looks strange. Why keep accepting people after you've been told to stop? Because two things happen **at the same time**: your process gets the signal, and the rest of the system is told to stop sending people to you. That second message takes a moment to arrive everywhere. Close the door immediately, and the people already on their way run into it. Step 3 matters too. If the door stayed open while you count the last answers, someone could slip in just after you counted to zero.

Does it work? Don't believe it, try it. This starts the real service, asks a question, and sends the signal in the middle of the answer.

@run ship/rehearse.py

It said "not ready" but stayed alive. The first person got the whole answer. Someone who arrived *after* the signal was served as well. Then it left with exit code 0, which means "on purpose".

@fig sh_bye Told to stop at zero. The door closes only when everybody knows, and the lights go out last.

## Put it in a box

A **container image** is your program with everything it needs, in one file that runs the same everywhere.

@code ship/Dockerfile Dockerfile: small, and each line has a reason

Two lines cause trouble in real projects.

**The square brackets in `CMD`.** Without them, Docker starts a shell and the shell starts Python. The stop signal then goes to the shell, which may not pass it on. Your careful goodbye never runs, and after the waiting time everything is killed. It works perfectly in every test except a real deployment.

**What isn't in there:** no key, no password, no `.env` file. An image is copied to many places, and deleting a file in a later line doesn't remove it from the earlier layer. Keys come from outside when the container starts.

Model weights don't belong in the image either. They make it many gigabytes large, and every new version of your *code* would move them all again. Keep them on a disk that the containers share.

## Tell Kubernetes the truth

Kubernetes keeps the number of copies you asked for running, replaces broken ones, and rolls out new versions. It believes whatever you write in the deployment file. Here's a first attempt.

@code ship/first_try.yaml first_try.yaml: it runs, and that's the problem

It's valid. It starts. The demo goes well. How many problems can you find? Here's a small program that looks for the common ones:

@run ship/preflight.py

Seven. The one about **liveness** deserves its own paragraph, because it turns a small problem into a large one.

If a liveness check fails a few times, Kubernetes **restarts** the copy. This file's check calls the model provider. One day the provider is down for five minutes. Your service was fine and could have said "please try again soon". Instead every copy fails its check, every copy is restarted, all running conversations are lost, and they keep restarting until long after the provider is back. So: liveness only asks "am I stuck?", and never asks anyone else.

There are three checks in total, and each answers one question:

| Check | Question | If the answer is no |
|---|---|---|
| startup | have you finished starting? | keep waiting, with the other two on hold; restart after the last try |
| readiness | should people be sent to you? | send them elsewhere, change nothing |
| liveness | are you stuck? | restart |

And here's the corrected file:

@code ship/deployment.yaml deployment.yaml: the same service, honestly described

Compare three numbers. The longest answer takes 90 seconds, the lingering 10, so the waiting time is 120. `maxUnavailable: 0` starts a new copy *before* an old one leaves. And there's a limit for memory but none for the processor: too much memory brings a machine down, while too little processor only makes things slower.

### Time limits that fit inside each other

A request passes through several hands, and each has its own idea of "too long". If one in the middle gives up first, the person sees an error while your service happily finishes an answer nobody will read. You pay for it as well.

From the inside out, each limit must be **longer** than the one before:

1. the call to the model: 80 s for the whole answer, and 10 s for the first word
2. your service: 90 s
3. the proxy or load balancer in front: 100 s. Many have a default of 60. Some count the whole time and some only the silence between words, so find out which
4. the waiting time when stopping: 120 s

Check one more setting in the proxy: some collect the whole answer before passing it on. Then your words don't flow; they arrive all at once at the end. Switch this *buffering* off for these addresses.

## How many copies?

"Add copies when the processor is busy" is the usual rule. Think about what your service does all day: it sends a question to a model and waits. Twenty seconds of waiting, almost no computing.

Here a rush begins after two minutes: from one person every two seconds to four per second. Both rules use the formula that Kubernetes uses.

@code ship/copies.py#copies copies.py: the same rush, two ways to notice it

@run ship/copies.py

The first rule never notices anything. The processor is at 10% while people wait for half an hour. The second one looks at **work per copy**, the answers in progress plus those waiting, and has enough copies about a minute after the rush begins.

So publish that number from your service and scale on it. It overshot to 27 copies and settled at 14, which is normal: it had a queue to clear. And set an upper limit. Your provider allows a certain number of requests per minute, and forty copies hitting that limit together only produce forty kinds of error.

## If you run the model yourself

Then there's a second deployment, for the model server from the serving chapter. It behaves differently in every way that matters here.

@code ship/model.yaml model.yaml: vLLM with one GPU

- **It starts slowly.** Loading takes minutes. Without the startup check, liveness would lose patience and restart it, again and again, and it would never finish. If a new server restarts in a loop with nothing wrong in its log, look here first.
- **It needs a GPU**, and that's a whole one. A new copy waits until a machine with a free GPU exists. In the cloud that can take ten minutes, so scale up early.
- **`maxUnavailable: 0` needs a spare GPU.** During a release, old and new run side by side. If you have no spare, you must accept a short gap, or do it at night.
- **The weights are on a disk that survives**, a volume you create once. Otherwise each restart downloads them again.
- **Keep it apart from your own service.** You'll change your code every day and the model once a month.

## The day itself

1. **Pass the gate.** Run the test set on exactly the four parts you're going to release. The monitoring chapter builds that gate.
2. **Send 5% first.** The canary from the same chapter, with an automatic stop.
3. **Watch for an hour**: errors, the time to the first word, cost per answer, and the share of answers that end early.
4. **Know the way back before you start.** `kubectl rollout undo deployment/assistant` returns to the last file. That covers the parts written *in* the file, which is a good reason to have model, prompt and document versions there. Practise it on a quiet day.
5. **Not on a Friday.** Old advice, still free.

What about changes to the prompt only? They deserve the same road. It can be quicker, because no image is built, but not shorter. A prompt can break a product as thoroughly as code can.

## Interview questions

??? How do you deploy a streaming AI service without cutting off users?
Handle SIGTERM: report not ready, keep serving for a few seconds until the traffic has moved, accept nobody new, finish all running answers, then exit. Set the grace period longer than the longest answer plus that delay, start new copies before stopping old ones, and make sure the signal reaches the process. Then test it with a real answer in progress.

??? What's the difference between liveness and readiness?
Readiness decides whether traffic is sent to a copy, and failing it has no other effect. Liveness restarts the copy. So readiness may reflect "I'm full" or "I'm leaving", while liveness should only detect a stuck process, and never check a dependency such as the model provider, or one outage restarts everything.

??? Your service's CPU is at 10% and users wait 30 seconds. What's going on?
It's waiting for something else, probably the model. CPU is the wrong signal. I'd look at requests in progress and queue length, scale on those, and check the provider's rate limits, because more copies don't help if the limit is there.

??? What would you version for an LLM application?
Code, model with an exact date or hash, prompt and tool descriptions, and the document index. Each can change the answers. I'd log all of them with every request, test them together, and roll them back together.

??? How would you deploy a self-hosted model on Kubernetes?
A separate deployment with a GPU request, weights on a persistent disk or a shared cache, a startup probe with many minutes of patience, and a pinned image version. Scale on queue length and cache use, not CPU. Plan for a spare GPU during updates, and for slow starts when traffic rises.

??? Where do you keep API keys?
In a secret store, given to the container when it starts, readable only by that service, and changed regularly. Never in the image, the repository, the deployment file or a prompt. And with a spending limit at the provider, in case one leaks anyway.

## Exercises

??? 1. In `shipping.py`, how long must the old version wait so that no more than 1 answer in 60 is cut off?
60 seconds. Going from 30 to 60 saves 15 people, and the minute after that saves one. The slowest few decide, as always with waiting times, so it can be wiser to limit the longest answer.

??? 2. Remove step 2 from `goodbye` (the `time.sleep(LINGER)`) and run `rehearse.py` again. What happens to the person who came late?
They're turned away with "busy", and the script ends with an error, although the service had plenty of room. Remove the first question as well, and it's worse: the server has already gone, and they can't connect at all. That's the case that hurts in a quiet hour, and it's hard to notice.

??? 3. Run `preflight.py` on a deployment file from your own work. It only knows this file's way of writing things, so you may have to adapt a pattern or two. What does it find?
The most common finds are the default waiting time of 30 seconds and a liveness check that touches the database.

??? 4. Draw the time limits of one real system, from the browser to the model. Which one is the shortest?
If it isn't the innermost one, you've found an error that some of your users already know.

## In short

- A release is code, model, prompt and documents. Record all four, and go back to all four.
- Answers are long. Say "not ready", linger, close the door, finish, then leave.
- Give it more time to stop than the longest answer takes. The default is 30 seconds.
- Liveness asks only "am I stuck?". It never asks the model provider.
- Scale on work in progress, not on the processor.
- Model servers start slowly, need a whole GPU, and keep their weights on a disk.

@files ship/service.py ship/rehearse.py ship/Dockerfile ship/requirements.txt ship/first_try.yaml ship/deployment.yaml ship/preflight.py ship/copies.py ship/model.yaml

### Learn it another way

- Kubernetes, [Termination of Pods](https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/): the exact order of events when a copy is stopped
- Kubernetes, [Liveness, readiness and startup probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/): what each one does
- vLLM, [Using Kubernetes](https://docs.vllm.ai/en/latest/deployment/k8s/): a complete example, with what to do when it won't start
- Google, [Kubernetes best practices: terminating with grace](https://cloud.google.com/blog/products/containers-kubernetes/kubernetes-best-practices-terminating-with-grace): a short, clear walk through the same problem
