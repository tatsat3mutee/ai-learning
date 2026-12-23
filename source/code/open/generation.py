prompt, answer = 2000, 300                           # tokens
read_speed, write_speed = 5000, 40                   # tokens per second, a plausible single GPU for an 8B model
wait, write = prompt / read_speed, answer / write_speed
print(f"reading {prompt} tokens: {wait:.1f} s   {'#' * round(wait * 5)}")
print(f"writing  {answer} tokens: {write:.1f} s   {'#' * round(write * 5)}")
print(f"writing is {prompt / answer:.1f} times fewer tokens and takes {write / wait:.0f} times longer")
