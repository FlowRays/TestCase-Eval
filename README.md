# TestCase-Eval

<p align="center">
    🤗 <a href="https://huggingface.co/TestCase-Eval">Hugging Face</a>&nbsp&nbsp | &nbsp&nbsp📄 <a href="https://arxiv.org/abs/2506.12278">arXiv</a>
</p>

## 📝 Abstract

We introduce TestCase-Eval, a new benchmark for systematic evaluation of LLMs in test-case generation. TestCase-Eval includes 500 algorithm problems and 100,000 human-crafted solutions from the Codeforces platform. It focuses on two pivotal tasks:

1. **Fault Coverage**: Measures how well LLM-generated test sets probe diverse input scenarios and cover a wide range of potential failure modes.
2. **Fault Exposure**: Evaluates whether LLMs can craft a tailored test input that reveals a specific incorrect code implementation.

We provide a comprehensive assessment of 19 state-of-the-art open-source and proprietary LLMs on TestCase-Eval, offering insights into their strengths and limitations in generating effective test cases for algorithm problems.

<div align="center">
<img src="./assets/overview.jpg" width="80%"/>
<p><em>Overview of the TestCase-Eval.</em></p>
</div>

## 📊 Dataset

The dataset is available on [Hugging Face](https://huggingface.co/TestCase-Eval) with the following components:

- [**problem**](https://huggingface.co/datasets/TestCase-Eval/problem): 500 competitive programming problems from CodeForces
- [**submission_log**](https://huggingface.co/datasets/TestCase-Eval/submission_log): Complete history of 13.1M user-submitted incorrect solutions for 500 problems, including error types, the test case index where the error occurred, and programming language
- [**submission_all**](https://huggingface.co/datasets/TestCase-Eval/submission_all): Complete dataset with 118,611 human-written incorrect solutions (averaging 237 per problem) used in Task 1 (Fault Coverage Task)
- [**submission_lite**](https://huggingface.co/datasets/TestCase-Eval/submission_lite): Proportionally sampled subset with 10,000 human-written incorrect solutions (averaging 20 per problem) used in Task 2 (Fault Exposure Task)

## 🚀 Getting Started

### Installation

```bash
git clone https://github.com/FlowRays/TestCase-Eval.git
pip install -r requirements.txt
```

### Generate Test Cases

```bash
bash scripts/run_api_models.sh
bash scripts/run_vllm_models.sh
```

### Run Evaluation

```bash
bash scripts/run_eval.sh
```

## 🙏 Acknowledgements

- All datasets are collected from [CodeForces](https://codeforces.com/)

## 📚 Citation

If you find TestCase-Eval useful in your research, please cite our paper:

```bibtex
@misc{yang2025llmsgeneratehighqualitytest,
      title={Can LLMs Generate High-Quality Test Cases for Algorithm Problems? TestCase-Eval: A Systematic Evaluation of Fault Coverage and Exposure}, 
      author={Zheyuan Yang and Zexi Kuang and Xue Xia and Yilun Zhao},
      year={2025},
      eprint={2506.12278},
      archivePrefix={arXiv},
      primaryClass={cs.SE},
      url={https://arxiv.org/abs/2506.12278}, 
}
```
