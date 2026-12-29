"""Diagrams for the written chapters, drawn as SVG with the book's shared classes."""
import html
DEFS = ('<defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
        '<path d="M0,0L8,4L0,8z" class="mk"/></marker><marker id="aht" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" '
        'markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" class="mkt"/></marker><marker id="ahr" viewBox="0 0 8 8" '
        'refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L8,4L0,8z" class="mkr"/></marker></defs>')
e = lambda s: html.escape(str(s))
def svg(w, h, body, label): return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">{DEFS}{"".join(body)}</svg>'
def box(x, y, w, h, cls="bx", title="", sub="", r=7, tcls="tb"):
    o = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" class="{cls}"/>'
    if title: o += t(x + w / 2, y + h / 2 + (-2 if sub else 4), title, tcls)
    if sub: o += t(x + w / 2, y + h / 2 + 13, sub, "tm")
    return o
def t(x, y, s, cls="t", a="middle"): return f'<text x="{x:g}" y="{y:g}" class="{cls}" text-anchor="{a}">{e(s)}</text>'
def ar(x1, y1, x2, y2, cls="ar"): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{cls}"/>'
def path(d, cls="ar"): return f'<path d="{d}" class="{cls}"/>'

F = {}
def fig(fn): F[fn.__name__] = fn(); return fn

# ---------- reasoning, computer use, a2a, coding tools ----------
@fig
def rs_paper():
    b = [t(10, 22, "answer at once", "tb", "start"), box(10, 34, 84, 40, "bx", "question"), ar(94, 54, 118, 54), box(120, 34, 84, 40, "c4", "one pass"), ar(204, 54, 228, 54), box(230, 34, 84, 40, "bx", "answer"),
         t(10, 112, "write each step", "tb", "start"), box(10, 124, 84, 40, "bx", "question")]
    x = 94
    for i in range(3):
        b += [ar(x, 144, x + 14, 144), box(x + 16, 124, 58, 40, "c1", "pass", f"note {i + 1}")]; x += 74
    return svg(400, 178, b + [ar(x, 144, x + 14, 144), box(x + 16, 124, 66, 40, "bx", "answer")], "One pass for an instant answer, several passes when each step is written down")
@fig
def rs_limit():
    b = [t(200, 18, "limit: 4,000 tokens", "tb"), path("M20 28 H380", "lm")]
    for y, name, think, ans in ((44, "easy question", 45, 36), (104, "hard question", 360, 0)):
        b += [t(20, y + 6, name, "tm", "start"), box(20, y + 14, think, 28, "c2", "thinking" if think > 90 else ""), box(20 + think, y + 14, ans, 28, "c1") if ans else t(380, y + 58, "no room left for the answer", "tm", "end")]
    b += [t(110, 77, "thinks a little, then answers", "tm", "start")]
    return svg(400, 172, b, "Thinking and answer share one output limit")
@fig
def cu_loop():
    P = [(150, 8, "look", "picture or page text", "c2"), (274, 74, "choose", "one action", "bx"), (150, 140, "act", "click, type, scroll", "bx"), (26, 74, "check", "did it work?", "c1")]
    b = [box(x, y, 104, 46, c, a, s) for x, y, a, s, c in P]
    b += [path("M254 31 H326 V72"), path("M326 120 V163 H256"), path("M150 163 H78 V122"), path("M78 74 V31 H148")]
    return svg(404, 196, b, "Look, choose, act, check, and look again")
@fig
def cu_walls():
    b = [box(120, 10, 270, 176, "g", r=10), t(255, 30, "a throwaway machine", "tm"), box(140, 42, 230, 128, "bx", r=8), t(255, 62, "its own browser, few logins", "tm"), box(160, 76, 88, 40, "c1", "agent"), box(262, 76, 92, 40, "c2", "allowed sites"), ar(248, 96, 260, 96),
         box(160, 126, 194, 30, "c4", "pay, send, delete: ask first", r=6), box(8, 118, 84, 46, "c3", "person", "holds the keys"), ar(158, 141, 94, 141)]
    return svg(400, 196, b, "The agent runs in its own small space and a person approves what counts")
@fig
def a2_two():
    b = [box(8, 62, 150, 58, "c2", "your agent", "travel assistant"), box(242, 62, 150, 58, "c1", "their agent", "hotel company"), ar(158, 84, 240, 84), ar(240, 100, 160, 100), t(200, 76, "A2A", "tb")]
    for x, names in ((8, ("calendar", "flights")), (242, ("rooms", "prices"))):
        for i, n in enumerate(names): b += [ar(x + 38 + i * 76, 120, x + 38 + i * 76, 152), box(x + 2 + i * 76, 154, 70, 30, "bx", n, r=5, tcls="t")]
        b.append(t(x + 75, 142, "MCP", "tb"))
    b += [t(83, 46, "your company", "tm"), t(317, 46, "another company", "tm"), path("M200 8 V68", "lm"), path("M200 112 V196", "lm")]
    return svg(400, 200, b, "MCP connects an agent to its tools, A2A connects agents of different owners")
