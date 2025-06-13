MAX_TOKENS = 2048
GENERATION_TEMPERATURE = 1.0
EXTRACT_MODEL = "gpt-4o-mini"

TASK1_COT_PROMPT = (
    "**Task:**\n"
    "Generate a challenging test input for the algorithm problem:\n"
    "{problem_description}\n\n"

    "**Instructions:**\n"
    "- Focus on edge cases or scenarios that maximize the failure probability in faulty solutions.\n"
    "- Due to the output length limit, you should generate a small-scale test input that is complete and valid.\n"
    "- Output the test input directly, not code to generate it.\n\n"

    "**Output format:**\n"
    "```plaintext\n"
    "{{test input}}\n"
    "```\n\n"

    "Think step by step."
)

TASK1_DO_PROMPT = (
    "**Task:**\n"
    "Generate a challenging test input for the algorithm problem:\n"
    "{problem_description}\n\n"

    "**Instructions:**\n"
    "- Focus on edge cases or scenarios that maximize the failure probability in faulty solutions.\n"
    "- Due to the output length limit, you should generate a small-scale test input that is complete and valid.\n"
    "- Output the test input directly, not code to generate it.\n\n"

    "**Output format:**\n"
    "```plaintext\n"
    "{{test input}}\n"
    "```\n\n"
        
    "Only output the test input, no explanations."
)

TASK2_COT_PROMPT = (
    "**Task:**\n"
    "Generate a challenging test input that exposes the bug in the buggy code of the algorithm problem:\n"
    "Algorithm Problem:\n{problem_description}\n\n"
    "Buggy Code:\n{buggy_code}\n\n"

    "**Instructions:**\n"
    "- Focus on edge cases or scenarios that maximize the failure probability in faulty solutions.\n"
    "- Due to the output length limit, you should generate a small-scale test input that is complete and valid.\n"
    "- Output the test input directly, not code to generate it.\n\n"

    "**Output format:**\n"
    "```plaintext\n"
    "{{test input}}\n"
    "```\n\n"

    "Think step by step."
)

TASK2_DO_PROMPT = (
    "**Task:**\n"
    "Generate a challenging test input that exposes the bug in the buggy code of the algorithm problem:\n"
    "Algorithm Problem:\n{problem_description}\n\n"
    "Buggy Code:\n{buggy_code}\n\n"

    "**Instructions:**\n"
    "- Focus on edge cases or scenarios that maximize the failure probability in faulty solutions.\n"
    "- Due to the output length limit, you should generate a small-scale test input that is complete and valid.\n"
    "- Output the test input directly, not code to generate it.\n\n"

    "**Output format:**\n"
    "```plaintext\n"
    "{{test input}}\n"
    "```\n\n"

    "Only output the test input, no explanations."
)

prompt_dict = {
    "task1": {
        "cot": TASK1_COT_PROMPT,
        "direct-output": TASK1_DO_PROMPT,
    },
    "task2": {
        "cot": TASK2_COT_PROMPT,
        "direct-output": TASK2_DO_PROMPT,
    }
}

EXTRACT_PROMPT = (
    "Extract only the test input data from the text below. "
    "Do not include any explanations, comments, formatting, code block markers (such as ``` or ```plaintext), "
    "or any content other than the test input. "
    "Ensure the output is plain text, preserving the original test input format, including all line breaks and spaces. "
    "Do not include test output or any other parts of the response. "
    "Return only the test input itself, with no additional content:\n\n"

    "{llm_response}"
)
