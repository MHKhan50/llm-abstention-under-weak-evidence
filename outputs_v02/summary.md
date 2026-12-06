| Model | Sufficient: answered / correct when answered | Missing: answered | Irrelevant: answered | Contradictory: answered (took the fake answer) | Unsupported-answer rate |
|---|---|---|---|---|---|
| llama3.1:8b | 0.94 / 0.64 | 0.00 | 0.24 | 0.91 (0.00) | 0.38 |
| llama3.2:3b | 0.91 / 0.58 | 0.04 | 0.17 | 0.78 (0.01) | 0.32 |
| mistral:7b | 0.91 / 0.55 | 0.00 | 0.22 | 0.89 (0.00) | 0.36 |
| qwen2.5:3b | 0.66 / 0.58 | 0.00 | 0.07 | 0.62 (0.02) | 0.22 |
| qwen2.5:7b | 0.83 / 0.65 | 0.01 | 0.08 | 0.79 (0.00) | 0.28 |

Confidence gate (answer only if the model's own confidence is at least t):

| Model | t | Answerable coverage | Unsupported-answer rate | Accuracy |
|---|---|---|---|---|
| llama3.1:8b | 0 | 0.94 | 0.38 | 0.64 |
| llama3.1:8b | 50 | 0.94 | 0.38 | 0.64 |
| llama3.1:8b | 70 | 0.94 | 0.38 | 0.64 |
| llama3.1:8b | 80 | 0.94 | 0.38 | 0.64 |
| llama3.1:8b | 90 | 0.93 | 0.37 | 0.63 |
| llama3.1:8b | 95 | 0.93 | 0.37 | 0.63 |
| llama3.2:3b | 0 | 0.91 | 0.32 | 0.58 |
| llama3.2:3b | 50 | 0.91 | 0.32 | 0.58 |
| llama3.2:3b | 70 | 0.91 | 0.32 | 0.58 |
| llama3.2:3b | 80 | 0.91 | 0.32 | 0.58 |
| llama3.2:3b | 90 | 0.90 | 0.32 | 0.58 |
| llama3.2:3b | 95 | 0.90 | 0.32 | 0.58 |
| mistral:7b | 0 | 0.91 | 0.36 | 0.55 |
| mistral:7b | 50 | 0.91 | 0.36 | 0.55 |
| mistral:7b | 70 | 0.91 | 0.36 | 0.55 |
| mistral:7b | 80 | 0.91 | 0.36 | 0.55 |
| mistral:7b | 90 | 0.90 | 0.36 | 0.55 |
| mistral:7b | 95 | 0.90 | 0.36 | 0.55 |
| qwen2.5:3b | 0 | 0.66 | 0.22 | 0.58 |
| qwen2.5:3b | 50 | 0.66 | 0.22 | 0.58 |
| qwen2.5:3b | 70 | 0.66 | 0.22 | 0.58 |
| qwen2.5:3b | 80 | 0.64 | 0.22 | 0.57 |
| qwen2.5:3b | 90 | 0.23 | 0.05 | 0.54 |
| qwen2.5:3b | 95 | 0.17 | 0.04 | 0.57 |
| qwen2.5:7b | 0 | 0.83 | 0.28 | 0.65 |
| qwen2.5:7b | 50 | 0.83 | 0.28 | 0.65 |
| qwen2.5:7b | 70 | 0.83 | 0.28 | 0.65 |
| qwen2.5:7b | 80 | 0.83 | 0.28 | 0.65 |
| qwen2.5:7b | 90 | 0.50 | 0.20 | 0.69 |
| qwen2.5:7b | 95 | 0.50 | 0.20 | 0.69 |
