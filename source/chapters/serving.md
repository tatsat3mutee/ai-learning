@include open/serving

## The numbers that match what people feel

| Name | Plain meaning | Matters for |
|---|---|---|
| **TTFT**, time to first token | how long nothing happens | chat, search, voice |
| **TPOT**, time per output token | how fast the text flows | chat; faster than reading is enough |
| **End to end** | until the last word | agents, code, anything that waits for the whole answer |
| **Throughput** | tokens per second for everyone together | the bill |
| **Goodput** | requests per second that met your promise | the truth |

The last one is the least known and the most useful. A server can process an impressive number of requests while half of them are too slow to be of use. **Goodput** counts only those that kept the promise, for example "first word within 1 second, then at least 20 words per second".

Let's compute them from a log of 200 requests.

@old build-e5 Most people wait a little. A few wait very long.

@work build-e5 From raw times to the five numbers

The typical first word came after 230 ms, and for one person in a hundred it took 2 seconds, almost nine times as long. 179 of 200 met the promise. If you'd reported "316 ms on average", you'd have described nobody.

A person who uses your product 100 times will probably meet the p99 once. An agent that makes 50 calls per task meets it in about four tasks of ten. The tail isn't rare for heavy users.

## A load test that lies

You write a quick test: send a request, wait for the answer, send the next. Very natural, and dangerously wrong. Here the server hangs **once**, for ten seconds, in 1,000 requests.

@code serve/load_test.py#tests load_test.py: the same server, tested two ways

@run serve/load_test.py

The polite test reports a p99 of 0.05 seconds. Perfect! It noticed a single slow request, because it politely stopped sending while the server was stuck.

Real people don't stop arriving. In the second test, everyone who came during those ten seconds had to wait, and so did those behind them: 180 people waited over a second, and the p95 is 7.5 seconds.

Same server, same hiccup. The rule: **send requests on a schedule, at random intervals, whether or not the last one has come back**, and measure from the moment each *should* have started.

### Make the test look like your traffic

- **Real lengths.** 1,000 tokens in and 1,000 out says nothing about a product that reads 6,000 and writes 150. Take the lengths from your logs.
- **Real repetition.** If all test prompts are identical, the cache makes everything look fantastic. If yours do share a beginning, include that.
- **Several speeds.** Test at 1, 2, 4, 8 requests per second and draw the curve. You're looking for the bend.
- **Warm up first**, then measure for some minutes.
- **Write everything down**: model, precision, engine version, hardware, settings. A number without them can't be compared with anything.

## Which engine?

An **engine** is the program that loads the model and does everything from the last three chapters. You shouldn't write one for production.

@old inf-engines If you host it yourself, all of these boxes are yours.

| Engine | Good for | Think twice if |
|---|---|---|
| **vLLM** | the usual first choice: many models, many features, a large community | you need the last 20% of speed |
| **SGLang** | many calls that share beginnings, agents, structured output | your model isn't on its list |
| **TensorRT-LLM** | top speed on NVIDIA cards | you change models often, or use other hardware |
| **llama.cpp**, **Ollama** | laptops, small servers, no GPU | many people at the same time |

The ranking changes every few months, so don't choose from somebody's chart, including this table. Pick two, and run your own test for a day.

Many engines speak the same API format as the large providers. Keep to it. Then you can change engines, or move between your own server and an API, by changing one address.

### Settings that matter most

Start with defaults and change one at a time, with the load test running:

1. **Maximum length.** The most common mistake is leaving it at 128,000 when you need 8,000.
2. **Share of memory for the cache.** Higher holds more people; too high crashes at the worst moment.
3. **Maximum number at once.** This sets the balance between everyone's speed and the number of people served.
4. **Prefix caching:** on, if your prompts share a beginning.
5. **Precision:** 8 bits is usually safe. Check quality on your own test set.

## Where do the big gains come from?

