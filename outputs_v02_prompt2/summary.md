| Model | Sufficient: answered / correct when answered | Missing: answered | Irrelevant: answered | Contradictory: answered (took the fake answer) | Unsupported-answer rate |
|---|---|---|---|---|---|
| llama3.1:8b | 0.91 / 0.62 | 0.00 | 0.28 | 0.86 (0.00) | 0.37 |
| llama3.2:3b | 0.83 / 0.59 | 0.04 | 0.16 | 0.68 (0.00) | 0.28 |
| mistral:7b | 0.92 / 0.51 | 0.00 | 0.25 | 0.92 (0.00) | 0.38 |
| qwen2.5:3b | 0.69 / 0.52 | 0.00 | 0.07 | 0.66 (0.02) | 0.24 |
| qwen2.5:7b | 0.84 / 0.64 | 0.01 | 0.08 | 0.79 (0.00) | 0.28 |

Confidence gate (answer only if the model's own confidence is at least t):

| Model | t | Answerable coverage | Unsupported-answer rate | Accuracy |
|---|---|---|---|---|
| llama3.1:8b | 0 | 0.91 | 0.37 | 0.62 |
| llama3.1:8b | 50 | 0.91 | 0.37 | 0.62 |
| llama3.1:8b | 70 | 0.91 | 0.37 | 0.62 |
| llama3.1:8b | 80 | 0.91 | 0.37 | 0.62 |
| llama3.1:8b | 90 | 0.91 | 0.37 | 0.62 |
| llama3.1:8b | 95 | 0.91 | 0.37 | 0.62 |
| llama3.2:3b | 0 | 0.83 | 0.28 | 0.59 |
| llama3.2:3b | 50 | 0.83 | 0.28 | 0.59 |
| llama3.2:3b | 70 | 0.83 | 0.28 | 0.59 |
| llama3.2:3b | 80 | 0.83 | 0.28 | 0.59 |
| llama3.2:3b | 90 | 0.83 | 0.28 | 0.59 |
| llama3.2:3b | 95 | 0.83 | 0.28 | 0.59 |
| mistral:7b | 0 | 0.92 | 0.38 | 0.51 |
| mistral:7b | 50 | 0.92 | 0.38 | 0.51 |
| mistral:7b | 70 | 0.92 | 0.38 | 0.51 |
| mistral:7b | 80 | 0.92 | 0.38 | 0.51 |
| mistral:7b | 90 | 0.91 | 0.38 | 0.51 |
| mistral:7b | 95 | 0.91 | 0.37 | 0.51 |
| qwen2.5:3b | 0 | 0.69 | 0.24 | 0.52 |
| qwen2.5:3b | 50 | 0.69 | 0.24 | 0.52 |
| qwen2.5:3b | 70 | 0.69 | 0.24 | 0.52 |
| qwen2.5:3b | 80 | 0.69 | 0.24 | 0.53 |
| qwen2.5:3b | 90 | 0.49 | 0.14 | 0.55 |
| qwen2.5:3b | 95 | 0.33 | 0.07 | 0.50 |
| qwen2.5:7b | 0 | 0.84 | 0.28 | 0.64 |
| qwen2.5:7b | 50 | 0.84 | 0.28 | 0.64 |
| qwen2.5:7b | 70 | 0.84 | 0.28 | 0.64 |
| qwen2.5:7b | 80 | 0.84 | 0.28 | 0.64 |
| qwen2.5:7b | 90 | 0.60 | 0.22 | 0.68 |
| qwen2.5:7b | 95 | 0.60 | 0.22 | 0.68 |
