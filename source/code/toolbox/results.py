"""Results and errors that tell the model what to do next."""
import difflib, pathlib
from base import Call, Tool, execute, make_repo

# region read
def project_reader(root, page=40):
    root = pathlib.Path(root).resolve()
    files = sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())

    def read_file(path, offset=1):
        full = (root / path).resolve()
        if not full.is_relative_to(root):
            raise PermissionError(f"{path} is outside the project")
        if not full.is_file():
            close = difflib.get_close_matches(path, files, n=3, cutoff=0.5)
            hint = f" Did you mean: {', '.join(close)}?" if close else " Call list_files to see what exists."
            raise FileNotFoundError(f"No file '{path}'.{hint}")
        lines = full.read_text().splitlines()
        if offset < 1 or offset > max(len(lines), 1):
            raise ValueError(f"offset must be between 1 and {len(lines)}")
        chunk = lines[offset - 1: offset - 1 + page]
        body = "\n".join(f"{i:>4}  {s}" for i, s in enumerate(chunk, offset))
        end = offset + len(chunk) - 1
        more = f"\n[lines {offset}-{end} of {len(lines)}. Call again with offset={end + 1} for more.]" \
            if end < len(lines) else f"\n[end of file, {len(lines)} lines]"
        return body + more

    return Tool("read_file", "Read a text file inside the project, 40 numbered lines at a time. "
                "Returns where the page ends and how to get the next one; fails with close matches "
                "if the path is wrong.",
                {"path": ("string", "path from the project root, for example src/app.py"),
                 "offset": ("integer", "first line to show, for example 1")}, read_file, read_only=True)
# endregion

if __name__ == "__main__":
    root = make_repo()
    (pathlib.Path(root) / "notes.txt").write_text("\n".join(f"note {i}" for i in range(1, 101)))
    tools = {"read_file": project_reader(root)}
    for args in ({"path": "pricing.py", "offset": 1}, {"path": "pricng.py", "offset": 1},
                 {"path": "notes.txt", "offset": 1}, {"path": "notes.txt", "offset": 81}):
        r = execute(tools, Call("1", "read_file", args))
        out = r.text.splitlines()
        shown = out if len(out) <= 6 else out[:2] + ["   ..."] + out[-2:]
        print(f"read_file{args}  error={r.is_error}"); print("\n".join("  " + s for s in shown)); print()
