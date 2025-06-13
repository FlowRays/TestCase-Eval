#!/bin/bash

# Environment variable setup
export PYTHONWARNINGS="ignore::UserWarning"

# Models to run
MODELS=(
    "claude-3-5-sonnet-20241022"
    "gpt-4o"
    "gpt-4o-mini"
)

PROMPTS=(
    "cot"
    "direct-output"
)

# Task1
for PROMPT in "${PROMPTS[@]}"; do
    for MODEL in "${MODELS[@]}"; do
        for TASK in 1; do
            echo "Running model: $MODEL, task: $TASK, prompt: $PROMPT, n: 20"
            python generate.py \
                --model "$MODEL" \
                --api \
                --task "$TASK" \
                --n 20 \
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
            python generate.py \
                --model "$MODEL" \
                --api \
                --task "$TASK" \
                --prompt "$PROMPT" \
                --input_dir "dataset" \
                --output_dir "outputs_task2"
        done
    done
done