@fig
def a2_life():
    b = [box(10, 60, 92, 40, "bx", "working"), box(150, 60, 104, 40, "c3", "needs input"), ar(102, 74, 148, 74), ar(150, 90, 104, 90), t(126, 118, "you answer", "tm")]
    for i, (n, c) in enumerate((("completed", "c1"), ("failed", "c4"), ("rejected", "c4"))): b.append(box(300, 10 + i * 54, 92, 36, c, n))
    b += [path("M56 60 V28 H298"), path("M56 100 V154 H284 V82 H298"), path("M284 136 H298")]
    return svg(400, 166, b, "A task works, may ask for input, and ends completed, failed or rejected")
@fig
def ct_loop():
    b = []
    for i, (a, s, c) in enumerate((("say", "examples", "c2"), ("plan", "agree first", "bx"), ("write", "small pieces", "bx"), ("check", "run tests", "bx"), ("read", "all of it", "c2"))):
        x = 4 + i * 80; b.append(box(x, 40, 70, 46, c, a, s))
        if i < 4: b.append(ar(x + 70, 63, x + 78, 63))
    b += [path("M279 86 V112 H199 V88"), t(239, 128, "until they pass", "tm"), t(39, 26, "you", "tb"), t(199, 26, "the tool", "tb"), t(359, 26, "you", "tb")]
    return svg(400, 138, b, "You say what you want and read the result, the tool plans, writes and checks")
# ---------- tokens ----------
@fig
def bpe_merges():
    rows = [("bytes", ["l", "o", "w", "e", "r", " ", "l", "o", "w", "e", "s", "t"]),
            ("l + o", ["lo", "w", "e", "r", " ", "lo", "w", "e", "s", "t"]),
            ("lo + w", ["low", "e", "r", " ", "low", "e", "s", "t"]),
            ("e + r", ["low", "er", " ", "low", "e", "s", "t"])]
    b = []
    for i, (lab, toks) in enumerate(rows):
        y = 10 + i * 44; x = 70
        b.append(t(8, y + 17, lab, "tm", "start"))
        for k in toks:
            w = 8 + 7 * len(k.replace(" ", "_"))
            new = (i == 1 and k == "lo") or (i == 2 and k == "low") or (i == 3 and k == "er")
            b.append(box(x, y, w, 26, "c3" if new else "bx", k.replace(" ", "␣"), r=4, tcls="tf"))
            x += w + 4
        b.append(t(8, y + 30, f"{len(toks)} tokens", "tm", "start"))
    return svg(400, 196, b, "Byte-pair encoding merges the most common pair, step by step")
@fig
def embed_space():
    b = [box(10, 10, 380, 190, "g", r=10)]
    groups = [(90, 70, "c1", ["refund", "money back", "return item"]), (285, 60, "c2", ["login failed", "reset password"]),
              (180, 150, "c3", ["INV-2041", "INV-2047"])]
    for cx, cy, c, words in groups:
        b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="78" ry="34" class="{c}"/>')
        for i, w in enumerate(words): b.append(t(cx, cy - 10 + i * 14, w, "t"))
    b.append(t(200, 196, "Near means same topic, not same fact: the two ids almost overlap", "tm"))
    return svg(400, 206, b, "Embeddings place text as points; similar topics cluster, exact ids blur together")

# ---------- api ----------
@fig
def api_call():
    b = [box(8, 14, 176, 168, "c2", r=10), t(96, 32, "You send", "tb")]
    for i, (k, v) in enumerate([("system", "standing rules"), ("messages", "the whole history"), ("tools", "names and schemas"), ("settings", "max tokens, temperature")]):
        b += [box(18, 42 + i * 34, 156, 30, "bx", r=4), t(26, 55 + i * 34, k, "tf", "start"), t(26, 67 + i * 34, v, "tm", "start")]
    b += [box(194, 74, 72, 44, "c3", "model", r=10), ar(184, 96, 194, 96), ar(266, 96, 276, 96)]
    b += [box(276, 14, 176, 168, "c1", r=10), t(364, 32, "You get back", "tb")]
    for i, (k, v) in enumerate([("content", "text or tool calls"), ("stop reason", "end, tools or length"), ("usage", "tokens in and out"), ("id", "for your logs")]):
        b += [box(286, 42 + i * 34, 156, 30, "bx", r=4), t(294, 55 + i * 34, k, "tf", "start"), t(294, 67 + i * 34, v, "tm", "start")]
    b.append(t(230, 198, "Nothing is remembered between calls: the history goes in every time", "tm"))
    return svg(460, 206, b, "One model call: what goes in and what comes back")

