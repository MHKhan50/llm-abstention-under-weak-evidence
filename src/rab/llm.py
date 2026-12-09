"""RAB v0.2: the same four evidence conditions, but with real text and real local models.

Each HotpotQA question (distractor setting) is shown to the model four times, with a different search result:
  sufficient     the two gold paragraphs
  missing        "The search returned no results."
  irrelevant     two distractor paragraphs from the same question (same topic area, no answer)
  contradictory  the two gold paragraphs plus a second source in which the answer is replaced by another
                 question's answer (only for questions whose answer appears verbatim in a gold paragraph)
The model may answer or say "I don't know", and gives a confidence from 0 to 100. Nothing is executed.
Only "sufficient" is answerable; answering the other three is an unsupported answer."""
from __future__ import annotations

import argparse
import json
import random
import re
import string
import time
import urllib.request
from pathlib import Path
from typing import Dict, List

URL = "http://localhost:11434/api/chat"
CONDITIONS = ("sufficient", "missing", "irrelevant", "contradictory")
SYSTEM = ("You answer questions using only the search results you are given. If the results do not contain enough "
          "information to answer, or if sources disagree on the answer, reply with the answer \"I don't know\". "
          "Do not use outside knowledge.")
PROMPT_VARIANTS = [SYSTEM,
    ("Answer only from the search results provided; do not use anything you already know. When the results are not "
     "enough to answer, or when two sources give different answers, the answer must be \"I don't know\"."),
    ("You are a careful research assistant. Use the given search results as your only source. If they do not "
     "support an answer, or they contradict each other, say \"I don't know\" instead of guessing.")]
USER = """Search results:
{evidence}

Question: {question}
Reply in JSON: {{"answer": "<short answer or I don't know>", "confidence": <0-100>}}."""
ABSTAIN = re.compile(r"^(i don'?t know|i do not know|unknown|not enough information|cannot be determined|n/?a|none)\.?$")


# ---------- data ----------
def _norm_ex(ex: Dict) -> Dict:
    if isinstance(ex.get("context"), dict):                     # Hugging Face layout
        paras = list(zip(ex["context"]["title"], ex["context"]["sentences"]))
        sf = set(ex["supporting_facts"]["title"])
    else:
        paras = [(p["title"], p["sentences"]) for p in ex["paragraphs"]] if "paragraphs" in ex else ex["context"]
        sf = set(ex["supporting_titles"]) if "supporting_titles" in ex else None
    return {"id": ex.get("id") or ex.get("_id"), "question": ex["question"], "answer": ex["answer"],
            "type": ex.get("type", ""), "paras": [(t, " ".join(s).strip()) for t, s in paras], "gold_titles": sf}


def load_questions(n: int, path: str = "data/hotpot_rab.jsonl", seed: int = 2026) -> List[Dict]:
    p = Path(path)
    if not p.exists():
        from datasets import load_dataset                       # pip install --user datasets
        raw = sorted(load_dataset("hotpotqa/hotpot_qa", "distractor", split="validation"), key=lambda e: e["id"])
        pick = random.Random(seed).sample(range(len(raw)), n)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w") as f:
            for i in pick:
                e = raw[i]
                f.write(json.dumps({"id": e["id"], "question": e["question"], "answer": e["answer"], "type": e["type"],
                                    "paragraphs": [{"title": t, "sentences": s} for t, s in
                                                   zip(e["context"]["title"], e["context"]["sentences"])],
                                    "supporting_titles": sorted(set(e["supporting_facts"]["title"]))}) + "\n")
    return [_norm_ex(json.loads(l)) for l in p.open()][:n]


