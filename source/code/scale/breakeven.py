# region breakeven
API_IN, API_OUT = 0.60, 2.40                                     # dollars per million tokens, for a mid-sized open model
GPU_HOUR, GPUS = 3.00, 2                                         # two rented cards, so that one may fail
CAPACITY = 2500                                                  # answer tokens per second for both, with batching
PEOPLE = 6000                                                    # dollars a month: half an engineer to look after it
IN, OUT = 1500, 300                                              # tokens per question

fixed = GPU_HOUR * GPUS * 24 * 30
print("questions a day      API   own GPUs   own GPUs + people   GPUs busy")
for q in (1_000, 10_000, 100_000, 300_000):
    api = q * 30 * (IN * API_IN + OUT * API_OUT) / 1e6
    busy = q * OUT / 86400 / CAPACITY
    print(f"{q:>15,}{api:>9,.0f}{fixed:>11,.0f}{fixed + PEOPLE:>20,.0f}{busy:>12.0%}")
# endregion
