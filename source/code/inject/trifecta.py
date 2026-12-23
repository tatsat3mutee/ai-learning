from itertools import product
# region trifecta
print("private data   reads strangers' text   can send out   a fooled model can")
for private, untrusted, out in product((1, 0), repeat=3):
    if not untrusted: result = "not be fooled by a stranger's text"
    elif private and out: result = "STEAL YOUR DATA"
    elif out: result = "send junk, but nothing secret"
    elif private: result = "show you a wrong answer"
    else: result = "waste your time"
    print(f"{'yes' if private else 'no':<15}{'yes' if untrusted else 'no':<24}{'yes' if out else 'no':<15}{result}")
# endregion
