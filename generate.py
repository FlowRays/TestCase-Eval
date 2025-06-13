import os
import json
import sys
import argparse
import time
from utils.api_inference import generate_response_api
from utils.vllm_inference import init_vllm_model, delete_vllm_model, generate_response_vllm
from utils.constant import *

def save_time(start_time, end_time, duration, args):
    time_data_path = "generate_time_data.json"
    new_entry = {
        "start_time": start_time,
        "end_time": end_time,
        "duration_second": duration,
        "duration_minute": duration / 60,
        "file_name": os.path.basename(__file__),
        "command_line_args": vars(args)
    }

    if os.path.exists(time_data_path):
        with open(time_data_path, "r", encoding="utf-8") as f:
            time_data = json.load(f)
    else:
        time_data = []

    time_data.append(new_entry)

    with open(time_data_path, "w", encoding="utf-8") as f:
        json.dump(time_data, f, indent=4, ensure_ascii=False)

def remove_code_block_markers(response):
    if response is None:
        return 'Generation failed.'
    if response.startswith("```plaintext"):
        response = response[len("```plaintext"):].lstrip()
    elif response.startswith("```"):
        response = response[len("```"):].lstrip()
    
    if response.endswith("```"):
        response = response[:-len("```")].rstrip()
    
    return response

if __name__ == "__main__":
    start_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    start = time.time()

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, required=True)
    parser.add_argument("--task", type=int, default=1)
    parser.add_argument("--api", action="store_true")
    parser.add_argument("--prompt", type=str, default="cot")
    parser.add_argument("--n", type=int, default=1)
    parser.add_argument("--input_dir", type=str, default="dataset")
    parser.add_argument("--output_dir", type=str, default="outputs")
    parser.add_argument("--model_local_path", type=str, default=None)

    args = parser.parse_args()

    model_name = args.model
    task_id = args.task
    n = args.n

    try:
        prompt_template = prompt_dict[f'task{task_id}'][args.prompt]
    except KeyError:
        print("Invalid prompt")
        sys.exit(1)

    problem_path = os.path.join(args.input_dir, "problem.json")
    problems = json.load(open(problem_path, "r", encoding="utf-8"))

    os.makedirs(args.output_dir, exist_ok=True)
    output_name = model_name.split("/")[-1] + '_' + args.prompt
    output_model_dir = os.path.join(args.output_dir, output_name)
    os.makedirs(output_model_dir, exist_ok=True)
    task_dir = os.path.join(output_model_dir, f"task{task_id}")
    os.makedirs(task_dir, exist_ok=True)

    if task_id == 1:
        print(f"=========Running {model_name} for task1=========\n")

        response_path = os.path.join(task_dir, "response.json")

        if os.path.exists(response_path):
            response_data = json.load(open(response_path, "r", encoding="utf-8"))
        else:
            response_data = {}

        queries = {}
        for problem_id, problem_description in problems.items():
            if problem_id in response_data:
                continue
            queries[problem_id] = {
                "problem_description": problem_description
            }

        if queries != {}:
            if args.api:
                responses = generate_response_api(model_name, prompt_template, queries, n)
            else:
                vllm_model = init_vllm_model(model_name, args.model_local_path)
                responses = generate_response_vllm(vllm_model, model_name, prompt_template, queries, n)
                delete_vllm_model(vllm_model)
            
            for problem_id, response in responses.items():
                response_data[problem_id] = response
            
            json.dump(response_data, open(response_path, "w", encoding="utf-8"), indent=4, ensure_ascii=False)

        print("Generating process of task1 completed.")

        print(f"=========Extracting {model_name} for task1=========\n")

        test_path = os.path.join(task_dir, "test.json")

        if os.path.exists(test_path):
            test_data = json.load(open(test_path, "r", encoding="utf-8"))
        else:
            test_data = {}
        
        queries = {}
        for problem_id, llm_responses in response_data.items():
            if problem_id in test_data:
                continue
            for i in range(len(llm_responses)):
                queries[(problem_id, i)] = {
                    "llm_response": llm_responses[i]
                }

        if queries != {}:
            responses = generate_response_api(EXTRACT_MODEL, EXTRACT_PROMPT, queries)

            for (problem_id, i), response in responses.items():
                if problem_id not in test_data:
                    test_data[problem_id] = [''] * n
                
                test_data[problem_id][i] = remove_code_block_markers(response)
            
            for problem_id, responses in test_data.items():
                test_inputs = []
                for response in responses:
                    if response not in test_inputs:
                        test_inputs.append(response)
                test_data[problem_id] = test_inputs

            json.dump(test_data, open(test_path, "w", encoding="utf-8"), indent=4, ensure_ascii=False)

        print("Extraction process of task1 completed.")
    else:
        print(f"=========Running {model_name} for task2=========\n")

        submission_dir = os.path.join(args.input_dir, "submission")

        response_path = os.path.join(task_dir, "response.json")

        if os.path.exists(response_path):
            response_data = json.load(open(response_path, "r", encoding="utf-8"))
        else:
            response_data = {}
        
        queries = {}
        for problem_id, problem_description in problems.items():
            submission_path = os.path.join(submission_dir, f"{problem_id}.json")
            submissions = json.load(open(submission_path, "r", encoding="utf-8"))
            for submission in submissions["wrong_submissions"]:
                if problem_id in response_data and str(submission["id"]) in response_data[problem_id]:
                    continue
                queries[(problem_id, str(submission["id"]))] = {
                    "problem_description": problem_description,
                    "buggy_code": submission["source"]
                }

        if queries != {}:
            if args.api:
                responses = generate_response_api(model_name, prompt_template, queries)
            else:
                vllm_model = init_vllm_model(model_name, args.model_local_path)
                responses = generate_response_vllm(vllm_model, model_name, prompt_template, queries)
                delete_vllm_model(vllm_model)

            for (problem_id, submission_id), response in responses.items():
                if problem_id not in response_data:
                    response_data[problem_id] = {}
                response_data[problem_id][submission_id] = response

            json.dump(response_data, open(response_path, "w", encoding="utf-8"), indent=4, ensure_ascii=False)            
            
        print(f"Generating process of task2 completed.")

        print(f"=========Extracting {model_name} for task2=========\n")

        test_path = os.path.join(task_dir, "test.json")

        if os.path.exists(test_path):
            test_data = json.load(open(test_path, "r", encoding="utf-8"))
        else:
            test_data = {}

        queries = {}
        for problem_id, submission_responses in response_data.items():
            for submission_id, llm_response in submission_responses.items():
                if problem_id in test_data and submission_id in test_data[problem_id]:
                    continue
                queries[(problem_id, submission_id)] = {
                    "llm_response": llm_response
                }

        if queries != {}:
            responses = generate_response_api(EXTRACT_MODEL, EXTRACT_PROMPT, queries)

            for (problem_id, submission_id), response in responses.items():
                if problem_id not in test_data:
                    test_data[problem_id] = {}
                test_data[problem_id][submission_id] = response

            json.dump(test_data, open(test_path, "w", encoding="utf-8"), indent=4, ensure_ascii=False)

        print(f"Extraction process of task2 completed.")

    end_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    end = time.time()
    duration = end - start

    save_time(start_time, end_time, duration, args)
