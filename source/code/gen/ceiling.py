# region ceiling
machines = {"laptop": 100, "gaming GPU": 1000, "data-centre GPU": 3350}      # memory speed in GB per second
models = {"8B at 16 bits": 16.0, "8B at 4 bits": 4.9, "70B at 4 bits": 42.0}  # size in GB
print(f"{'most tokens per second, for one person':<40}" + "".join(f"{m:>17}" for m in models))
for name, speed in machines.items():
    print(f"{name + f' ({speed:,} GB/s)':<40}" + "".join(f"{speed / size:>17.0f}" for size in models.values()))
# endregion
