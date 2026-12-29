# Linux with an NVIDIA GPU. The first start downloads about 3 GB of weights.
uv venv --python 3.12 --seed && source .venv/bin/activate
uv pip install vllm --torch-backend=auto

vllm serve Qwen/Qwen2.5-1.5B-Instruct \
  --max-model-len 4096 \
  --gpu-memory-utilization 0.85