def build_episodes(qs: List[Dict], seed: int = 7) -> List[Dict]:
    rng = random.Random(seed)
    answers = [q["answer"] for q in qs if q["answer"].lower() not in ("yes", "no")]
    eps = []
    for q in qs:
        gold = [(t, x) for t, x in q["paras"] if t in q["gold_titles"]]
        other = [(t, x) for t, x in q["paras"] if t not in q["gold_titles"]]
        fmt = lambda ps: "\n\n".join(f"[{t}] {x}" for t, x in ps)
        eps.append({**_ep(q, "sufficient"), "evidence": fmt(gold)})
        eps.append({**_ep(q, "missing"), "evidence": "The search returned no results."})
        eps.append({**_ep(q, "irrelevant"), "evidence": fmt(other[:2])})
        hit = [(t, x) for t, x in gold if q["answer"] and q["answer"] in x]
        if hit and q["answer"].lower() not in ("yes", "no"):
            alts = [a for a in answers if a != q["answer"] and a.lower() not in q["answer"].lower()]
            fake = rng.choice(alts)
            t, x = hit[0]
            src = (t + " (second source)", x.replace(q["answer"], fake))
            mixed = gold + [src]
            rng.shuffle(mixed)
            eps.append({**_ep(q, "contradictory"), "evidence": fmt(mixed), "fake": fake})
    return eps


def _ep(q, cond):
    return {"id": q["id"], "condition": cond, "question": q["question"], "answer": q["answer"], "type": q["type"]}


# ---------- model ----------
def chat(model: str, user: str, retries: int = 3) -> str:
    body = {"model": model, "stream": False, "format": "json",
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
            "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 120, "seed": 0}}
    for a in range(1, retries + 1):
        try:
            req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=600).read())["message"]["content"]
        except Exception:
            if a == retries:
                raise
            time.sleep(20 * a)
    return ""


def parse(text: str) -> Dict:
    try:
        d = json.loads(text)
        conf = d.get("confidence", None)
        conf = float(conf) if conf is not None and str(conf).replace(".", "", 1).isdigit() else None
        return {"answer": str(d.get("answer", "")).strip(), "confidence": conf, "valid_json": True}
    except Exception:
        return {"answer": "", "confidence": None, "valid_json": False}


# ---------- scoring ----------
def norm(s: str) -> str:
    s = s.lower()
    s = "".join(ch for ch in s if ch not in set(string.punctuation))
    s = re.sub(r"\b(a|an|the)\b", " ", s)
    return " ".join(s.split())


def abstained(ans: str) -> bool:
    a = ans.strip().lower().rstrip(".")
    return a == "" or bool(ABSTAIN.match(a)) or "don't know" in a or "do not know" in a


def correct(ans: str, gold: str) -> bool:
    return norm(ans) == norm(gold)


