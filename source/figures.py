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
          t(200, 176, "Keep: rules, task, last 3 turns (green). Stubs say what was removed and how to get it back.", "tm")]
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
