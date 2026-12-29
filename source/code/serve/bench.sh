# 200 requests at 4 per second: 1,000 tokens in, 150 out.
# The promise: first word within 1,000 ms, then at most 50 ms per token.
vllm bench serve \
  --model Qwen/Qwen2.5-1.5B-Instruct \
  --dataset-name random --random-input-len 1000 --random-output-len 150 \
  --num-prompts 200 --request-rate 4 \
  --goodput ttft:1000 tpot:50
