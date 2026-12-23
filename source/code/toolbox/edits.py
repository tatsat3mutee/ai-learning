"""Editing files: why line numbers go stale, and an edit that fails loudly and rolls back."""
import ast, pathlib
from base import make_repo

# region stale
def edit_by_line(text, line_no, new_line):
    lines = text.splitlines()
    lines[line_no - 1] = new_line
    return "\n".join(lines) + "\n"
# endregion

# region apply
class EditError(Exception):
    pass

def apply_edit(path, old, new):
    """Replace one exact block. Refuse ambiguity, explain near misses, and undo edits that break the syntax."""
    file = pathlib.Path(path)
    text = file.read_text()
    found = text.count(old) if old else 0
    if found == 0:
        loose = [l.strip() for l in old.strip().splitlines()]
        hits = [i for i, l in enumerate(text.splitlines(), 1) if loose and l.strip() == loose[0]]
        hint = f" A line like your first line exists at line {hits[0]}; check spaces and indentation." if hits \
            else " Read the file again; it may have changed since you last saw it."
        raise EditError(f"'old' was not found in {file.name}.{hint}")
    if found > 1:
        raise EditError(f"'old' matches {found} places in {file.name}. Include more surrounding lines.")
    updated = text.replace(old, new)
    if file.suffix == ".py":
        try:
            ast.parse(updated)
        except SyntaxError as e:
            raise EditError(f"Edit not applied: it would break {file.name} at line {e.lineno}: {e.msg}.")
    file.write_text(updated)
    return f"edited {file.name}: {len(old.splitlines())} line(s) replaced by {len(new.splitlines())}"
# endregion

if __name__ == "__main__":
    # region demo
    root = pathlib.Path(make_repo()); f = root / "pricing.py"
    original = f.read_text()
    bug = "    return round(subtotal - discount_percent, 2)"
    fix = "    return round(subtotal * (1 - discount_percent / 100), 2)"
    n = original.splitlines().index(bug) + 1
    print(f"1. The model read pricing.py and plans to replace line {n}.")
    f.write_text("import math\n" + original)                 # another edit adds a line first
    f.write_text(edit_by_line(f.read_text(), n, fix))
    now = f.read_text().splitlines()
    print(f"   Meanwhile a line was added at the top. The edit hit line {n} anyway.")
    print(f"   Overwritten: {'subtotal = sum(prices)' not in f.read_text()}   Bug still there: {bug in now}")
    f.write_text(original)
    tries = [("correct", bug, fix),
             ("wrong indentation", "        return round(subtotal - discount_percent, 2)", fix),
             ("ambiguous", "subtotal", "total_before_discount"),
             ("breaks syntax", bug, fix.rstrip(")"))]
    print("\n2. The same change as an exact-match edit, and three bad ones:")
    for label, old, new in tries:
        try:
            print(f"   {label:<18} ok: {apply_edit(f, old, new)}"); f.write_text(original)
        except EditError as e:
            print(f"   {label:<18} refused: {e}")
    print("\n   File unchanged after the refused edits:", f.read_text() == original)
    # endregion
