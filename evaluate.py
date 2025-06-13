import os
import json
import argparse
import time
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from utils.code_exec import run_code

NUM_WORKERS = 200

def save_time(start_time, end_time, duration, args):
    time_data_path = "evaluate_time_data.json"
    new_entry = {
        "start_time": start_time,
        "end_time": end_time,
        "duration_second": duration,
        "duration_minute": duration / 60,
        "duration_hour": duration / 3600,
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

if __name__ == "__main__":
    start_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    start = time.time()
    print(start_time)

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=str, required=True)
    parser.add_argument("--task", type=int, default=1)
    parser.add_argument("--prompt", type=str, default="cot")
    parser.add_argument("--input_dir", type=str, default="dataset")
    parser.add_argument("--output_dir", type=str, default="outputs")
    
    args = parser.parse_args()

    model_name = args.model
    task_id = args.task

    output_name = model_name.split("/")[-1] + '_' + args.prompt
    task_dir = os.path.join(args.output_dir, output_name, f"task{task_id}")

    submission_dir = os.path.join(args.input_dir, "submission")
    all_submissions = {}
    for filename in os.listdir(submission_dir):
        problem_id = filename.split(".")[0]
        submission_path = os.path.join(submission_dir, filename)
        submissions = json.load(open(submission_path, "r", encoding="utf-8"))
        all_submissions[problem_id] = submissions

    if task_id == 1:
        print(f"=========Running {model_name} for task1=========\n")

        result_path = os.path.join(task_dir, "result.json")
        if os.path.exists(result_path):
            print("Result already exists. Skipping...")
            sys.exit(0)

        test_path = os.path.join(task_dir, "test.json")
        test_data = json.load(open(test_path, "r", encoding="utf-8"))

        n = 20

        with ThreadPoolExecutor(max_workers=NUM_WORKERS) as executor:
            right_futures = {}
            for problem_id, test_inputs in test_data.items():
                submissions = all_submissions[problem_id]
                for i in range(n):
                    test_input = test_inputs[i]
                    for sub in submissions["right_submissions"]:
                        fut = executor.submit(run_code, sub["source"], sub["language"], test_input)
                        right_futures[fut] = (problem_id, i, sub)
                
            invalid_test = set()
            right_result = {}
            for fut in as_completed(right_futures):
                problem_id, i, sub_info = right_futures[fut]
                result = fut.result()
                if (problem_id, i) in invalid_test:
                    continue
                if result['exec_outcome'] != 'WRONG_ANSWER':
                    invalid_test.add((problem_id, i))
                    continue
                if (problem_id, i) not in right_result:
                    right_result[(problem_id, i)] = set()
                result = result['result']
                right_result[(problem_id, i)].add(result)
  
            test_output = {}
            for k in right_result:
                if len(right_result[k]) > 1 or list(right_result[k])[0] == '':
                    invalid_test.add(k)
                    continue
                test_output[k] = list(right_result[k])[0]
            
            wrong_futures = {}
            for problem_id, test_inputs in test_data.items():
                submissions = all_submissions[problem_id]
                for i in range(n):
                    if (problem_id, i) in invalid_test:
                        continue
                    test_input = test_inputs[i]
                    for sub in submissions["wrong_submissions"]:
                        fut = executor.submit(run_code, sub["source"], sub["language"], test_input, test_output[(problem_id, i)])
                        wrong_futures[fut] = (problem_id, i, sub)

            result_data = {"cov": {}, "result": {}}
            for fut in as_completed(wrong_futures):
                problem_id, i, sub_info = wrong_futures[fut]
                result = fut.result()
                if problem_id not in result_data["result"]:
                    result_data["result"][problem_id] = {}
                if i not in result_data["result"][problem_id]:
                    result_data["result"][problem_id][i] = {"result": []}
                result_data["result"][problem_id][i]["result"].append({
                    "id": sub_info["id"],
                    "language": sub_info["language"],
                    "verdict": sub_info["verdict"],
                    "difficulty": sub_info["difficulty"],
                    "exec_outcome": result['exec_outcome']
                })
            
            total_problem = len(test_data)
            for problem_id, test_inputs in test_data.items():
                if problem_id not in result_data["result"]:
                    result_data["result"][problem_id] = {}
                bug_detected = set()
                for i in range(n):
                    if i not in result_data["cov"]:
                        result_data["cov"][i] = 0
                    if (problem_id, i) in invalid_test:
                        result_data["result"][problem_id][i] = {"valid": False, "result": []}
                    else:
                        result_data["result"][problem_id][i]["valid"] = True
                        for res in result_data["result"][problem_id][i]["result"]:
                            if res["exec_outcome"] != 'PASSED':
                                bug_detected.add(res["id"])
                    result_data["cov"][i] += len(bug_detected) / len(all_submissions[problem_id]["wrong_submissions"])
            for i in range(n):
                result_data["cov"][i] /= total_problem

            avg = 0
            for i in range(n):
                metric = 0
                for problem_id in result_data["result"]:
                    cnt = 0
                    for res in result_data["result"][problem_id][i]["result"]:
                        if res["exec_outcome"] != 'PASSED':
                            cnt += 1
                    cnt /= len(all_submissions[problem_id]["wrong_submissions"])
                    metric += cnt
                metric /= total_problem
                avg += metric
            avg /= n
            result_data["cov"]["avg"] = avg
                
        json.dump(result_data, open(result_path, "w", encoding="utf-8"), indent=4, ensure_ascii=False)

        print("Evaluation process for task1 completed.")
    else:
        print(f"=========Running {model_name} for task2=========\n")

        result_path = os.path.join(task_dir, "result.json")
        if os.path.exists(result_path):
            print("Result already exists. Skipping...")
            sys.exit(0)

        test_path = os.path.join(task_dir, "test.json")
        test_data = json.load(open(test_path, "r", encoding="utf-8"))

        with ThreadPoolExecutor(max_workers=NUM_WORKERS) as executor:
            right_futures = {}
            for problem_id, submission_responses in test_data.items():
                submissions = all_submissions[problem_id]
                for id, test_input in submission_responses.items():
                    for sub in submissions["right_submissions"]:
                        fut = executor.submit(run_code, sub["source"], sub["language"], test_input)
                        right_futures[fut] = (problem_id, id, "right", sub)

            invalid_test = set()
            right_result = {}
            for fut in as_completed(right_futures):
                problem_id, submission_id, sub_type, sub_info = right_futures[fut]
                result = fut.result()
                if (problem_id, submission_id) in invalid_test:
                    continue
                if result['exec_outcome'] != 'WRONG_ANSWER':
                    invalid_test.add((problem_id, submission_id))
                    continue
                if (problem_id, submission_id) not in right_result:
                    right_result[(problem_id, submission_id)] = set()
                result = result['result']
                right_result[(problem_id, submission_id)].add(result)

            test_output = {}
            for k in right_result:
                if len(right_result[k]) > 1 or list(right_result[k])[0] == '':
                    invalid_test.add(k)
                    continue
                test_output[k] = list(right_result[k])[0]

            wrong_futures = {}
            for problem_id, submission_responses in test_data.items():
                submissions = all_submissions[problem_id]
                sub_map = {}
                for sub in submissions["wrong_submissions"]:
                    sub_map[str(sub["id"])] = sub
                for id, test_input in submission_responses.items():
                    if (problem_id, id) in invalid_test:
                        continue
                    fut = executor.submit(run_code, sub_map[id]["source"], sub_map[id]["language"], test_input, test_output[(problem_id, id)])
                    wrong_futures[fut] = (problem_id, id, "wrong", sub_map[id])

            result_data = {}
            for fut in as_completed(wrong_futures):
                problem_id, submission_id, sub_type, sub_info = wrong_futures[fut]
                result = fut.result()
                if problem_id not in result_data:
                    result_data[problem_id] = {}
                if submission_id not in result_data[problem_id]:
                    result_data[problem_id][submission_id] = {}
                result_data[problem_id][submission_id]["exec_outcome"] = result['exec_outcome']

            for problem_id, submission_responses in test_data.items():
                submissions = all_submissions[problem_id]
                sub_map = {}
                for sub in submissions["wrong_submissions"]:
                    sub_map[str(sub["id"])] = sub
                for id in submission_responses:
                    if problem_id not in result_data:
                        result_data[problem_id] = {}
                    if id not in result_data[problem_id]:
                        result_data[problem_id][id] = {}
                    if (problem_id, id) in invalid_test:
                        result_data[problem_id][id]["valid"] = False
                    else:
                        result_data[problem_id][id]["valid"] = True
                    result_data[problem_id][id]["language"] = sub_map[id]["language"]
                    result_data[problem_id][id]["verdict"] = sub_map[id]["verdict"]
                    result_data[problem_id][id]["difficulty"] = sub_map[id]["difficulty"]

        json.dump(result_data, open(result_path, "w", encoding="utf-8"), indent=4, ensure_ascii=False)

        print("Evaluation process for task2 completed.")

    end_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    end = time.time()
    duration = end - start

    save_time(start_time, end_time, duration, args)
    print(f"Total duration: {duration:.2f} seconds, {duration / 60:.2f} minutes, {duration / 3600:.2f} hours")