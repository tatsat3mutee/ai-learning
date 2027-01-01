# AI Engineering Notebook

One path to follow, from “what is a model?” to agents you can trust in production, plus a quantum starter. 40 chapters and 18 interactive labs, built and maintained by [Tatsat Pandey](https://tatsatpandey.com).

**Read it:** https://tatsat3mutee.github.io/ai-learning/

- **The path**: follow the line from chapter 1, or start where it fits you.
- **Playground**: train a small network, fool an assistant, calibrate a model judge, check whether an eval gain is real, fit a model on a card, build a quantum circuit.
- **Change it and run it**: edit many of the chapter programs and run them in the browser. Nothing to install.
- **Test yourself**: every chapter has a strict tutor that asks one question at a time and marks five skills from 0 to 5. Copy it into any AI chat, then save your levels on the site.
- **Send a path**: pick chapters and copy one link for your team. No sign-up; progress stays on each person's device.

| Part | Chapters |
| --- | --- |
| Basics | Machine learning, neural networks, measuring a model, tokens and embeddings, the transformer, from raw text to a chat model, model APIs, reasoning models |
| Agents | The agent loop, tools and MCP, context, AI coding tools, retrieval, grounded answers, memory, multiple agents, agents that hire agents, browser agents |
| Trust | Error analysis, graders, statistics, evaluating agents, monitoring, prompt injection, data safety and red teaming |
| Running models | Generation, KV cache, batching, quantization, serving, scaling and cost, shipping an AI service, fine-tuning, system design |
| Quantum | What a qubit is, circuits, entanglement, quantum search, quantum today |

You can write notes under any section, mark chapters read, and use **Refresh** for short recaps with your own notes. On this site, notes stay in your browser; **My notes** can copy a backup to another one.

## Build & verify

`source/` holds everything. Run `pip install markdown pygments numpy scikit-learn qiskit langgraph langfuse && mkdir -p source/site/ch && python source/build_site.py`, then copy `source/site/` over the top level. Chapter code is run during the build and its real output is printed in the page. GitHub Actions (`.github/workflows/ci.yml`) runs all Python test suites and verifies the build on every push and pull request.

## Credits

Several sections are adapted from [AI Engineering from Scratch](https://github.com/rohitg00/ai-engineering-from-scratch) (MIT licence); each links to its source. Companion fundamentals also link to [Google DeepMind: AI Research Foundations](https://github.com/google-deepmind/ai-foundations).

The tutor's method is adapted from Jane Street's [socratic-tutor](https://github.com/janestreet/agent_skills) (MIT licence, see `source/tutor/`).

## Change something

Edit a chapter in `source/chapters/`, rebuild, and push. Each chapter also needs five skills in `source/tutor/skills.txt`; the build stops if one is missing. Spotted a mistake? Open an issue.