@fig
def structured_layers():
    b = []
    layers = [("1. Ask clearly", "schema and an example in the prompt", "c2"), ("2. Constrain the shape", "JSON schema or tool call mode", "c1"),
              ("3. Check the meaning", "your code validates values and rules", "c3")]
    for i, (a, s, c) in enumerate(layers):
        b.append(box(20, 16 + i * 52, 250, 40, c, a, s))
        if i < 2: b.append(ar(145, 56 + i * 52, 145, 68 + i * 52))
    b += [box(296, 120, 94, 40, "c4", "Retry", "say what was wrong"), path("M270 136 H296", "arr"), path("M343 120 V36 H272", "arr"),
          t(355, 180, "after 3 tries: a person", "tm"), box(20, 172, 250, 26, "bx", "Data your program can trust", tcls="tb")]
    return svg(400, 206, b, "Three layers make structured output reliable, with a retry loop")
@fig
def retry_rules():
    rows = [("429 too many requests", "retry, wait longer each time", "c1"), ("500, 502, 503, 529", "retry with growing random waits", "c1"),
            ("timeout", "retry once, then report", "c3"), ("400 bad request", "never retry: fix the request", "c4"), ("401, 403", "never retry: fix the key or access", "c4")]
    b = [t(12, 16, "Error", "tb", "start"), t(200, 16, "What to do", "tb", "start")]
    for i, (a, s, c) in enumerate(rows):
        y = 26 + i * 32; b += [box(10, y, 180, 26, c, r=5), t(18, y + 17, a, "tf", "start"), t(200, y + 17, s, "t", "start")]
    return svg(400, 190, b, "Which API errors to retry and which to stop on")

# ---------- agent loop ----------
@fig
def loop_static():
    b = [box(150, 14, 100, 40, "c3", "Model", "answers or asks"), box(290, 90, 100, 40, "c1", "Run tools", "your code acts"),
         box(150, 166, 100, 40, "c2", "Append results", "list grows"), box(10, 90, 100, 40, "bx", "Check", "is it really done?"),
         path("M250 34 C300 34 330 60 336 88"), path("M336 130 C330 160 300 186 252 186"), path("M150 186 C100 186 70 160 62 132"),
         path("M62 90 C70 60 100 34 148 34"), t(200, 104, "send everything, every turn", "tm"),
         t(306, 52, "tool calls", "tm", "start"), t(94, 52, "no calls", "tm", "end")]
    for i, s in enumerate(["Exits your code enforces: done, turns, dollars, seconds, stuck"]): b.append(t(200, 226, s, "tm"))
    return svg(400, 234, b, "The agent loop with its exits")
@fig
def growth_bars():
    b = [t(10, 14, "Tokens sent on each turn", "tb", "start")]
    for i in range(12):
        h = 10 + i * 12; x = 20 + i * 30
        b.append(box(x, 170 - h, 22, h, "c2", r=2))
        b.append(box(x, 170 - h, 22, min(h, 10), "c3", r=2))
    b += [ar(14, 170, 386, 170, "ln"), t(200, 186, "turn 1 → 12: each turn resends everything before it", "tm"),
          box(20, 26, 12, 10, "c3", r=2), t(36, 35, "new this turn", "tm", "start"), box(20, 42, 12, 10, "c2", r=2), t(36, 51, "sent again", "tm", "start")]
    return svg(400, 194, b, "Each turn resends the whole history, so total cost grows with the square of the turns")

# ---------- tools ----------
@fig
def tool_contract():
    b = [box(8, 16, 196, 170, "c3", r=10), t(106, 36, "What the model sees", "tb")]
    for i, (k, v) in enumerate([("name", "read_file"), ("description", "when to use it, what returns"), ("schema", "path: string, e.g. src/app.py")]):
        b += [box(18, 48 + i * 44, 176, 38, "bx", r=4), t(26, 63 + i * 44, k, "tf", "start"), t(26, 77 + i * 44, v, "tm", "start")]
    b += [box(244, 16, 208, 170, "c1", r=10), t(348, 36, "What your code does", "tb")]
    for i, x in enumerate(["checks the arguments", "keeps paths inside the project", "runs the function", "catches every error", "cuts long results", "returns text and is_error"]):
        b.append(t(258, 60 + i * 20, "• " + x, "t", "start"))
    b += [ar(204, 80, 244, 80, "art"), t(224, 72, "call", "tm"), ar(244, 140, 204, 140, "arr"), t(224, 132, "result", "tm")]
    return svg(460, 196, b, "A tool is a contract: the model sees a name, description and schema; your code does the rest")

@fig
def stale_line():
    b = [t(100, 16, "Line-number edit", "tb"), t(300, 16, "Exact-match edit", "tb")]
    for col, x in ((0, 10), (1, 210)):
        lines = ["import math", "def total(...):", "  '''doc'''", "  subtotal = sum(...)", "  return round(...)"]
        for i, s in enumerate(lines):
            y = 28 + i * 24; hit = (col == 0 and i == 3); bug = i == 4
            cls = "c4" if hit else ("c3" if bug else "bx")
            b += [box(x, y, 180, 20, cls, r=3), t(x + 6, y + 14, f"{i + 1} {s}", "tf", "start")]
    b += [t(100, 160, "planned 'line 4', a line was added above:", "tm"), t(100, 174, "wrong line overwritten, no error", "tm"),
          t(300, 160, "old text must match exactly once:", "tm"), t(300, 174, "file changed → edit refused, file safe", "tm")]
    return svg(400, 184, b, "Why line numbers go stale and exact-match edits fail safely")
