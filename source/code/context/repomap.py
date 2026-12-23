"""A repo map: every file's classes and functions with their signatures, ranked by how the code connects."""
import ast, math, pathlib, re

# region parse
def symbols(path):
    """Definitions (with one-line signatures) and the names this file uses."""
    tree = ast.parse(path.read_text())
    defs, uses = [], set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
            if isinstance(node, ast.ClassDef):
                defs.append((node.name, f"class {node.name}"))
            else:
                args = ", ".join(a.arg for a in node.args.args)
                defs.append((node.name, f"def {node.name}({args})"))
        elif isinstance(node, ast.Name):
            uses.add(node.id)
        elif isinstance(node, ast.Attribute):
            uses.add(node.attr)
    return defs, uses
# endregion

# region rank
def rank(files, query, rounds=30, damping=0.85):
    """PageRank over 'file A uses a name defined in file B', personalised towards files that match the query."""
    info = {f: symbols(f) for f in files}
    defined_in = {}
    for f, (defs, _) in info.items():
        for name, _ in defs:
            defined_in.setdefault(name, set()).add(f)
    edges = {f: [g for name in uses for g in defined_in.get(name, ()) if g != f] for f, (_, uses) in info.items()}
    stem = lambda w: w[:5]                         # crude stemming: "refuses" and "refusal" both become "refus"
    stop = {"the", "and", "when", "should", "with", "that", "this", "from", "into", "agent"}
    words = {stem(w) for w in re.findall(r"[a-z]+", query.lower()) if len(w) > 3 and w not in stop}
    def vocab(f):
        tree = ast.parse(f.read_text())
        doc = " ".join(ast.get_docstring(n) or "" for n in ast.walk(tree)
                       if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)))
        text = f.stem + " " + " ".join(n for n, _ in info[f][0]) + " " + doc
        text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text).replace("_", " ").lower()
        return {stem(w) for w in re.findall(r"[a-z]+", text)}
    have = {f: vocab(f) for f in files}
    rare = {w: math.log(len(files) / (1 + sum(w in have[f] for f in files))) + 1 for w in words}
    seed = {f: sum(rare[w] for w in words & have[f]) for f in files}   # rare words count for more
    total = sum(seed.values()) or len(files)
    seed = {f: (v / total if sum(seed.values()) else 1 / len(files)) for f, v in seed.items()}
    score = dict(seed)
    for _ in range(rounds):
        new = {f: (1 - damping) * seed[f] for f in files}
        for f, outs in edges.items():
            for g in outs:
                new[g] += damping * score[f] / len(outs)
        score = new
    final = {f: score[f] + 2 * seed[f] for f in files}      # links matter, but so does matching the task
    return sorted(files, key=lambda f: -final[f]), info, final
# endregion

# region render
def render(order, info, root, budget):
    """Add files in rank order while the map stays under the token budget."""
    lines = []
    for f in order:
        block = [f"{f.relative_to(root)}:"] + [f"    {sig}" for _, sig in info[f][0]]
        if len("\n".join(lines + block)) // 4 > budget:
            break
        lines += block
    return "\n".join(lines)
# endregion

if __name__ == "__main__":
    # region demo
    root = pathlib.Path(__file__).resolve().parent.parent                 # this book's own code
    files = sorted(p for d in ("agent_loop", "toolbox") for p in (root / d).glob("*.py")
                   if not p.name.startswith(("test_", "exercises")))
    raw = sum(len(f.read_text()) for f in files) // 4
    for q in ("the edit tool should refuse an ambiguous match", "stop a run that goes over its budget"):
        order, info, score = rank(files, q)
        m = render(order, info, root, budget=220)
        print(f"Task: {q}\nTop files: {', '.join(f.name for f in order[:3])}")
        print(f"Map: {len(m) // 4} tokens instead of {raw:,} for all {len(files)} files\n")
    print(m)
    # endregion
