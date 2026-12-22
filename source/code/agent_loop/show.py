"""Prints a run in a compact, readable form."""
def printer(kind, *a):
    if kind == "model":
        r = a[0]
        print(f"model  {r.text or '(no text)'}" + ("  [cut off]" if r.stop == "length" else ""))
    elif kind == "tool":
        c, r = a
        args = ", ".join(f"{k}={str(v)[:34]!r}" for k, v in c.args.items())
        lines = r.text.splitlines() or [""]
        more = f"  (+{len(lines)-1} lines)" if len(lines) > 1 else ""
        print(f"  call {c.name}({args})\n   {'ERR' if r.is_error else 'ok '} {lines[0]}{more}")
    elif kind == "check": print("check  FAILED:", a[0].splitlines()[0])
    elif kind == "stop": print("STOP  ", a[0])
