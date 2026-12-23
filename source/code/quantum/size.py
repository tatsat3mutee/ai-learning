# region size
print("qubits   numbers to store        memory")
for n in (10, 20, 30, 40, 50, 100):
    size = 2**n * 16
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    k = 0
    while size >= 1024 and k < 5:
        size /= 1024
        k += 1
    if n <= 50:
        print(f"{n:>6}   {2**n:<20,} {size:>10,.0f} {units[k]}")
    else:
        print(f"{n:>6}   {2**n:<20.0e}", end=" ")
        print("more than all computers on Earth")
# endregion
