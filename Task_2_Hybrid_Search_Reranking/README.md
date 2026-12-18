# Task 2 – Hybrid Search and Reranking

Builds BM25 and vector indexes over identical chunks, combines rankings with Reciprocal Rank Fusion (RRF), retrieves top 20 and reranks to top 5 with a cross-encoder. Runs 10 exact-code and semantic questions and reports hit rate at top 3.

## Run
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```
First run downloads the SentenceTransformer and cross-encoder models, so internet access is required. Results are saved to `results/comparison.json`.
