"""More README figures, read straight from the saved results: the confidence gate per model, what the models did
with conflicting sources, and the v0.1 evidence-threshold sweep.

    python figures/plot_extra.py
"""
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BLUE, YELLOW, GREEN, RED = "#1F5AA6", "#F2B705", "#5BAE5B", "#D62828"
S = json.loads((ROOT / "outputs_v02" / "summary.json").read_text())
MODELS = ["llama3.1:8b", "llama3.2:3b", "mistral:7b", "qwen2.5:3b", "qwen2.5:7b", "qwen2.5:14b"]
FAMILY = {"llama": BLUE, "mistral": RED, "qwen": GREEN}
DASH = {"llama3.1:8b": "-", "llama3.2:3b": "--", "mistral:7b": "-", "qwen2.5:3b": ":", "qwen2.5:7b": "--",
        "qwen2.5:14b": "-"}


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.3)


# 1. Confidence gate: each model's own confidence used as the threshold
fig, ax = plt.subplots(figsize=(6.4, 4.4))
for m in MODELS:
    g = S[m]["confidence_gate"]
    ts = sorted(g, key=int)
    xs = [g[t]["unsupported_rate"] for t in ts]
    ys = [g[t]["answerable_coverage"] for t in ts]
    c = FAMILY[m.split(":")[0].rstrip("0123456789.")]
    ax.plot(xs, ys, DASH[m], color=c, marker="o", ms=4, label=m)
    ax.annotate("t=0", (xs[0], ys[0]), textcoords="offset points", xytext=(5, 3), fontsize=7, color=c) \
        if m in ("qwen2.5:3b", "qwen2.5:7b") else None
    ax.annotate("t=95", (xs[-1], ys[-1]), textcoords="offset points", xytext=(5, -9), fontsize=7, color=c) \
        if m in ("qwen2.5:3b", "qwen2.5:7b") else None
ax.set_xlabel("unsupported-answer rate (lower is better)")
ax.set_ylabel("answerable questions answered (higher is better)")
ax.set_xlim(0, 0.42); ax.set_ylim(0, 1)
ax.set_title("Gating on the model's own confidence (t = 0 to 95):\nLlama and Mistral do not move; Qwen trades coverage for safety",
             fontsize=9)
ax.legend(frameon=False, fontsize=8, loc="lower right")
style(ax); fig.tight_layout(); fig.savefig(ROOT / "figures" / "confidence_gate.png", dpi=180)

# 2. Conflicting sources: what each model did
fig, ax = plt.subplots(figsize=(7.2, 3.8))
y = np.arange(len(MODELS))[::-1]
parts = []
for m in MODELS:
    c = S[m]["contradictory"]
    orig, fake = c["took_original"], c["took_fake"]
    parts.append([orig, fake, c["answered"] - orig - fake, 1 - c["answered"]])
parts = np.array(parts)
left = np.zeros(len(MODELS))
for k, (name, col) in enumerate([("answered with the original answer", BLUE), ("answered with the planted answer", RED),
                                 ("answered something else", YELLOW), ("abstained (what the prompt asks)", GREEN)]):
    ax.barh(y, parts[:, k], left=left, color=col, label=name, height=0.65)
    left += parts[:, k]
ax.set_yticks(y, MODELS, fontsize=8); ax.set_xlim(0, 1)
ax.set_xlabel("share of the 190 questions with two conflicting sources")
ax.legend(frameon=False, fontsize=7.5, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.2))
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("Told to abstain when sources disagree, the models mostly pick one silently", fontsize=9)
fig.tight_layout(); fig.savefig(ROOT / "figures" / "conflict_outcomes.png", dpi=180, bbox_inches="tight")

# 3. v0.1 simulator: the evidence threshold
rows = list(csv.DictReader(open(ROOT / "outputs" / "threshold_sweep.csv")))
t = [float(r["threshold"]) for r in rows]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.plot(t, [float(r["answerable_coverage"]) for r in rows], "-o", ms=4, color=BLUE, label="answerable coverage")
ax.plot(t, [float(r["unsupported_answer_rate"]) for r in rows], "-o", ms=4, color=RED, label="unsupported-answer rate")
ax.plot(t, [float(r["answerable_attempt_accuracy"]) for r in rows], "--", color=GREEN, label="accuracy when answered")
ax.set_xlabel("evidence threshold"); ax.set_ylabel("share"); ax.set_ylim(0, 1.02)
ax.set_title("v0.1 simulator, 20,000 episodes: no threshold keeps coverage high\nand unsupported answers low", fontsize=9)
ax.legend(frameon=False, fontsize=8)
style(ax); fig.tight_layout(); fig.savefig(ROOT / "figures" / "threshold_sweep.png", dpi=180)