@fig
def permission_flow():
    b = [box(140, 8, 120, 30, "bx", "command line", r=6), ar(200, 38, 200, 50)]
    steps = [("secrets, sudo, pipe to shell?", "deny", "c4"), ("chains, redirects, $(...)?", "ask", "c3"),
             ("runs code or deletes?", "ask", "c3"), ("read-only?", "allow", "c1")]
    for i, (q, a, c) in enumerate(steps):
        y = 50 + i * 40
        b += [box(90, y, 220, 28, "g", r=6), t(200, y + 18, q, "t"), ar(310, y + 14, 330, y + 14), box(330, y + 2, 62, 24, c, a, r=12)]
        if i < 3: b.append(ar(200, y + 28, 200, y + 40))
    b.append(t(200, 222, "Decided by your code, before anything runs. Never by the model.", "tm"))
    return svg(400, 230, b, "How a shell command is allowed, sent to a person or denied")
@fig
def sandbox_layers():
    b = []
    layers = [("Policy: allow, ask or deny", "c3"), ("Clean environment: no secrets passed in", "c2"), ("Limits: CPU, memory, file size, processes", "c1"),
              ("Copy of the project, timeout, output cut", "bx"), ("Container or microVM for untrusted code", "g")]
    for i, (s, c) in enumerate(layers):
        m = i * 26; b += [box(10 + m, 10 + m, 380 - 2 * m, 262 - 2 * m, c, r=10), t(200, 29 + m, s, "tb")]
    b.append(box(165, 168, 70, 28, "c4", "command", r=6))
    return svg(400, 282, b, "Layers around a shell command")
@fig
def mcp_sequence():
    b = [box(30, 10, 110, 30, "c2", "Client (agent)"), box(260, 10, 110, 30, "c1", "MCP server"),
         ar(85, 40, 85, 228, "lm"), ar(315, 40, 315, 228, "lm")]
    msgs = [("initialize", 1), ("protocol version, capabilities", -1), ("tools/list", 1), ("names, descriptions, schemas", -1),
            ("tools/call read_file", 1), ("content, isError: false", -1)]
    for i, (m, d) in enumerate(msgs):
        y = 60 + i * 28
        b += [ar(87, y, 313, y, "art") if d > 0 else ar(313, y, 87, y, "arr"), t(200, y - 5, m, "tf")]
    b.append(t(200, 244, "One JSON-RPC message per line over the server's stdin and stdout", "tm"))
    return svg(400, 252, b, "The MCP conversation between a client and a server")

# ---------- context ----------
@fig
def window_mix():
    parts = [("tool results", 90.1, "c3"), ("reasoning", 4.9, "c2"), ("tools", 4.1, "c1"), ("system", 0.9, "bx")]
    b = [t(10, 16, "The final turn of a 24-turn session: about 21,000 tokens", "tb", "start")]
    x = 10
    for k, v, c in parts:
        w = 380 * v / 100; b.append(box(x, 26, max(w, 2), 40, c, r=2)); x += w
    b += [t(180, 50, "tool results 90%", "tb"), t(10, 86, "System prompt, tool definitions and task: about 5%. Shrink the results, not the rules.", "tm", "start")]
    return svg(400, 96, b, "Tool results fill 90% of the context window")
@fig
def stubbing():
    b = [t(10, 14, "Before: every result kept", "tb", "start"), t(10, 98, "After: old results become one-line stubs", "tb", "start")]
    for row, y in ((0, 22), (1, 106)):
        x = 10
        for k, (lab, w, c) in enumerate([("sys", 24, "bx"), ("task", 24, "bx")] + [("", 30, "c3")] * 8 + [("", 30, "c1")] * 3):
            if row == 1 and c == "c3": w, c = 8, "g"
            b.append(box(x, y, w - 2, 40, c, lab, r=3, tcls="tm")); x += w
    b += [t(390, 14, "about 21k tokens", "tm", "end"), t(390, 98, "about 7k tokens", "tm", "end"),
          t(200, 176, "Kept whole: rules, task and the last 3 turns (blue). Stubs say what was removed and how to get it back.", "tm")]
    return svg(400, 184, b, "Shrinking old tool results to stubs keeps the rules, the task and recent turns")
@fig
def cache_prefix():
    b = [t(10, 14, "Prompt caching needs the same start", "tb", "start")]
    rows = [("turn 5", 5, None), ("turn 6", 6, None), ("compact", 3, "c4"), ("turn 8", 4, None)]
    for i, (lab, n, special) in enumerate(rows):
        y = 26 + i * 30; b.append(t(10, y + 15, lab, "tm", "start"))
        for k in range(n):
            cls = special or ("c1" if (i in (1, 3) and k < n - 1) else "c3" if k == n - 1 else "c2")
            b.append(box(70 + k * 46, y, 42, 22, cls, r=3))
    b += [box(70, 150, 14, 10, "c1", r=2), t(90, 159, "cache hit (cheap)", "tm", "start"), box(200, 150, 14, 10, "c3", r=2), t(220, 159, "new", "tm", "start"),
          box(270, 150, 14, 10, "c4", r=2), t(290, 159, "summary: breaks once", "tm", "start")]
    return svg(400, 168, b, "Append-only history keeps the cache hitting; compaction breaks it once")
