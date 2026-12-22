"""Records the real run_good run for the step-through player."""
import json, sys
sys.path.insert(0,'code/agent_loop')
from run_good import FIX
from demo_repo import make_repo
from scripted import ScriptedModel
from tools import coding_tools
from loop import run_agent, tests_pass
steps=[{"k":"task","t":"A test in this project fails. Find the bug and fix it."}]
def log(kind,*a):
    if kind=="model":
        r=a[0]; steps.append({"k":"model","t":r.text,"calls":[{"n":c.name,"a":c.args} for c in r.calls],"in":r.tokens_in,"out":r.tokens_out})
        if r.calls: steps.append({"k":"tools","r":[]})
    elif kind=="tool":
        c,r=a; steps[-1]["r"].append({"n":c.name,"t":r.text,"e":r.is_error})
    elif kind=="stop": steps.append({"k":"stop","t":a[0]})
t=coding_tools(make_repo()); run_agent(ScriptedModel(FIX),t,steps[0]["t"],verify=tests_pass(t),log=log)
print(json.dumps(steps))
