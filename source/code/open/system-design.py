docs, pieces, numbers = 1_000_000, 10, 1024
index = docs * pieces * numbers * 4 / 1e9
questions, tokens_in, tokens_out = 100_000, 4_000, 400                          # per day
cost = questions * (tokens_in * 3 + tokens_out * 15) / 1e6                       # example prices per million tokens
print(f"index: {docs * pieces:,} pieces, {index:.0f} GB of vectors")
print(f"traffic: {questions / 86_400:.1f} questions a second on average, plan for about {questions / 86_400 * 10:.0f} at peak")
print(f"models: ${cost:,.0f} a day, of which reading is {tokens_in * 3 / (tokens_in * 3 + tokens_out * 15):.0%}")