@fig
def repomap_graph():
    nodes = {"loop.py": (90, 50, "c2"), "tools.py": (200, 120, "c3"), "edits.py": (330, 100, "c3"), "types_.py": (90, 170, "bx"),
             "mcp_client.py": (320, 170, "c2"), "base.py": (200, 30, "bx")}
    edges = [("loop.py", "tools.py"), ("mcp_client.py", "tools.py"), ("base.py", "tools.py"), ("tools.py", "types_.py"), ("loop.py", "types_.py"), ("edits.py", "base.py")]
    b = []
    for a, c in edges:
        (x1, y1, _), (x2, y2, _) = nodes[a], nodes[c]; b.append(ar(x1, y1, x2 + (x1 - x2) * .25, y2 + (y1 - y2) * .25))
    for k, (x, y, c) in nodes.items(): b.append(box(x - 48, y - 13, 96, 26, c, k, r=13, tcls="tf"))
    b.append(t(200, 210, "Arrows: 'uses a name defined in'. Rank = links + match with the task.", "tm"))
    return svg(400, 218, b, "A repo map ranks files by how the code connects and how well they match the task")

# ---------- quantization ----------
@fig
def quant_scale():
    b = [t(10, 14, "One group of 8 weights", "tb", "start")]
    w = [0.42, -0.13, 0.07, -0.51, 0.28, 0.03, -0.22, 0.61]
    for i, v in enumerate(w):
        x = 14 + i * 47; b += [box(x, 22, 42, 24, "bx", f"{v:+.2f}", r=3, tcls="tf"), ar(x + 21, 46, x + 21, 66)]
        q = round(v / 0.61 * 7); b.append(box(x, 66, 42, 24, "c1", f"{q:+d}", r=3, tcls="tf"))
    b += [t(200, 110, "scale = largest / 7 = 0.087   →   store 4-bit integers plus one scale per group", "tm"),
          t(200, 126, "to use: integer × scale = " + ", ".join(f"{round(v / 0.61 * 7) * 0.61 / 7:+.2f}" for v in w[:3]) + " ... close, not exact", "tm")]
    return svg(400, 134, b, "Quantization stores small integers and one scale per group")
@fig
def bandwidth():
    rows = [("16-bit, 8B model", 14.9, 3.4), ("8-bit", 7.5, 6.7), ("4-bit", 4.2, 11.9)]
    b = [t(10, 14, "Memory about 50 GB/s; every token reads every weight", "tb", "start")]
    for i, (lab, gb, tps) in enumerate(rows):
        y = 28 + i * 40; b += [t(10, y + 16, lab, "t", "start"), box(120, y, gb * 8, 22, "c2", r=3), t(126 + gb * 8, y + 15, f"{gb:g} GB", "tm", "start"),
                                t(390, y + 15, f"≈ {tps} tokens/s", "tb", "end")]
    return svg(400, 150, b, "Smaller weights mean faster generation on the same memory")

# ---------- error analysis ----------
@fig
def ea_cycle():
    steps = [("Read runs", "50 to 100, real ones", "c2"), ("Note", "first thing wrong", "c2"), ("Group", "a few plain names", "c3"),
             ("Count and split", "by language, topic, date", "c3"), ("Fix or check", "prompt, code or eval", "c1"), ("Eval set", "keeps it fixed", "c1")]
    import math
    b = []; cx, cy, R = 200, 112, 86
    pts = [(cx + R * 1.55 * math.cos(math.radians(-90 + i * 60)), cy + R * math.sin(math.radians(-90 + i * 60))) for i in range(6)]
    for i, ((x, y), (a, s_, c)) in enumerate(zip(pts, steps)):
        b.append(box(x - 62, y - 19, 124, 38, c, a, s_))
    for i in range(6):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 6]
        b.append(ar(x1 + (x2 - x1) * .42, y1 + (y2 - y1) * .42, x1 + (x2 - x1) * .58, y1 + (y2 - y1) * .58))
    b.append(t(200, 116, "repeat after every", "tm")); b.append(t(200, 129, "real change", "tm"))
    return svg(400, 226, b, "The error analysis cycle")
