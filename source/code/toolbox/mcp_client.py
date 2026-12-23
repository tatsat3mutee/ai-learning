"""Start the server, ask what it offers, and turn its tools into ordinary tools for our agent."""
import itertools, json, pathlib, subprocess, sys
from base import Call, Tool, execute, make_repo

# region client
class MCPClient:
    def __init__(self, command):
        self.p = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.ids = itertools.count(1)

    def request(self, method, params=None):
        rid = next(self.ids)
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params or {}}) + "\n")
        self.p.stdin.flush()
        reply = json.loads(self.p.stdout.readline())
        if "error" in reply:
            raise RuntimeError(f"MCP error {reply['error']['code']}: {reply['error']['message']}")
        return reply["result"]

    def notify(self, method):
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method}) + "\n"); self.p.stdin.flush()

    def start(self):
        info = self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                           "clientInfo": {"name": "our-agent", "version": "0.1.0"}})
        self.notify("notifications/initialized")
        return info

    def close(self):
        self.p.stdin.close(); self.p.wait(timeout=5)

def as_agent_tools(client, prefix):
    """Wrap each remote tool so our loop can call it like a local one."""
    tools = {}
    for spec in client.request("tools/list")["tools"]:
        props = spec["inputSchema"].get("properties", {})
        params = {k: (v.get("type", "string"), v.get("description", "")) for k, v in props.items()}
        def call(_name=spec["name"], **args):
            r = client.request("tools/call", {"name": _name, "arguments": args})
            text = "\n".join(c["text"] for c in r["content"] if c["type"] == "text")
            if r.get("isError"): raise RuntimeError(text)
            return text
        name = f"{prefix}__{spec['name']}"                 # avoid clashes between servers
        tools[name] = Tool(name, spec["description"], params, call)
    return tools
# endregion

if __name__ == "__main__":
    # region demo
    here = pathlib.Path(__file__).parent
    client = MCPClient([sys.executable, "-B", str(here / "mcp_server.py"), str(make_repo())])
    info = client.start()
    print("Connected to", info["serverInfo"]["name"], "speaking MCP", info["protocolVersion"])
    tools = as_agent_tools(client, "shop")
    print("Tools offered:", ", ".join(tools))
    for name, args in [("shop__read_file", {"path": "pricing.py"}), ("shop__run_tests", {}),
                       ("shop__read_file", {"path": "../../etc/passwd"})]:
        r = execute(tools, Call("1", name, args))
        print(f"\n{name}({args}) error={r.is_error}"); print("  " + r.text.splitlines()[0][:110])
    try:
        client.request("tools/call", {"name": "delete_everything", "arguments": {}})
    except RuntimeError as e:
        print("\nUnknown tool:", e)
    client.close()
    # endregion
