"""One search, or a model that searches in steps? The 'model' here is a fixed script, so the run is repeatable."""
from search import with_hints, PAGES
ORDERS = {"1042": {"item": "WX-300 headphones", "delivered": "12 days ago", "tag": "Final Sale"}}

# region tools
def search_help(q): i = with_hints(q)[0]; return f"{i}: {PAGES[i]}"
def get_order(n): return str(ORDERS.get(n, "no such order"))
TOOLS = {"search_help": search_help, "get_order": get_order}
# endregion

question = "Can I send back order 1042?"
print("one search:"); print("  ", search_help(question)); print("   -> 'Yes. Open Orders and print the label.'   WRONG\n")

# region loop
script = [("get_order", "1042"), ("search_help", "return Final Sale item"), None]     # what a model decided, step by step
print("search in steps:")
for call in script:
    if call is None: break
    name, arg = call
    print(f"   {name}({arg!r})\n      {TOOLS[name](arg)}")
print("   -> 'No. It was a Final Sale item, so only if it arrived faulty.'   RIGHT")
# endregion
