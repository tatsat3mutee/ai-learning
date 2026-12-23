width = 4096
full = width * width                                 # one weight table in an 8B model
for rank in (4, 16, 64):
    small = 2 * width * rank                         # two thin tables whose product has the same shape
    print(f"rank {rank:>2}: train {small:>8,} numbers instead of {full:,}   ({small / full:.1%})")
