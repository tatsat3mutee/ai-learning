# AI Engineering Notebook

A study book on AI engineering in 28 chapters, built and maintained by [Tatsat Pandey](https://tatsatpandey.com).

**Read it:** https://tatsat3mutee.github.io/ai-learning/

| Part | Chapters |
| --- | --- |
| Basics | Machine learning, neural networks, measuring a model, tokens and embeddings, the transformer |
| Agents | Model APIs, the agent loop, tools and MCP, context, retrieval, grounded answers, memory, multiple agents |
| Trust | Error analysis, graders, statistics, evaluating agents, monitoring, prompt injection, data safety and red teaming |
| Running models | Generation, KV cache, batching, quantization, serving, scaling and cost, fine-tuning, system design |

You can write notes under any section, mark chapters read, and use **Refresh** for short recaps with your own notes. On this site, notes stay in your browser; **My notes** can copy a backup to another one.

## Build

`source/` holds everything. Run `pip install markdown pygments && mkdir -p source/site/ch && python source/build_site.py`, then copy `source/site/` over the top level. Chapter code is run during the build and its real output is printed in the page.

## Credits

Several sections are adapted from [AI Engineering from Scratch](https://github.com/rohitg00/ai-engineering-from-scratch) (MIT licence); each links to its source.