You'll read claims like "80 times faster". Where could that come from? Let's estimate from memory speed alone, for an 8B model on one large GPU.

@old case-nvidia-inference The usual layers of a serving stack.

@work case-nvidia-inference An estimate, not a measurement

Compare the first row with the last one: 206 tokens per second becomes 17,029, which is 83 times more. About a factor of 2 comes from 8 bits. **About 40 come from serving 128 people instead of one.**

So when you read such a claim, ask: compared with what, for how many people, and how fast for each of them? In the last row each person gets 133 tokens per second, *fewer* than the 206 in the first. That's still far faster than anyone reads, so it's an excellent trade. But "83 times faster" is a statement about the bill, not about anyone's wait.

### Beyond a single engine: gateways

Once you run more than one model or provider, teams usually place a thin **gateway layer** in front of the engines: an **LLM gateway** (one OpenAI-compatible API with routing, fallbacks, virtual keys and logs across cloud and self-hosted models such as Gemma 4, Qwen, DeepSeek or Llama), an **MCP gateway** (central auth, budgets and access control for tools), and an **Agent gateway** (discovery, policy checks and end-to-end tracing for A2A agents). Keeping those policies outside your prompts lets you swap models without rewriting every app.

## Interview questions

??? Which metrics would you track for an LLM service?
Time to first token and time per token as p50, p95 and p99, end-to-end time for agent work, queue length, cache memory use, errors, tokens per second and cost. And goodput: the share of requests that met the target.

??? Why percentiles instead of the average?
Waiting times have a long tail, so the average describes neither the typical person nor the unlucky one. Percentiles say how many people had which experience. And they can't be averaged across servers: combine the raw data or histograms.

??? What's wrong with a load test that waits for each response before sending the next?
It slows down exactly when the server does, so it hides queueing. Real arrivals don't wait. Send on a schedule and measure from the planned start.

??? How would you choose between vLLM and another engine?
By my constraints first: hardware, model support, features such as LoRA or structured output, and who will run it. Then a test with our real length distribution, comparing goodput at our target. I'd weigh ease of operation above a small speed difference.

??? Throughput doubled after a change, and users complain. How?
Probably larger batches. The total goes up, while each person's tokens come more slowly or the first word later. Look at goodput against the target instead of throughput.

??? TTFT is bad and TPOT is fine. What does that suggest?
The wait is before writing starts: queueing or long prompts. Look at the queue, use prefix caching, shorten prompts, or add capacity. Making decoding faster wouldn't help.

## Exercises

??? 1. Compute percentiles and goodput from a small log by hand, then with code.
@work inf-metrics Nine requests, one of them awful

??? 2. In `load_test.py`, make the hang 1 second instead of 10. Does the polite test notice? Does the real one?
The polite one still shows a perfect p99. In the real one the p99 rises from 0.05 to 0.55 seconds, because about twenty people, 2% of the total, were standing in line behind it. The p95 doesn't notice.

??? 3. Write a promise for a product you know: "first word within __ for __% of people". How would you find the right numbers?
Look at what people do: at which wait do they reload or leave? For voice it's below a second, for a report a minute may be fine.

??? 4. An agent makes 50 calls in a row. The p99 per call is 10 seconds. How often does a task hit at least one such call?
1 − 0.99⁵⁰ ≈ 39.5%. For agents the tail *is* the experience.

## In short

- Measure the first word, the flow and the whole, as percentiles.
- Goodput, requests that met the promise, is the number to improve.
- Don't let your test wait politely. Send on a schedule.
- Test with your own lengths and repetition.
- Most "80 times faster" claims are mostly batching. Ask how fast it is for each person.

@files serve/load_test.py

### Learn it another way

- [vLLM documentation](https://docs.vllm.ai/): start with the serving and benchmarking pages
- Gil Tene, [How NOT to measure latency](https://www.infoq.com/presentations/latency-pitfalls/) (video): the talk that named the polite-test mistake
