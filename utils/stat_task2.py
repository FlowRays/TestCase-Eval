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

allowed_languages = {
    "C++": ["C++14", "C++17", "C++20", "C++23"],
    "Java": ["Java 8", "Java 21"],
    "Python": ["Python 2", "Python 3", "PyPy 2", "PyPy 3", "PyPy 3-64"]
}

outputs_dir = 'outputs_task2'
outputs_name = outputs_dir.split('/')[-1]

if outputs_name.startswith('outputs_'):
    outputs_name = outputs_name[8:]

stat_path = f"stat_{outputs_name}.txt"

with open(stat_path, "w") as f:
    f.write('Stat: \n')

for model_name in model_list:
    for prompt in prompts:
        result_path = f"{outputs_dir}/{model_name.split('/')[-1]}_{prompt}/task2/result.json"

        if not os.path.exists(result_path):
            continue

        result_data = json.load(open(result_path, "r", encoding="utf-8"))

        bug_detected = []
        all = []
        for problem_id in result_data:
            for id in result_data[problem_id]:
                raw_lang = result_data[problem_id][id]["language"]
                for category, keywords in allowed_languages.items():
                    if any(kw in raw_lang for kw in keywords):
                        lang = category
                        break
                difficulty = result_data[problem_id][id]["difficulty"]
                if result_data[problem_id][id]["valid"] and result_data[problem_id][id]["exec_outcome"] != "PASSED":
                    bug_detected.append((lang, difficulty))
                all.append((lang, difficulty))

        name = f'{model_name}_{prompt}'
        result = f'{name:<60}'

        difficulty_bug = {"easy": 0, "medium": 0, "hard": 0}
        difficulty_all = {"easy": 0, "medium": 0, "hard": 0}

        lang_difficulty_bug = {
            "C++": {"easy": 0, "medium": 0, "hard": 0},
            "Python": {"easy": 0, "medium": 0, "hard": 0},
            "Java": {"easy": 0, "medium": 0, "hard": 0}
        }
        lang_difficulty_all = {
            "C++": {"easy": 0, "medium": 0, "hard": 0},
            "Python": {"easy": 0, "medium": 0, "hard": 0},
            "Java": {"easy": 0, "medium": 0, "hard": 0}
        }        

        for lang, difficulty in bug_detected:
            difficulty_bug[difficulty] += 1
            lang_difficulty_bug[lang][difficulty] += 1

        for lang, difficulty in all:
            difficulty_all[difficulty] += 1
            lang_difficulty_all[lang][difficulty] += 1
        
        cnt_bug = 0
        cnt_all = 0
        for difficulty in difficulty_bug:
            cnt_bug += difficulty_bug[difficulty]
            cnt_all += difficulty_all[difficulty]
        cnt_bug /= cnt_all
        result += f' {cnt_bug * 100 : .1f}'

        for difficulty in difficulty_bug:
            difficulty_bug[difficulty] /= difficulty_all[difficulty]
        
        for difficulty in ["easy", "medium", "hard"]:
            result += f' {difficulty_bug[difficulty] * 100 : .1f}'
        
        result += '\n'


        for lang in ["C++", "Python", "Java"]:
            result += f'{lang:<60}'

            cnt_bug = 0
            cnt_all = 0
            for difficulty in lang_difficulty_bug[lang]:
                cnt_bug += lang_difficulty_bug[lang][difficulty]
                cnt_all += lang_difficulty_all[lang][difficulty]
            cnt_bug /= cnt_all
            result += f' {cnt_bug * 100 : .1f}'

            for difficulty in lang_difficulty_bug[lang]:
                lang_difficulty_bug[lang][difficulty] /= lang_difficulty_all[lang][difficulty]

            for difficulty in ["easy", "medium", "hard"]:
                result += f' {lang_difficulty_bug[lang][difficulty] * 100 : .1f}'
            result += '\n'

        with open(stat_path, "a") as f:
            f.write(result + '\n')
