"""A minimal MCP server over stdio, with no SDK: JSON-RPC 2.0, one JSON message per line."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from base import coding_tools_for

# region server
def serve(tools, stdin=sys.stdin, stdout=sys.stdout):
    def send(msg):
        stdout.write(json.dumps(msg) + "\n"); stdout.flush()

    for line in stdin:
        msg = json.loads(line)
        if "id" not in msg:                       # a notification, such as notifications/initialized
            continue
        method, params, rid = msg.get("method"), msg.get("params", {}), msg["id"]
        if method == "initialize":
            result = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}},
                      "serverInfo": {"name": "shop-tools", "version": "0.1.0"}}
        elif method == "tools/list":
            result = {"tools": [{"name": t.name, "description": t.description,
                                 "inputSchema": t.schema()["parameters"]} for t in tools.values()]}
        elif method == "tools/call":
            tool = tools.get(params.get("name"))
            if tool is None:
                send({"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": f"Unknown tool: {params.get('name')}"}})
                continue
            args = params.get("arguments", {})
            problem = tool.problem_with(args)
            try:
                text, failed = (problem, True) if problem else (tool.fn(**args), False)
            except Exception as e:                # tool failures are results the model should see
                text, failed = f"{type(e).__name__}: {e}", True
            result = {"content": [{"type": "text", "text": text}], "isError": failed}
        else:
            send({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}})
            continue
        send({"jsonrpc": "2.0", "id": rid, "result": result})
# endregion

if __name__ == "__main__":
    serve(coding_tools_for(sys.argv[1]))
