from urllib.parse import urlparse
# region guard
ALLOWED = {"rooms.ourshop.in"}
ASK_FIRST = ("pay", "send", "delete", "submit", "publish")
def decide(action):
    kind = action["do"]
    if kind == "open":
        host = urlparse(action["url"]).hostname or ""
        return "go" if host in ALLOWED else f"stop: {host} is not on the list"
    if kind == "type" and action.get("secret"): return "stop: a person types passwords"
    if kind == "click" and any(w in action["button"].lower() for w in ASK_FIRST): return f"ask the person: '{action['button']}' on {action['page']}?"
    return "go"
for a in ({"do": "open", "url": "https://rooms.ourshop.in/today"}, {"do": "click", "button": "Room 4, 3 pm", "page": "Rooms"},
          {"do": "open", "url": "https://rooms.ourshop.in.evil.example/login"}, {"do": "type", "text": "...", "secret": True},
          {"do": "click", "button": "Submit booking", "page": "Rooms"}, {"do": "click", "button": "Confirm", "page": "Transfer ₹50,000"}):
    print(f"{decide(a):<56}{ {k: v for k, v in a.items() if k != 'do'} }")
# endregion
