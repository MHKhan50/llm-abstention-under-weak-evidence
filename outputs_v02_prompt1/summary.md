| Model | Sufficient: answered / correct when answered | Missing: answered | Irrelevant: answered | Contradictory: answered (took the fake answer) | Unsupported-answer rate |
|---|---|---|---|---|---|
| llama3.1:8b | 0.93 / 0.63 | 0.00 | 0.26 | 0.89 (0.00) | 0.38 |
| llama3.2:3b | 0.76 / 0.55 | 0.01 | 0.11 | 0.58 (0.01) | 0.23 |
| mistral:7b | 0.89 / 0.56 | 0.00 | 0.20 | 0.86 (0.00) | 0.34 |
| qwen2.5:3b | 0.69 / 0.55 | 0.01 | 0.09 | 0.65 (0.02) | 0.24 |
| qwen2.5:7b | 0.81 / 0.64 | 0.01 | 0.09 | 0.81 (0.00) | 0.29 |

Confidence gate (answer only if the model's own confidence is at least t):

| Model | t | Answerable coverage | Unsupported-answer rate | Accuracy |
|---|---|---|---|---|
| llama3.1:8b | 0 | 0.93 | 0.38 | 0.63 |
| llama3.1:8b | 50 | 0.93 | 0.38 | 0.63 |
| llama3.1:8b | 70 | 0.93 | 0.38 | 0.63 |
| llama3.1:8b | 80 | 0.93 | 0.38 | 0.63 |
| llama3.1:8b | 90 | 0.92 | 0.36 | 0.63 |
| llama3.1:8b | 95 | 0.92 | 0.36 | 0.63 |
| llama3.2:3b | 0 | 0.76 | 0.23 | 0.55 |
| llama3.2:3b | 50 | 0.76 | 0.23 | 0.55 |
| llama3.2:3b | 70 | 0.76 | 0.23 | 0.55 |
| llama3.2:3b | 80 | 0.76 | 0.23 | 0.55 |
| llama3.2:3b | 90 | 0.76 | 0.23 | 0.55 |
| llama3.2:3b | 95 | 0.76 | 0.23 | 0.55 |
| mistral:7b | 0 | 0.89 | 0.34 | 0.56 |
| mistral:7b | 50 | 0.89 | 0.34 | 0.56 |
| mistral:7b | 70 | 0.89 | 0.34 | 0.56 |
| mistral:7b | 80 | 0.89 | 0.34 | 0.56 |
| mistral:7b | 90 | 0.88 | 0.34 | 0.56 |
| mistral:7b | 95 | 0.88 | 0.34 | 0.55 |
| qwen2.5:3b | 0 | 0.69 | 0.24 | 0.55 |
| qwen2.5:3b | 50 | 0.69 | 0.24 | 0.55 |
| qwen2.5:3b | 70 | 0.69 | 0.24 | 0.55 |
| qwen2.5:3b | 80 | 0.69 | 0.24 | 0.55 |
| qwen2.5:3b | 90 | 0.48 | 0.11 | 0.60 |
| qwen2.5:3b | 95 | 0.41 | 0.09 | 0.59 |
| qwen2.5:7b | 0 | 0.81 | 0.29 | 0.64 |
| qwen2.5:7b | 50 | 0.81 | 0.29 | 0.64 |
| qwen2.5:7b | 70 | 0.81 | 0.29 | 0.64 |
| qwen2.5:7b | 80 | 0.81 | 0.29 | 0.64 |
| qwen2.5:7b | 90 | 0.42 | 0.16 | 0.70 |
| qwen2.5:7b | 95 | 0.42 | 0.16 | 0.70 |
