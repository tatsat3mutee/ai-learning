import re
source = "Items may be returned within 30 days of delivery. Refunds are paid to the original card."
answers = ["You have 30 days from delivery to return it.",
           "You have 60 days from delivery to return it.",
           "Return it within 30 days and the refund reaches your card in 2 days."]

for a in answers:
    made_up = [n for n in re.findall(r"\d+", a) if n not in re.findall(r"\d+", source)]
    print("OK     " if not made_up else f"STOP {made_up}", a)
