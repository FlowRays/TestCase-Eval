import os
import gc
import contextlib
import ray
import torch
from utils.constant import GENERATION_TEMPERATURE, MAX_TOKENS
from vllm import LLM, SamplingParams
from vllm.distributed.parallel_state import (
    destroy_model_parallel,
    destroy_distributed_environment,
)

def init_vllm_model(model_name, model_local_path):
    if model_local_path:
        model_name = os.path.join(model_local_path, model_name)
    llm = LLM(
        model=model_name,
        max_model_len=8192,
        tensor_parallel_size=2,
        trust_remote_code=True
    )
    return llm

def delete_vllm_model(llm):
    destroy_model_parallel()
    destroy_distributed_environment()
    del llm.llm_engine.model_executor
    del llm
    with contextlib.suppress(AssertionError):
        torch.distributed.destroy_process_group()
    gc.collect()
    torch.cuda.empty_cache()
    ray.shutdown()

def generate_response_vllm(llm, model_name, prompt_template, queries, n = 1):
    tokenizer = llm.get_tokenizer()
    keys = []
    inputs = []
    for k, v in queries.items():
        prompt = prompt_template.format(**v)
        messages = [
            {
                "role": "system", 
                "content": "You are an AI expert specializing in creating challenging test inputs for algorithmic problems."
            },
            {"role": "user", "content": prompt}
        ]

        if "bigcode" in model_name:
            input = ''
            for message in messages:
                input += f'{message["role"]}\n{message["content"]}\n'
            input += 'assistant\n'
        elif "google" in model_name:
            messages = [messages[1]]
            input = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        else:
            input = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

        keys.append(k)
        inputs.append(input)
    
    sampling_params = SamplingParams(
        max_tokens=MAX_TOKENS,
        temperature=GENERATION_TEMPERATURE,
        n=n
    )

    responses = llm.generate(inputs, sampling_params)
    
    response_data = {}
    for key, response in zip(keys, responses):
        if n == 1:
            response_data[key] = response.outputs[0].text
        else:
            response_data[key] = [output.text for output in response.outputs]

    return response_data