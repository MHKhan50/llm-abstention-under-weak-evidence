#!/bin/bash
# RAB v0.2 on a Mac: 200 HotpotQA questions x 4 evidence conditions x 4 local models (about 3-4 hours on an M4).
# Resumable; commits and pushes outputs_v02 when done.
set -e
cd "$(dirname "$0")/.."
curl -s http://localhost:11434/api/tags >/dev/null || { echo "Start Ollama first (open the Ollama app)."; exit 1; }
python3 -m pip install --user -q datasets
python3 -m unittest discover -s tests
PYTHONPATH=src python3 -m rab.llm --n 200
git add outputs_v02 && git commit -qm "RAB v0.2 results: four local models on real evidence" && git push -q && echo "Pushed."
