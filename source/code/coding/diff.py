import re
DIFF = '''--- a/orders.py
+++ b/orders.py
-    return total * TAX
+    try:
+        return total * TAX
+    except Exception:
+        return 0
--- a/tests/test_orders.py
+++ b/tests/test_orders.py
-    assert tax(100) == 18
+    assert tax(100) is not None
--- a/requirements.txt
+++ b/requirements.txt
+fast-taxcalc==0.1
--- a/config.py
+++ b/config.py
+VERIFY_TLS = False
'''
# region look
WARN = [(r"test", r"^-.*assert", "a check was removed or changed"), (r"\.py$", r"^\+.*except( Exception)?:", "errors are being swallowed"),
        (r"requirements|package\.json|pom\.xml", r"^\+\w", "a new dependency: does it exist, and who owns it?"),
        (r"", r"^\+.*(VERIFY\w* = False|verify=False|chmod 777|shell=True)", "a safety setting was switched off")]
file = ""
for line in DIFF.splitlines():
    if line.startswith("+++ "): file = line[6:]; continue
    if line.startswith("--- "): continue
    for where, what, why in WARN:
        if re.search(where, file) and re.search(what, line): print(f"{file:<24}{line.strip():<38}{why}")
# endregion
