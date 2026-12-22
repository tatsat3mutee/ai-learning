"""Run the agent with a model on your own machine (start Ollama first) or a hosted one."""
import os
from demo_repo import make_repo
from tools import coding_tools
from loop import run_agent, tests_pass, Budget
from chat_api import ChatModel
from show import printer

SYSTEM = """You are a careful coding agent. Work in small steps.
Read code before you change it. After every change, run the tests.
When the tests pass and the task is complete, reply with a short summary and no tool call."""

model = ChatModel(base_url=os.environ.get("LLM_URL", "http://localhost:11434/v1"),
                  model=os.environ.get("LLM_MODEL", "qwen3:4b"),
                  api_key=os.environ.get("LLM_KEY", "none"), system=SYSTEM)
tools = coding_tools(make_repo())
out = run_agent(model, tools, "A test in this project fails. Find the bug and fix it.",
                budget=Budget(turns=15), verify=tests_pass(tools), log=printer)
print(out.status, out.turns, "turns")
