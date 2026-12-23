def fires(total): return 1 if total > 0 else 0

print("member  coupon   wanted   one unit   three units")
for member in (0, 1):
    for coupon in (0, 1):
        wanted = int(member != coupon)                           # a discount for one or the other, not both
        one = fires(member + coupon - 0.5)                       # a single unit can only draw one line
        either = fires(member + coupon - 0.5)                    # hidden unit 1: at least one
        both = fires(member + coupon - 1.5)                      # hidden unit 2: both
        three = fires(either - 2 * both - 0.5)                   # output: at least one, but not both
        print(f"{member:>6}{coupon:>8}{wanted:>9}{one:>11}{three:>14}")
