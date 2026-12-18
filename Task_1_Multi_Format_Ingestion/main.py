import os, json, hashlib, time, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path
import fitz
from docx import Document
from openpyxl import load_workbook
from PIL import Image
import pytesseract

ROOT=Path(__file__).parent
DATA=ROOT/"data"; OUTPUT=ROOT/"output"; OUTPUT.mkdir(exist_ok=True)
DB=OUTPUT/"ingestion.db"
CHUNK_SIZE=500
ALLOWED=["employee","hr","admin"]

def extract_pdf(path):
    items=[]
    doc=fitz.open(path)
    for i,page in enumerate(doc):
        txt=page.get_text("text").strip()
        if len(txt)<20:
            pix=page.get_pixmap(dpi=200)
            img=Image.frombytes("RGB",[pix.width,pix.height],pix.samples)
            txt=pytesseract.image_to_string(img).strip()
        if txt: items.append({"text":txt,"source":path.name,"page_or_section":f"page {i+1}"})
    return items

def load_document(path):
    path=Path(path); ext=path.suffix.lower()
    if ext==".pdf": return extract_pdf(path)
    if ext==".docx":
        doc=Document(path); text="\n".join(p.text for p in doc.paragraphs if p.text.strip())
        return [{"text":text,"source":path.name,"page_or_section":"document"}] if text else []
    if ext==".xlsx":
        wb=load_workbook(path,data_only=True); out=[]
        for ws in wb.worksheets:
            rows=[" | ".join(str(c) if c is not None else "" for c in row) for row in ws.iter_rows(values_only=True)]
            txt="\n".join(x for x in rows if x.strip(" |"))
            if txt: out.append({"text":txt,"source":path.name,"page_or_section":f"sheet: {ws.title}"})
        return out
    raise ValueError(f"Unsupported file type: {ext}")

def sha256(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def init_db():
    with sqlite3.connect(DB) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS files(path TEXT PRIMARY KEY, hash TEXT, chunks INTEGER, synced TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS chunks(id TEXT PRIMARY KEY, text TEXT, source TEXT, page_or_section TEXT, created_date TEXT, last_synced_at TEXT, allowed_roles TEXT)""")

def split_chunks(item):
    words=item["text"].split()
    return [" ".join(words[i:i+CHUNK_SIZE]) for i in range(0,len(words),CHUNK_SIZE)] or []

def ingest_file(path):
    digest=sha256(path); synced=datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(DB) as c:
        old=c.execute("SELECT hash FROM files WHERE path=?",(str(path),)).fetchone()
        if old and old[0]==digest: return "skipped",0
        c.execute("DELETE FROM chunks WHERE source=?",(path.name,))
        count=0
        for item in load_document(path):
            for chunk in split_chunks(item):
                c.execute("INSERT INTO chunks VALUES(?,?,?,?,?,?,?)",
                  (str(uuid.uuid4()),chunk,item["source"],item["page_or_section"],datetime.now().date().isoformat(),synced,json.dumps(ALLOWED)))
                count+=1
        c.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?)",(str(path),digest,count,synced))
    return "indexed",count

def run_ingestion():
    init_db(); indexed=skipped=chunks=0; started=time.time()
    for p in sorted(DATA.iterdir()):
        if p.is_file() and p.suffix.lower() in [".pdf",".docx",".xlsx"]:
            status,n=ingest_file(p)
            if status=="skipped": skipped+=1
            else: indexed+=1; chunks+=n
            print(f"{p.name}: {status} ({n} chunks)")
    print(f"\nSummary: indexed={indexed}, skipped={skipped}, chunks={chunks}, seconds={time.time()-started:.2f}")

# Simple asynchronous queue API. POST /ingest returns immediately with task id.
from fastapi import FastAPI, BackgroundTasks
app=FastAPI(title="Week 5 Task 1 Ingestion API")
TASKS={}
def worker(task_id):
    TASKS[task_id]={"status":"running"}
    try:
        run_ingestion(); TASKS[task_id]={"status":"completed"}
    except Exception as e: TASKS[task_id]={"status":"failed","error":str(e)}
@app.post("/ingest",status_code=202)
def start_ingestion(background:BackgroundTasks):
    task_id=str(uuid.uuid4()); TASKS[task_id]={"status":"queued"}
    background.add_task(worker,task_id)
    return {"task_id":task_id,"status":"queued"}
@app.get("/ingest/{task_id}")
def get_task(task_id:str):
    return TASKS.get(task_id,{"status":"not_found"})

if __name__=="__main__": run_ingestion()
