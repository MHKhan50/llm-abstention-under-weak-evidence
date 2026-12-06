---
license: cc-by-sa-4.0
language: [en]
task_categories: [question-answering]
tags: [abstention, selective-prediction, hotpotqa, conflicting-evidence, local-llm, evaluation]
pretty_name: LLM Abstention Under Weak Evidence (replies)
size_categories: [1K<n<10K]
---
# LLM Abstention Under Weak Evidence (replies)

Replies from local models asked 200 HotpotQA questions four times, with **sufficient**, **missing**,
**irrelevant** or **contradictory** search results, and told to say "I don't know" when the results are not enough
or the sources disagree. Each reply has a self-reported confidence (0-100). Ollama, temperature 0.

**Code and full write-up:** https://github.com/MHKhan50/llm-abstention-under-weak-evidence

## Files
- `replies/<model>.jsonl`: one line per episode. Fields: `model`, `id` (HotpotQA question id), `condition`,
  `gold` (the HotpotQA answer), `fake` (the planted answer in the contradictory condition), `answer`, `confidence`,
  `valid_json`.
- `summary.json`, `summary.md`: answered rates, accuracy, unsupported-answer rate and a confidence-gate sweep.

Search-result text is not included; the repository's code rebuilds it from HotpotQA with a fixed seed.

## Key result
With no search results, the models abstained (0-4% answered). With conflicting sources, 62-91% still answered and
almost never flagged the conflict. Llama models reported confidence of 90+ almost always, so a confidence gate did
nothing for them.

## Licence
CC BY-SA 4.0, because the `gold` answers come from HotpotQA (Yang et al., 2018; CC BY-SA 4.0). Model outputs were
produced by Muzammal Hussain.

## Citation
Hussain, M. (2026). LLM Abstention Under Weak Evidence. https://github.com/MHKhan50/llm-abstention-under-weak-evidence
