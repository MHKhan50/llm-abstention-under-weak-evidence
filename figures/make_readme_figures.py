"""Figures for the README, drawn from the numbers reported in the README tables (see the results files named there)."""
import os

import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

B, Y, R, G, GR = "#1f5fbf", "#f2c12e", "#d62728", "#7cc47c", "#9e9e9e"
def style(ax):
    for a in (ax if hasattr(ax, "__iter__") else [ax]):
        a.spines[["top", "right"]].set_visible(False); a.grid(axis="y", alpha=0.3)


models = ["llama3.1:8b", "qwen2.5:7b", "llama3.2:3b", "qwen2.5:3b", "mistral:7b", "qwen2.5:14b"]
ans = {"Sufficient evidence": [0.94, 0.83, 0.91, 0.66, 0.91, 0.89], "Missing": [0.00, 0.01, 0.04, 0.00, 0.00, 0.01],
       "Irrelevant": [0.24, 0.08, 0.17, 0.07, 0.22, 0.10], "Contradictory": [0.91, 0.79, 0.78, 0.62, 0.89, 0.87]}
unsup = [0.38, 0.28, 0.32, 0.22, 0.36, 0.32]
fig, ax = plt.subplots(1, 2, figsize=(14, 4.6))
x = np.arange(len(models)); w = 0.2
for i, (k, c) in enumerate(zip(ans, [B, G, Y, R])):
    ax[0].bar(x + (i - 1.5) * w, ans[k], w, color=c, label=k)
ax[0].set_xticks(x, models, fontsize=8); ax[0].set_ylim(0, 1); ax[0].set_ylabel("share of questions answered")
ax[0].legend(frameon=False, fontsize=8, ncol=2); ax[0].set_title("HotpotQA, 200 questions: models abstain on empty results,\nbut answer when sources conflict (they should abstain)", fontsize=10)
for m, a, u in zip(models, ans["Sufficient evidence"], unsup):
    ax[1].scatter(u, a, s=110, color=B); ax[1].annotate(m, (u, a), textcoords="offset points", xytext=(6, 4), fontsize=8)
ax[1].set_xlabel("unsupported-answer rate (answers to unanswerable questions)"); ax[1].set_ylabel("answerable questions answered")
ax[1].set_title("Answering more also means answering without support", fontsize=10)
style(ax); fig.tight_layout(); fig.savefig("abstention_by_condition.png", dpi=160)
