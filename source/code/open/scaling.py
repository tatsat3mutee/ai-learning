for name, weights in (("8B", 8e9), ("70B", 70e9), ("405B", 405e9)):
    row = [f"{bits}-bit {weights * bits / 8 / 1e9:>4.0f} GB = {-(-weights * bits / 8 // 72e9):.0f} card(s)" for bits in (16, 8, 4)]
    print(f"{name:<5}", "   ".join(row))
print("(80 GB cards, 72 GB of each kept for weights)")