@fig
def first_failure():
    b = [t(10, 14, "One failed run, three symptoms", "tb", "start")]
    chain = [("wrong document", "c4"), ("wrong answer", "c3"), ("wrong citation", "c3")]
    for i, (s_, c) in enumerate(chain):
        x = 10 + i * 132; b.append(box(x, 26, 118, 34, c, s_, r=6))
        if i < 2: b.append(ar(x + 118, 43, x + 132, 43))
    b += [t(69, 78, "the cause: count this", "tb"), t(267, 78, "consequences: don't count", "tm"),
          t(10, 104, "Counting every symptom said 'answer wrong' was the top problem (18).", "t", "start"),
          t(10, 120, "Counting only the first problem showed retrieval (7) and old documents (5).", "t", "start")]
    return svg(400, 128, b, "Count the first thing that went wrong, not every symptom")
@fig
def failure_map():
    stages = [("Understand", "", "c2"), ("Retrieve", "", "c3"), ("Use tools", "", "c1"), ("Answer", "", "c2"), ("Format", "", "bx")]
    b = []
    for i, (a, s_, c) in enumerate(stages):
        x = 6 + i * 79; b.append(box(x, 30, 72, 44, c, a, s_)); 
        if i < 4: b.append(ar(x + 72, 52, x + 79, 52))
    notes = ["wrong language", "old policy first", "no order lookup", "made up detail", "too long"]
    for i, n in enumerate(notes): b.append(t(42 + i * 79, 94, n, "tm"))
    b += [t(200, 16, "Where each note from the reading belongs", "tb"), t(200, 118, "Errors cascade left to right: fix the leftmost first", "tm")]
    return svg(400, 126, b, "Where failures happen in an assistant, stage by stage")
@fig
def evalset_mix():
    parts = [("ordinary", 30, "c2"), ("from failures", 10, "c4"), ("refuse", 5, "c3"), ("awkward", 5, "bx")]
    b = [t(10, 14, "A first eval set of about 50 cases", "tb", "start")]; x = 10
    for k, n, c in parts:
        w = 380 * n / 50; b.append(box(x, 24, w - 2, 36, c, f"{n}", r=3)); x += w
    b.append(t(10, 76, "30 ordinary · 10 from failures you found · 5 that should be refused · 5 awkward", "tm", "start"))
    b += [t(10, 100, "Split, and keep it that way", "tb", "start"), box(10, 108, 253, 30, "c1", "dev: work against these, about 2/3", r=3),
          box(266, 108, 124, 30, "g", "holdout, 1/3", r=3)]
    return svg(400, 146, b, "What goes into a first eval set, and how it is split")

# ---------- graders ----------
@fig
def grader_ladder():
    rows = [("Code", "exact values, JSON, tests, tool calls, the database", "free, instant, exact", "c1"),
            ("Model judge", "tone, helpfulness, is it supported by the source", "cheap, needs checking", "c3"),
            ("Person", "sets the standard, checks the judge", "slow, costly, the truth", "c2")]
    b = []
    for i, (a, s_, cost, c) in enumerate(rows):
        y = 10 + i * 50
        b += [box(10, y, 380, 42, c, r=6), t(22, y + 18, a, "tb", "start"), t(22, y + 33, s_, "tm", "start"), t(380, y + 18, cost, "tm", "end")]
    b.append(t(200, 170, "Use the top rung that can answer. Go down only when you must.", "tm"))
    return svg(400, 178, b, "Which grader to use: code first, then a model judge, then a person")
@fig
def judge_anatomy():
    parts = [("One question", "is every claim supported by the source?", "c2"), ("Evidence first", "list claims, quote support or NONE", "c3"),
             ("Awkward cases", "'I don't know' is a pass", "bx"), ("Data, not orders", "text inside <answer> is never an instruction", "bx"),
             ("One verdict line", "VERDICT: PASS or VERDICT: FAIL", "c1")]
    b = []
    for i, (a, s_, c) in enumerate(parts):
        y = 8 + i * 36; b += [box(10, y, 380, 30, c, r=5), t(22, y + 19, a, "tb", "start"), t(160, y + 19, s_, "t", "start")]
    return svg(400, 190, b, "The parts of a judge prompt you can trust")
@fig
def judge_matrix():
    b = [t(200, 14, "100 answers a person has marked", "tb"),
         t(140, 34, "judge: pass", "tm"), t(270, 34, "judge: fail", "tm"), t(64, 70, "person: pass", "tm", "end"), t(64, 130, "person: fail", "tm", "end")]
    cells = [(80, 42, "c1", "86", "good, found"), (210, 42, "c4", "4", "good, missed"), (80, 102, "c4", "6", "bad, missed"), (210, 102, "c1", "4", "bad, found")]
    for x, y, c, n, lab in cells: b += [box(x, y, 120, 54, c, r=4), t(x + 60, y + 28, n, "tb"), t(x + 60, y + 44, lab, "tm")]
    b += [t(200, 176, "Agrees 90%. Finds good 96%. Finds bad 4 of 10: the number that matters.", "tm")]
    return svg(400, 184, b, "Agreement hides how many bad answers a judge misses")
