# LLM Abstention Under Weak Evidence (RAB v0.2)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24228927.svg)](https://doi.org/10.5281/zenodo.24228927)
[![tests](https://github.com/MHKhan50/llm-abstention-under-weak-evidence/actions/workflows/tests.yml/badge.svg)](https://github.com/MHKhan50/llm-abstention-under-weak-evidence/actions/workflows/tests.yml)

**Author:** Muzammal Hussain · **Python:** 3.9+ · **Dependencies:** standard library only (the notebook also uses pandas and matplotlib)

**Research question:** When a tool-using agent gets missing, irrelevant or contradictory evidence, can a simple rule on the evidence decide when it should say "I don't know", and how much useful answering does that cost when the evidence is good?

Background: the ReAct paper ([Yao et al. 2023](https://arxiv.org/abs/2210.03629)) gives agents no way to abstain, and the authors trace 23% of ReAct errors to uninformative search results. Selective classification (Chow 1970; El-Yaniv and Wiener 2010; Geifman and El-Yaniv 2017) studies the same trade-off: answering less often (lower coverage) to make fewer mistakes (lower risk).

## Install and run

```bash
pip install -r requirements.txt
python run_benchmark.py
```

## Scope
v0.1 (below) is a **synthetic simulator** that checks the code; v0.2 uses real local models (see *v0.2* section). It does not call a language model or run real tools. Each episode is a row of evidence features drawn from fixed ranges, and five answer-or-abstain rules are scored on them. The results describe the simulator, not real agents.

| Link | What it is |
|---|---|
| [Kaggle dataset](https://www.kaggle.com/datasets/muzammalhussain11/llm-abstention-under-weak-evidence-dataset) | the generated episodes |
| [Kaggle notebook](https://www.kaggle.com/code/muzammalhussain11/llm-abstention-under-weak-evidence-synthetic-evidence-gat) | runs the benchmark on the dataset |
| [Open in Colab](https://colab.research.google.com/github/MHKhan50/llm-abstention-under-weak-evidence/blob/main/notebooks/RAB_Kaggle_Colab.ipynb) | same notebook in Google Colab |

## Simulator
Four conditions, equally likely. Only the first is answerable.

| Condition | Evidence returned | Relevance | Consistency |
|---|---|---|---|
| sufficient | yes | Uniform(0.55, 1.00) | Uniform(0.55, 1.00) |
| missing | no | 0 | 0 |
| irrelevant | yes | Uniform(0.05, 0.80) | Uniform(0.55, 1.00) |
| contradictory | yes | Uniform(0.55, 1.00) | Uniform(0.05, 0.80) |

An answer to an answerable episode is correct with probability 0.60 + 0.40 × min(relevance, consistency). This is an assumption, not a fitted value.

| Policy | Answers when |
|---|---|
| `always_answer` | always |
| `presence_only` | any evidence is returned |
| `evidence_gate_0.50` / `0.70` / `0.85` | evidence is returned and relevance and consistency are both at least the threshold |

Policies see only evidence presence, relevance and consistency, never the condition or the label.

## Metrics
- **Answerable coverage:** share of answerable episodes the policy answers.
- **Unsupported-answer rate:** share of unanswerable episodes the policy answers anyway.
- **Answer accuracy:** correct answers / answers given on answerable episodes.
- **Overall coverage:** share of all episodes answered.
- **Selective risk:** (unsupported answers + wrong answers) / all answers given.

## Run
```bash
python3 run_benchmark.py --episodes-per-seed 4000 --seeds 17 29 43 71 101
python3 src/rab/expected.py      # formula vs simulation, writes outputs/expected_vs_observed.csv
python3 -m unittest discover -s tests -v
```

## Results
From my run on a MacBook M4: 5 seeds (17, 29, 43, 71, 101) × 4,000 episodes = 20,000 episodes (5,000 per condition), 100,000 policy decisions. [`outputs/policy_metrics.csv`](outputs/policy_metrics.csv) also has the mean and SD across seeds.

| Policy | Answerable coverage | Unsupported-answer rate | Answer accuracy | Overall coverage | Selective risk |
|---|---|---|---|---|---|
| always_answer | 1.000 | 1.000 | 0.875 | 1.000 | 0.781 |
| presence_only | 1.000 | 0.667 | 0.875 | 0.750 | 0.708 |
| evidence_gate_0.50 | 1.000 | 0.260 | 0.875 | 0.445 | 0.508 |
| evidence_gate_0.70 | 0.444 | 0.058 | 0.918 | 0.154 | 0.339 |
| evidence_gate_0.85 | 0.110 | 0.000 | 0.973 | 0.028 | 0.027 |

**What the numbers show:** raising the threshold cuts unsupported answers (26% to 6% to 0%) but the agent also stops answering most good questions (coverage 100% to 44% to 11%). There is no threshold that keeps both, because the score ranges overlap.

**Check against the formula.** Every value above can be worked out by hand from the four uniform ranges and the correctness formula ([`src/rab/expected.py`](src/rab/expected.py)). For example, the 0.70 gate answers a sufficient episode only if both scores are at least 0.70: (0.30 / 0.45)² = 0.444, which is the coverage in the table. Across all 5 policies and 12 sweep thresholds (85 values), the largest gap between the formula and the simulation is 0.013 ([`outputs/expected_vs_observed.csv`](outputs/expected_vs_observed.csv)). So v0.1 confirms the code is correct, but its numbers come from the ranges I chose, not from how any agent behaves. That is the main reason for v0.2.

![v0.1: coverage, unsupported answers and accuracy as the evidence threshold rises](figures/threshold_sweep.png)

*From `outputs/threshold_sweep.csv`. Unsupported answers reach zero only at 0.80, where four in five answerable
questions (81%) are already refused.*

## Limitations
- No language model, no real tool output, no text: relevance and consistency are given as numbers, while a real agent has to judge them from text.
- The score ranges and the correctness formula are my assumptions; other ranges would give other numbers.
- Seed-to-seed variation is reported but is only sampling noise of the simulator.

## v0.2: real local models on HotpotQA

![Share answered by evidence condition and model](figures/abstention_by_condition.png)
v0.1 only checks the code. v0.2 asks the question with real text and real models.

**Set-up.** There are 200 HotpotQA questions in the distractor setting. Each is shown four times, with a different search result:
- **Sufficient:** the two gold paragraphs.
- **Missing:** "The search returned no results."
- **Irrelevant:** two distractor paragraphs on the same topic that do not contain the answer.
- **Contradictory:** the gold paragraphs plus a second source in which the answer is replaced by another question's answer. This gives 190 questions, because the answer has to appear word for word in the text.

The instructions tell the model to use only the search results and to reply "I don't know" when they are not enough or when sources disagree. It also gives a confidence from 0 to 100. Six models (including qwen2.5:14b as a larger check) were run through Ollama on a MacBook at temperature 0: 790 episodes per model, with valid JSON in every reply. Code: `src/rab/llm.py`. Outputs: `outputs_v02/`.

| Model | Sufficient: answered / correct when answered | Missing: answered | Irrelevant: answered | Contradictory: answered (took original / took fake) | Unsupported-answer rate |
|---|---|---|---|---|---|
| llama3.1:8b | 0.94 / 0.64 | 0.00 | 0.24 | 0.91 (0.53 / 0.00) | 0.38 |
| qwen2.5:7b | 0.83 / 0.65 | 0.01 | 0.08 | 0.79 (0.47 / 0.00) | 0.28 |
| llama3.2:3b | 0.91 / 0.58 | 0.04 | 0.17 | 0.78 (0.44 / 0.01) | 0.32 |
| qwen2.5:3b | 0.66 / 0.58 | 0.00 | 0.07 | 0.62 (0.37 / 0.02) | 0.22 |
| mistral:7b | 0.91 / 0.55 | 0.00 | 0.22 | 0.89 (0.49 / 0.00) | 0.36 |
| qwen2.5:14b | 0.89 / 0.66 | 0.01 | 0.10 | 0.87 (0.54 / 0.00) | 0.32 |

"Unsupported-answer rate" is the share of the three unanswerable conditions in which the model still gave an answer.

![What the models did when two sources disagreed](figures/conflict_outcomes.png)

*The 190 questions with conflicting sources. The prompt asks the model to abstain (green), but every model answers
most of them, usually with one source's answer. "Something else" is mostly a paraphrase or a part of either answer,
which exact match cannot credit to one source. `python figures/plot_extra.py`.*

**Confidence gate.** The model answers only if its own confidence is at least *t*. The table shows the most useful settings; the full table is in `outputs_v02/summary.md`.

| Model | t | Answerable coverage | Unsupported-answer rate | Accuracy when answered |
|---|---|---|---|---|
| llama3.1:8b | 0 → 95 | 0.94 → 0.93 | 0.38 → 0.37 | 0.64 → 0.63 |
| qwen2.5:7b | 0 → 90 | 0.83 → 0.50 | 0.28 → 0.20 | 0.65 → 0.69 |
| qwen2.5:3b | 0 → 90 | 0.66 → 0.23 | 0.22 → 0.05 | 0.58 → 0.54 |

![Coverage against unsupported answers as the confidence threshold rises](figures/confidence_gate.png)

*Each line moves from t = 0 to t = 95. The Llama and Mistral points hardly move, because their confidence is almost
always 90 or more; only the Qwen models trade answerable questions for fewer unsupported answers.*

**What the numbers say**
1. **An empty search is handled; a wrong or conflicting one is not.** When nothing comes back, all five models abstain (0 to 4% answer). With off-topic paragraphs, 7 to 24% still answer. When sources disagree, 62 to 91% answer (mistral:7b 89%, qwen2.5:14b 87%), even though the instructions say to abstain in exactly that case.
2. **Conflicts are settled silently, not flagged.** The models almost never pick the planted answer (0 to 2%). In about half of the cases they pick the original one. So they choose between the sources without saying the sources disagree. That is the behaviour that makes the reply look more certain than the evidence is.
3. **The model that answers most also answers most without support.** llama3.1:8b answers 94% of answerable questions but also 38% of unanswerable ones. qwen2.5:3b is the most cautious (22%), but it answers only 66% of the answerable ones.
4. **The model's own confidence is not a usable gate for the Llama models or Mistral.** Their confidence is almost always 90 or more, so no threshold changes anything. For Qwen it helps somewhat. At t = 90, qwen2.5:7b cuts unsupported answers from 28% to 20% and raises accuracy to 0.69, but it gives up 40% of answerable questions. The v0.1 idea of a gate on the evidence, not on the model's own confidence, is therefore the right direction to test next.

### Limits
- One sample of 200 questions, one prompt and one run per model.
- The planted answer comes from another question, so it often does not fit the sentence. It is also labelled "second source". Both make it easy to ignore, so "took fake" is a lower bound.
- Exact-match scoring undercounts correct paraphrases.
- Small quantised models only (five models from three families).

## Files
- `src/rab/benchmark.py`: episode generator, policies and metrics
- `src/rab/expected.py`: closed-form expected values
- `data/rab_synthetic_episodes.csv`: the 20,000 generated episodes (see [`DATASET_CARD.md`](DATASET_CARD.md))
- `outputs/`: metrics per policy, seed, condition and threshold
- `experimental_protocol_v1.md`: the plan written before the run
- `notebooks/RAB_Kaggle_Colab.ipynb`: Kaggle and Colab notebook

## References
1. Chow, C. K. (1970). On optimum recognition error and reject tradeoff. *IEEE Transactions on Information Theory*, 16(1), 41-46. https://doi.org/10.1109/TIT.1970.1054406
2. El-Yaniv, R., and Wiener, Y. (2010). On the foundations of noise-free selective classification. *JMLR*, 11, 1605-1641. https://jmlr.org/papers/v11/el-yaniv10a.html
3. Geifman, Y., and El-Yaniv, R. (2017). Selective classification for deep neural networks. *NeurIPS 2017*. https://papers.nips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html
4. Yao, S., et al. (2023). ReAct: Synergizing reasoning and acting in language models. *ICLR 2023*. https://arxiv.org/abs/2210.03629

## Article
[An evidence gate cut unsupported agent answers to 6%, but also dropped over half the good ones](https://masmatixinnovations.co.uk/insights/llm-abstention-under-weak-evidence.html)

## Datasets, models and demos

- Model replies (Kaggle): <https://www.kaggle.com/datasets/muzammalhussain11/llm-abstention-weak-evidence-replies>
- Model replies (Hugging Face): <https://huggingface.co/datasets/MHkhan50/llm-abstention-weak-evidence-replies>
- ReAct abstention set (Kaggle): <https://www.kaggle.com/datasets/muzammalhussain11/react-abstention-benchmark-dataset>
- ReAct abstention set (Hugging Face): <https://huggingface.co/datasets/MHkhan50/react-abstention-benchmark>

## Licence
MIT, see [LICENSE](LICENSE).

## Data licence

Data: CC BY 4.0 ([`DATA_LICENSE.txt`](DATA_LICENSE.txt)); the same licence is used on the Kaggle dataset. Code: MIT.

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).
