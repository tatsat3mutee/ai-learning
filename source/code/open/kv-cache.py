prompt, answer = 1000, 200
redo = sum(prompt + i for i in range(answer))        # read everything again for each new word
keep = prompt + answer - 1                           # read each word once and keep the notes
print(f"words processed without notes: {redo:>8,}")
print(f"words processed with notes:    {keep:>8,}   ({redo / keep:.0f} times less work)")
per_token = 2 * 32 * 8 * 128 * 2                     # Llama 3.1 8B: keys + values, layers, sets, size, bytes
print(f"the notes take {per_token // 1024} KB per word, so {prompt + answer:,} words need {per_token * (prompt + answer) / 1e6:.0f} MB")
