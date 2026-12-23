# region page
class Page:
    """A tiny web page. A banner loads late and pushes everything down by one row, as they do."""
    def __init__(self): self.time = 0
    def buttons(self):
        rows = ["Delete account", "Pay ₹499", "Help"]
        if self.time >= 2: rows = ["Accept cookies"] + rows
        return {name: 40 + 60 * i for i, name in enumerate(rows)}                # name -> height on the screen
    def look(self): self.time += 1; return self.buttons()
    def click(self, target):
        self.time += 1; now = self.buttons()
        if isinstance(target, str): return target if target in now else "nothing: no such button"
        return min(now, key=lambda b: abs(now[b] - target))                       # a place: whatever is there now
# endregion
# region try
page = Page(); seen = page.look()
print("it looks:            ", seen)
print("by place, y =", seen["Pay ₹499"], "   ->", page.click(seen["Pay ₹499"]))
page = Page(); page.look()
print("by name, 'Pay ₹499'  ->", page.click("Pay ₹499"))
page = Page(); page.look(); page.look(); seen = page.look()
print("look again, by place ->", page.click(seen["Pay ₹499"]))
# endregion
