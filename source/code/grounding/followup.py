import sys; sys.path.insert(0, "retrieval")
from search import with_hints
# region follow
chats = [("I paid with a gift voucher.", "When do I get it back?", "When is a gift voucher payment refunded?")]
for before, said, full in chats:                                 # full: what a small model writes after reading the whole chat
    print(f"customer: {before}\ncustomer: {said:<48} finds {with_hints(said)[0]}\nrewritten: {full:<47} finds {with_hints(full)[0]}\n")
# endregion
