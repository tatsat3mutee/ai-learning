Your assistant gets your product names wrong. A colleague says: "Let's fine-tune it." Good idea?

No. Product names are **facts**, and facts change. Put them in the prompt or in a search index, and update them any time. Fine-tuning is for **behaviour**: a format it must always follow, a style, a narrow skill repeated thousands of times.

## Train 1% of the numbers

When it is the right tool, it's cheaper than most people expect. You don't retrain the whole model. You add two thin tables next to each large one, and train only those.

@code open/fine-tuning.py#lines:1-99 fine-tuning.py: try it yourself

@run open/fine-tuning.py

At rank 16 you train less than 1% of the table and leave the original untouched. That's **LoRA**, and it's why a small model can be tuned on one modest GPU, or in a free notebook, in an afternoon.

The training is the easy part. Most of the work is before it (deciding whether to do it, and building good examples) and after it (proving that the result beats the original model with a good prompt). This chapter follows that order.