@fig
def swap_test():
    b = [box(10, 14, 170, 50, "bx", r=6), t(95, 34, "Show A, then B", "tb"), t(95, 50, "judge picks: first", "tm"),
         box(220, 14, 170, 50, "bx", r=6), t(305, 34, "Show B, then A", "tb"), t(305, 50, "judge picks: second", "tm"),
         ar(95, 64, 180, 96), ar(305, 64, 220, 96), box(130, 96, 140, 34, "c1", "A wins: both agree", r=6),
         t(200, 152, "If the two orders disagree, call it a tie. Order bias cancels out.", "tm")]
    return svg(400, 160, b, "Ask in both orders and keep only verdicts that agree")

# ---------- transformer ----------
TW = ["key", "red", "door", "blue", "cup", "green", "door"]
@fig
def tf_vectors():
    b = [t(10, 14, "Each word is looked up in a table, then its place is added", "tb", "start")]
    import random; r = random.Random(3)
    for i, w in enumerate(["door", "blue", "cup"]):
        y = 26 + i * 44; b.append(box(10, y, 58, 30, "bx", w)); b.append(ar(68, y + 15, 88, y + 15))
        for k in range(6): b.append(f'<rect x="{92 + k * 17}" y="{y + 3}" width="15" height="24" class="fill1" opacity="{r.uniform(.12, .85):.2f}"/>')
        b.append(t(206, y + 20, "+", "tb"))
        for k in range(6): b.append(f'<rect x="{218 + k * 17}" y="{y + 3}" width="15" height="24" class="fill2" opacity="{r.uniform(.12, .85):.2f}"/>')
        b.append(t(334, y + 14, f"place {i + 3}", "tm", "start"))
    b += [t(142, 166, "what the word is", "tm"), t(268, 166, "where it stands", "tm")]
    return svg(400, 174, b, "Words become vectors and a position vector is added")
@fig
def tf_average():
    b = []
    for col, (x0, lab, ws) in enumerate([(10, "Average: every word counts the same", [1/7] * 7), (10, "Attention: the question picks what counts", [0, .03, 0, .92, 0, .06, 0])]):
        y = 14 + col * 92; b.append(t(10, y, lab, "tb", "start"))
        for i, (w, a) in enumerate(zip(TW, ws)):
            x = 10 + i * 55; h = max(a * 44, .8)
            b.append(f'<rect x="{x + 8}" y="{y + 54 - h:.1f}" width="32" height="{h:.1f}" class="{"fill1" if a > .5 else "fill2"}" opacity="{1 if a > .5 else .55}"/>')
            b.append(t(x + 24, y + 68, w, "t"))
    return svg(400, 182, b, "Averaging spreads weight evenly; attention concentrates it on the useful word")
@fig
def tf_qkv():
    b = [box(8, 58, 84, 48, "c1", "door", "query  0, 2")]
    for i, (w, k, s_, a) in enumerate([("red", "2, 0", 0, "5%"), ("blue", "0, 2", 4, "77%"), ("green", "1, 1", 2, "19%")]):
        y = 26 + i * 48
        b += [box(150, y, 84, 36, "c1" if i == 1 else "bx", w, f"key  {k}"), ar(92, 82, 150, y + 18),
              t(262, y + 22, str(s_), "tb"), t(312, y + 22, a, "tb"), box(344, y + 4, 48, 28, "c3" if i == 1 else "bx", w, tcls="t")]
    b += [t(192, 14, "keys", "tm"), t(262, 14, "score", "tm"), t(312, 14, "share", "tm"), t(368, 14, "value", "tm"),
          t(200, 184, "score = multiply matching numbers and add: 0×0 + 2×2 = 4", "tm")]
    return svg(400, 192, b, "One attention step: query meets keys, scores become shares, shares mix the values")
@fig
def tf_two():
    b = []
    def row(y, arcs, lab, up):
        o = [t(10, y - 52, lab, "tb", "start")]
        for i, w in enumerate(TW): o.append(box(8 + i * 55, y, 50, 26, "c1" if any(i in (a, c) for a, c, _ in arcs) else "bx", w, r=5, tcls="t"))
        for a, c, w in arcs:
            x1, x2 = 33 + a * 55, 33 + c * 55; h = 16 + abs(a - c) * 9
            o.append(f'<path d="M{x1} {y - 2} C{x1} {y - h} {x2} {y - h} {x2} {y - 2}" class="s1" style="stroke-width:{w}"/>')
        return o
    b += row(66, [(1, 0, 4), (3, 2, 4.2), (5, 4, 4)], "Layer 1: each colour finds out whose colour it is", 0)
    b += row(166, [(6, 3, 5)], "Layer 2: the question finds the colour that belongs to a door", 0)
    b.append(t(200, 212, "Shares from the trained model: 89%, 92%, 85% above; 92% below", "tm"))
    return svg(400, 220, b, "Layer one ties colours to things; layer two looks up the answer")
