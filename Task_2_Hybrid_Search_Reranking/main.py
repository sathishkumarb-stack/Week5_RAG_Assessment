import re, json
from pathlib import Path
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

ROOT=Path(__file__).parent
DOCS=[
("policy.txt","HR-204: Annual leave requests must be submitted five working days in advance. Managers approve leave requests."),
("safety.txt","Employees must keep emergency exits clear and report workplace hazards immediately."),
("conduct.txt","Professional conduct includes respectful communication, punctuality and confidentiality."),
("payroll.txt","Payslips are published on the last working day of each month.")
]
def tokens(s): return re.findall(r"[a-z0-9-]+",s.lower())
def load_chunks():
    out=[]
    for source,text in DOCS:
        for part in re.split(r"(?<=[.!?])\s+",text):
            out.append({"text":part,"source":source})
    return out
CHUNKS=load_chunks()
CORPUS=[tokens(x["text"]) for x in CHUNKS]
BM25=BM25Okapi(CORPUS)
MODEL=SentenceTransformer("all-MiniLM-L6-v2")
VECTORS=MODEL.encode([x["text"] for x in CHUNKS],normalize_embeddings=True)
RERANKER=CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

def bm25_search(q,k=20):
    scores=BM25.get_scores(tokens(q)); return sorted(range(len(scores)),key=lambda i:scores[i],reverse=True)[:k]
def vector_search(q,k=20):
    v=MODEL.encode([q],normalize_embeddings=True)
    scores=cosine_similarity(v,VECTORS)[0]
    return sorted(range(len(scores)),key=lambda i:scores[i],reverse=True)[:k]
def rrf(rankings,k=60):
    scores={}
    for ranking in rankings:
        for rank,idx in enumerate(ranking,1): scores[idx]=scores.get(idx,0)+1/(k+rank)
    return [i for i,_ in sorted(scores.items(),key=lambda x:x[1],reverse=True)]
def hybrid_search(q,k=20):
    return rrf([bm25_search(q,k),vector_search(q,k)])[:k]
def rerank(q,ids,top_n=5):
    pairs=[(q,CHUNKS[i]["text"]) for i in ids]
    scores=RERANKER.predict(pairs)
    return [i for i,_ in sorted(zip(ids,scores),key=lambda x:x[1],reverse=True)[:top_n]]
def evaluate():
    questions=[
      ("What is HR-204?","HR-204: Annual leave requests must be submitted five working days in advance."),
      ("How early should leave be requested?","HR-204: Annual leave requests must be submitted five working days in advance."),
      ("What does professional conduct mean?","Professional conduct includes respectful communication, punctuality and confidentiality."),
      ("When are payslips published?","Payslips are published on the last working day of each month."),
      ("What should staff do about hazards?","Employees must keep emergency exits clear and report workplace hazards immediately."),
      ("Which code covers annual leave?","HR-204: Annual leave requests must be submitted five working days in advance."),
      ("Should exits be blocked?","Employees must keep emergency exits clear and report workplace hazards immediately."),
      ("What is expected about confidentiality?","Professional conduct includes respectful communication, punctuality and confidentiality."),
      ("When does a manager approve leave?","Managers approve leave requests."),
      ("How many days before leave?","HR-204: Annual leave requests must be submitted five working days in advance.")
    ]
    methods={"BM25":bm25_search,"Vector":vector_search,"Hybrid":hybrid_search,
             "Hybrid + reranker":lambda q,k=20:rerank(q,hybrid_search(q,20),5)}
    rows=[]; hits={m:0 for m in methods}
    for q,gold in questions:
        row={"question":q}
        for name,fn in methods.items():
            ids=fn(q,20)
            ok=any(gold.lower() in CHUNKS[i]["text"].lower() or CHUNKS[i]["text"].lower() in gold.lower() for i in ids[:3])
            hits[name]+=int(ok); row[name]="hit" if ok else "miss"
        rows.append(row)
    print("Hit rate @3")
    for name,n in hits.items(): print(f"{name}: {n}/10")
    print(json.dumps(rows,indent=2))
    Path(ROOT/"results").mkdir(exist_ok=True)
    (ROOT/"results"/"comparison.json").write_text(json.dumps({"hit_rate":hits,"details":rows},indent=2),encoding="utf-8")
if __name__=="__main__":
    print("Hybrid top 5 for HR-204:")
    for i in rerank("What is HR-204?",hybrid_search("What is HR-204?",20),5): print(CHUNKS[i])
    evaluate()
