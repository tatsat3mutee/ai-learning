# region size
def per_token(layers, kv_heads, head_size, bytes_each=2): return 2 * layers * kv_heads * head_size * bytes_each     # 2: a key and a value
shapes = {"every head has its own (32)": 32, "shared by groups (8)": 8, "one for all (1)": 1}
print("an 8B model: 32 layers, 128 numbers per head, 16 bits each")
for name, heads in shapes.items():
    b = per_token(32, heads, 128); print(f"  {name:<30}{b / 1024:>5.0f} KB per token   {b * 8000 / 1e9:>5.2f} GB for 8,000 tokens")
# endregion
# region users
print("\nhow many conversations fit on a 24 GB card?")
for model, size in (("16 bits", 16.1), ("8 bits", 8.5), ("4 bits", 4.9)):
    room = 24 * .92 - size                                       # keep 8% back for working space
    print(f"  model at {model:<8} leaves {room:>4.1f} GB:" + "".join(f"{int(room * 1e9 / (per_token(32, 8, 128) * n)):>5} of {n // 1000}k tokens" for n in (2000, 8000, 32000)))
# endregion