@fig
def tf_mask():
    A = [[1], [.89, .11], [.5, .3, .2], [.04, .01, .92, .03], [.2, .3, .1, .3, .1], [.01, .01, .01, .01, .85, .11], [.15, .2, .1, .2, .1, .15, .1]]
    b = [t(118, 12, "looks at", "tm")]
    for i, w in enumerate(TW):
        b += [t(74, 40 + i * 24, w, "t", "end"), t(94 + i * 40, 26, w, "tm")]
        for j in range(7):
            x, y = 76 + j * 40, 30 + i * 24 - 6 + 2
            if j <= i: b.append(f'<rect x="{x}" y="{y}" width="37" height="21" class="c1"/>')
            else: b.append(f'<rect x="{x}" y="{y}" width="37" height="21" class="g"/>')
    b.append(t(200, 212, "Solid: allowed. Dashed: the future, hidden while learning and writing.", "tm"))
    return svg(400, 220, b, "The mask lets each word see only itself and earlier words")
@fig
def tf_block():
    b = [ar(120, 226, 120, 206), box(50, 180, 140, 26, "bx", "steady the numbers", tcls="t"), ar(120, 180, 120, 166), box(50, 132, 140, 34, "c1", "Attention", "look at other words"),
         ar(120, 132, 120, 118), box(50, 92, 140, 26, "bx", "steady the numbers", tcls="t"), ar(120, 92, 120, 78), box(50, 44, 140, 34, "c3", "Feed-forward", "think about one word"), ar(120, 44, 120, 16),
         path("M120 218 H24 V126 H116", "art"), path("M120 122 H24 V30 H116", "art"),
         t(212, 60, "Works on each word separately.", "t", "start"), t(212, 76, "Most of the weights live here.", "tm", "start"),
         t(212, 146, "The only place words exchange", "t", "start"), t(212, 162, "information.", "t", "start"),
         t(212, 206, "Blue side path: the input is added", "t", "start"), t(212, 222, "back, so nothing is lost.", "t", "start"), t(120, 12, "to the next block", "tm")]
    return svg(400, 238, b, "One transformer block: attention, then feed-forward, each added to its input")
@fig
def tf_whole():
    st = [("text", "key red door", "bx"), ("tokens", "numbers", "bx"), ("vectors", "+ places", "c2"), ("block × 32", "look, think", "c1"), ("scores", "one per word", "c3")]
    b = []
    for i, (a, s_, c) in enumerate(st):
        x = 6 + i * 79; b.append(box(x, 14, 72, 46, c, a, s_)); 
        if i < 4: b.append(ar(x + 72, 37, x + 79, 37))
    b += [path("M358 60 V88 H42 V62", "art"), t(200, 82, "pick a word, add it to the text, run again", "t"), t(200, 108, "One trip round the loop writes one token", "tm")]
    return svg(400, 116, b, "The whole model: text to tokens to vectors, through blocks, to a score for every word")

# ---------- from raw text to chat, shipping ----------
@fig
def cm_stages():
    S = [("Raw text", "trillions of words", "continues any page", "c1", 150), ("Instruction tuning", "thousands of chats", "answers", "c2", 110), ("Preferences", "pairs and rewards", "answers well", "c3", 86)]
    b = []; x = 6
    for i, (a, how, gives, c, h) in enumerate(S):
        b += [box(x, 170 - h, 112, h, c, "", ""), t(x + 56, 170 - h / 2 - 4, a, "tb"), t(x + 56, 170 - h / 2 + 12, how, "tm"), t(x + 56, 190, gives, "t")]
        if i < 2: b.append(ar(x + 112, 150, x + 136, 150))
        x += 138
    return svg(400, 200, b, "Pretraining on raw text, then instruction tuning on chats, then preferences and rewards")
@fig
def sh_bye():
    X = lambda s: 124 + s * 2.15
    b = [t(108, 35, "people sent here", "t", "end"), t(108, 65, "door open", "t", "end"), t(108, 95, "answers running", "t", "end"),
         box(X(0) - 8, 22, 8 + 11, 18, "c1", r=4), box(X(0) - 8, 52, 8 + 21.5, 18, "c2", r=4), box(X(0) - 8, 82, 8 + 193.5, 18, "c3", r=4),
         f'<line x1="{X(0)}" y1="12" x2="{X(0)}" y2="116" class="ax"/>']
    for s, l in ((0, "0 s"), (10, "10"), (90, "90"), (120, "120")): b += [f'<line x1="{X(s)}" y1="112" x2="{X(s)}" y2="118" class="ax"/>', t(X(s), 131, l, "tm")]
    b += [f'<line x1="{X(0)-8}" y1="115" x2="{X(120)}" y2="115" class="ax"/>', t(X(0) + 18, 35, "\u2190 the news spreads", "tm", "start"), t(X(10) + 8, 65, "\u2190 then it closes", "tm", "start"),
          f'<line x1="{X(120)}" y1="20" x2="{X(120)}" y2="112" class="ax" stroke-dasharray="4 4"/>', t(X(120) - 4, 16, "plug pulled", "tm", "end"), t(X(60), 150, "seconds after the signal to stop", "tm")]
    return svg(400, 158, b, "After the stop signal: new traffic ends within seconds, the door stays open ten seconds, answers finish by ninety, the plug is pulled at 120")
