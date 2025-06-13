import json
import random
import asyncio
import aiolimiter
import openai
from tqdm.asyncio import tqdm_asyncio
from openai import AsyncOpenAI, OpenAIError
from utils.constant import GENERATION_TEMPERATURE, MAX_TOKENS, EXTRACT_PROMPT

config = json.load(open("utils/api_config.json", "r"))

openai_client = AsyncOpenAI(
    base_url=config["openai"]["base_url"],
    api_key=config["openai"]["api_key"]
)

def generate_response_api(model_name, prompt_template, queries, n = 1):
    keys = []
    messages = []
    for k, v in queries.items():
        keys.append(k)
        prompt = prompt_template.format(**v)
        if prompt_template == EXTRACT_PROMPT:
            prompt_message = [
                {
                    "role": "system", 
                    "content": "You are a helpful assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        else:
            prompt_message = [
                {
                    "role": "system", 
                    "content": "You are an AI expert specializing in creating challenging test inputs for algorithmic problems."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        messages.append(prompt_message)


    if "gpt" in model_name:
        if model_name == "gpt-4o-mini":
            requests_per_minute = int(200/n)
        else:
            requests_per_minute = int(200/n)

        responses = asyncio.run(
            generate_from_openai_chat_completion(
                openai_client,
                messages=messages,
                model_name=model_name,
                max_tokens=MAX_TOKENS,
                temperature=GENERATION_TEMPERATURE,
                requests_per_minute=requests_per_minute,
                n=n
            )
        )
    elif 'claude' in model_name:
        requests_per_minute = 200
        responses = asyncio.run(
            generate_from_claude_chat_completion(
                openai_client,
                messages=messages, 
                model_name=model_name,
                max_tokens=MAX_TOKENS,
                temperature=GENERATION_TEMPERATURE,
                requests_per_minute = requests_per_minute,
                n = n
            )
        )

    response_data = {}
    for key, response in zip(keys, responses):
        response_data[key] = response

    return response_data

async def generate_from_claude_chat_completion(
    client,
    messages,
    model_name: str,
    temperature: float = 1.0,
    max_tokens: int = 512,
    top_p: float = 1.0,
    requests_per_minute: int = 150,
    n: int = 1,
):
    delay = 60.0 / requests_per_minute
    limiter = aiolimiter.AsyncLimiter(1, delay)
    
    n_messages = []
    for message in messages:
        for _ in range(n):
            n_messages.append(message)

    async_responses = [
        _throttled_openai_chat_completion_acreate(
            client,
            model=model_name,
            messages=message,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
            limiter=limiter,
            n=n,
        )
        for message in n_messages
    ]
    
    responses = await tqdm_asyncio.gather(*async_responses)
    
    outputs = []

    idx = 0
    for response in responses:
        if n == 1:
            try:
                outputs.append(response.choices[0].message.content)
            except Exception as e:
                print(e)
                outputs.append("")
        else:
            if idx % n == 0:
                outputs.append([])
            idx += 1
            try:
                outputs[-1].append(response.choices[0].message.content)
            except Exception as e:
                print(e)
                outputs[-1].append("")

    return outputs

async def generate_from_openai_chat_completion(
    client,
    messages,
    model_name: str,
    temperature: float = 1.0,
    max_tokens: int = 1024,
    top_p: float = 1.0,
    requests_per_minute: int = 150,
    n: int = 1,
):
    delay = 60.0 / requests_per_minute
    limiter = aiolimiter.AsyncLimiter(1, delay)
    async_responses = [
        _throttled_openai_chat_completion_acreate(
            client,
            model=model_name,
            messages=message,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
            limiter=limiter,
            n=n,
        )
        for message in messages
    ]
    
    responses = await tqdm_asyncio.gather(*async_responses)
    
    outputs = []
    for response in responses:
        if n == 1:
            try:
                outputs.append(response.choices[0].message.content)
            except Exception as e:
                print(e)
                outputs.append("")
        else:
            output = []
            for i in range(n):
                try:
                    output.append(response.choices[i].message.content)
                except Exception as e:
                    print(e)
                    output.append("")
            outputs.append(output)
    return outputs

async def _throttled_openai_chat_completion_acreate(
    client: AsyncOpenAI,
    model: str,
    messages,
    temperature: float,
    max_tokens: int,
    top_p: float,
    limiter: aiolimiter.AsyncLimiter,
    n: int = 1,
):
    async with limiter:
        for _ in range(10):
            try:
                return await client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    top_p=top_p,
                    n=n,
                )
            except openai.RateLimitError as e:
                print("Rate limit exceeded, retrying...")
                await asyncio.sleep(random.randint(10, 20))
            except openai.BadRequestError as e:
                print(e)
                return None
            except OpenAIError as e:
                print(e)
                await asyncio.sleep(random.randint(5, 10))
        return None
