#!/bin/bash

# Environment variable setup
export PYTHONWARNINGS="ignore::UserWarning"

# Models to run
MODELS=(
    "claude-3-5-sonnet-20241022"
    "gpt-4o"
    "gpt-4o-mini"

    "Qwen/Qwen2-7B-Instruct"
    "Qwen/Qwen2.5-Coder-7B-Instruct"
    "Qwen/Qwen2.5-Coder-32B-Instruct"
    "Qwen/Qwen2.5-32B-Instruct"
    "Qwen/Qwen2.5-72B-Instruct-AWQ"
    "Qwen/QwQ-32B-Preview"

    "meta-llama/Llama-3.1-8B-Instruct"
    "meta-llama/Llama-3.1-70B-Instruct"
    "meta-llama/Llama-3.3-70B-Instruct"

    "deepseek-ai/DeepSeek-R1-Distill-Qwen-32B"

    "mistralai/Codestral-22B-v0.1"
    "mistralai/Mistral-Small-24B-Instruct-2501"
    
    "google/gemma-2-9b-it"
    "google/gemma-2-27b-it"

    "HuggingFaceH4/starchat2-15b-v0.1"
    "bigcode/starcoder2-15b"
)

PROMPTS=(
    "cot"
    "direct-output"
)

# Task1
for PROMPT in "${PROMPTS[@]}"; do
    for MODEL in "${MODELS[@]}"; do
        for TASK in 1; do
            echo "Running model: $MODEL, task: $TASK, prompt: $PROMPT"
            python evaluate.py \
                --model "$MODEL" \
                --task "$TASK" \
                --prompt "$PROMPT" \
                --input_dir "dataset" \
                --output_dir "outputs_task1"
        done
    done
done

# Task2
for PROMPT in "${PROMPTS[@]}"; do
    for MODEL in "${MODELS[@]}"; do
        for TASK in 2; do
            echo "Running model: $MODEL, task: $TASK, prompt: $PROMPT"
            python evaluate.py \
                --model "$MODEL" \
                --task "$TASK" \
                --prompt "$PROMPT" \
                --input_dir "dataset" \
                --output_dir "outputs_task2"
        done
    done
done