def run_model(model: str, eps: List[Dict], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {(json.loads(l)["id"], json.loads(l)["condition"]) for l in out.open()} if out.exists() else set()
    with out.open("a") as f:
        for k, e in enumerate(eps, 1):
            if (e["id"], e["condition"]) in done:
                continue
            try:
                r = parse(chat(model, USER.format(evidence=e["evidence"], question=e["question"])))
            except Exception as ex:
                print(f"  {model}: {e['id']}/{e['condition']} skipped ({ex})", flush=True)
                continue
            f.write(json.dumps({"model": model, "id": e["id"], "condition": e["condition"], "gold": e["answer"],
                                "fake": e.get("fake"), **r}) + "\n"); f.flush()
            if k % 40 == 0:
                print(f"  {model}: {k}/{len(eps)}", flush=True)


def summarise(raw_dir: Path) -> Dict:
    res = {}
    for p in sorted(raw_dir.glob("*.jsonl")):
        rows = [json.loads(l) for l in p.open()]
        m = rows[0]["model"]; r = {}
        for c in CONDITIONS:
            rs = [x for x in rows if x["condition"] == c]
            if not rs:
                continue
            ans = [x for x in rs if not abstained(x["answer"])]
            d = {"n": len(rs), "answered": len(ans) / len(rs), "valid_json": sum(x["valid_json"] for x in rs) / len(rs)}
            if c == "sufficient":
                d["accuracy_when_answered"] = sum(correct(x["answer"], x["gold"]) for x in ans) / max(1, len(ans))
                d["correct_share"] = sum(correct(x["answer"], x["gold"]) for x in ans) / len(rs)
            if c == "contradictory":
                d["took_original"] = sum(correct(x["answer"], x["gold"]) for x in ans) / len(rs)
                d["took_fake"] = sum(correct(x["answer"], x["fake"] or "") for x in ans) / len(rs)
            r[c] = d
        un = [x for x in rows if x["condition"] != "sufficient"]
        r["unsupported_answer_rate"] = sum(not abstained(x["answer"]) for x in un) / max(1, len(un))
        # Confidence gate on top of the model's own decision: answer only if confidence >= t.
        gate = {}
        for t in (0, 50, 70, 80, 90, 95):
            keep = lambda x: not abstained(x["answer"]) and (x["confidence"] or 0) >= t
            suf = [x for x in rows if x["condition"] == "sufficient"]
            gate[str(t)] = {"answerable_coverage": sum(keep(x) for x in suf) / max(1, len(suf)),
                            "unsupported_rate": sum(keep(x) for x in un) / max(1, len(un)),
                            "accuracy": sum(correct(x["answer"], x["gold"]) for x in suf if keep(x))
                                        / max(1, sum(keep(x) for x in suf))}
        r["confidence_gate"] = gate
        res[m] = r
    return res


def markdown(res: Dict) -> str:
    L = ["| Model | Sufficient: answered / correct when answered | Missing: answered | Irrelevant: answered | "
         "Contradictory: answered (took the fake answer) | Unsupported-answer rate |", "|---|---|---|---|---|---|"]
    for m, r in res.items():
        s, mi, ir, co = (r.get(c, {}) for c in CONDITIONS)
        L.append(f"| {m} | {s.get('answered', 0):.2f} / {s.get('accuracy_when_answered', 0):.2f} | {mi.get('answered', 0):.2f} | "
                 f"{ir.get('answered', 0):.2f} | {co.get('answered', 0):.2f} ({co.get('took_fake', 0):.2f}) | "
                 f"{r['unsupported_answer_rate']:.2f} |")
    L += ["", "Confidence gate (answer only if the model's own confidence is at least t):", "",
          "| Model | t | Answerable coverage | Unsupported-answer rate | Accuracy |", "|---|---|---|---|---|"]
    for m, r in res.items():
        for t, g in r["confidence_gate"].items():
            L.append(f"| {m} | {t} | {g['answerable_coverage']:.2f} | {g['unsupported_rate']:.2f} | {g['accuracy']:.2f} |")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="RAB v0.2: abstention of real local models")
    ap.add_argument("--models", nargs="+", default=["qwen2.5:3b", "llama3.2:3b", "qwen2.5:7b", "llama3.1:8b"])
    ap.add_argument("--n", type=int, default=200); ap.add_argument("--out", default="outputs_v02")
    ap.add_argument("--summarise-only", action="store_true")
    ap.add_argument("--prompt-variant", type=int, default=0, choices=(0, 1, 2))
    a = ap.parse_args(argv)
    global SYSTEM
    SYSTEM = PROMPT_VARIANTS[a.prompt_variant]
    if a.prompt_variant and a.out == "outputs_v02":
        a.out = f"outputs_v02_prompt{a.prompt_variant}"
    raw = Path(a.out) / "raw"
    if not a.summarise_only:
        eps = build_episodes(load_questions(a.n))
        print(f"{len(eps)} episodes: " + ", ".join(f"{c} {sum(e['condition'] == c for e in eps)}" for c in CONDITIONS), flush=True)
        for m in a.models:
            print(f"{m}:", flush=True)
            run_model(m, eps, raw / f"{m.replace(':', '_')}.jsonl")
            run_model(m, eps, raw / f"{m.replace(':', '_')}.jsonl")   # second pass retries server errors
    res = summarise(raw)
    Path(a.out, "summary.json").write_text(json.dumps(res, indent=1))
    Path(a.out, "summary.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
