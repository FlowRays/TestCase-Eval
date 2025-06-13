import json
import os

model_list = [
    "claude-3-5-sonnet-20241022",
    "gpt-4o",
    "gpt-4o-mini",

    "Qwen/Qwen2-7B-Instruct",
    "Qwen/Qwen2.5-Coder-7B-Instruct",
    "Qwen/Qwen2.5-Coder-32B-Instruct",
    "Qwen/Qwen2.5-32B-Instruct",
    "Qwen/Qwen2.5-72B-Instruct-AWQ",
    "Qwen/QwQ-32B-Preview",

    "meta-llama/Llama-3.1-8B-Instruct",
    "meta-llama/Llama-3.1-70B-Instruct",
    "meta-llama/Llama-3.3-70B-Instruct",

    "deepseek-ai/DeepSeek-R1-Distill-Qwen-32B",

    "mistralai/Codestral-22B-v0.1",
    "mistralai/Mistral-Small-24B-Instruct-2501",

    "google/gemma-2-9b-it",
    "google/gemma-2-27b-it",

    "HuggingFaceH4/starchat2-15b-v0.1",
    "bigcode/starcoder2-15b"
]

prompts = [
    "cot",
    "direct-output"
]

outputs_dir = 'outputs_task1'
outputs_name = outputs_dir.split('/')[-1]

if outputs_name.startswith('outputs_'):
    outputs_name = outputs_name[8:]

stat_path = f"stat_{outputs_name}.txt"

with open(stat_path, "w") as f:
    f.write('Stat: \n')

for model_name in model_list:
    for prompt in prompts:
        result_path = f"{outputs_dir}/{model_name.split('/')[-1]}_{prompt}/task1/result.json"

        if not os.path.exists(result_path):
            continue

        result_data = json.load(open(result_path, "r", encoding="utf-8"))

        n = len(result_data["cov"])-1
        
        name = f'{model_name}_{prompt}'
        result = f'{name:<60} {result_data["cov"]["avg"] * 100 : .1f}'

        for i in range(n):
            result += f' {result_data["cov"][str(i)] * 100 : .1f}'

        with open(stat_path, "a") as f:
            f.write(result + '\n')