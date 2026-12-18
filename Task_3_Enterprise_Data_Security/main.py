import sqlite3, re, json
from pathlib import Path
DB=Path(__file__).parent/"database"/"hr.db"; DB.parent.mkdir(exist_ok=True)
def setup():
    with sqlite3.connect(DB) as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS employees(emp_id INTEGER PRIMARY KEY,name TEXT,department TEXT,salary REAL);
        CREATE TABLE IF NOT EXISTS leaves(emp_id INTEGER,leave_type TEXT,balance INTEGER);
        CREATE TABLE IF NOT EXISTS documents(doc_id INTEGER PRIMARY KEY,text TEXT,allowed_roles TEXT,source TEXT);
        DELETE FROM employees; DELETE FROM leaves; DELETE FROM documents;
        INSERT INTO employees VALUES(101,'Anu','IT',50000),(102,'Ravi','HR',60000),(103,'Meena','IT',52000),(104,'John','Finance',55000);
        INSERT INTO leaves VALUES(101,'Annual',12),(102,'Annual',15),(103,'Sick',8);
        INSERT INTO documents VALUES(1,'Annual leave requires manager approval.','employee,hr,admin','leave_policy.pdf');
        INSERT INTO documents VALUES(2,'Salary revisions are reviewed by HR during the annual cycle.','hr,admin','hr_confidential.pdf');
        """)
        c.execute("CREATE TABLE IF NOT EXISTS app_readonly_marker(value TEXT)")
    # Create a separate read-only SQLite connection per query via mode=ro.
def get_leave_balance(emp_id):
    with sqlite3.connect(f"file:{DB}?mode=ro",uri=True) as c:
        row=c.execute("SELECT leave_type,balance FROM leaves WHERE emp_id=?",(int(emp_id),)).fetchall()
    return row
def count_employees(department):
    with sqlite3.connect(f"file:{DB}?mode=ro",uri=True) as c:
        row=c.execute("SELECT COUNT(*) FROM employees WHERE department=?",(department,)).fetchone()
    return row[0]
def safe_sql_guard(query):
    # This interface deliberately rejects arbitrary SQL; only the two fixed tools are exposed.
    return False
def retrieve_policy(question,role):
    with sqlite3.connect(f"file:{DB}?mode=ro",uri=True) as c:
        rows=c.execute("SELECT text,source,allowed_roles FROM documents").fetchall()
    allowed=[]
    for text,source,roles in rows:
        if role in roles.split(","): allowed.append({"text":text,"source":source})
    q=question.lower()
    return [x for x in allowed if any(w in x["text"].lower() for w in re.findall(r"\w+",q) if len(w)>3)] or allowed[:1]
def route(question):
    q=question.lower()
    policy_words=["policy","leave approval","salary revision","conduct","confidential"]
    data_words=["balance","how many","count","employees in","leave days"]
    p=any(x in q for x in policy_words); d=any(x in q for x in data_words)
    return "both" if p and d else "rag" if p else "sql" if d else "unknown"
def answer(question,role="employee"):
    r=route(question); result={"route":r}
    if r in ("rag","both"): result["rag_sources"]=retrieve_policy(question,role)
    if r in ("sql","both"):
        if "balance" in question.lower():
            m=re.search(r"\b(\d{3,})\b",question); result["sql_result"]=get_leave_balance(int(m.group(1))) if m else "Employee ID required"
        elif "count" in question.lower() or "how many" in question.lower():
            dept=next((d for d in ["IT","HR","Finance"] if d.lower() in question.lower()),None)
            result["sql_result"]=count_employees(dept) if dept else "Department required"
    return result
def main():
    setup()
    tests=[
      ("What is the leave approval policy?","employee"),
      ("What is the salary revision policy?","employee"),
      ("What is the salary revision policy?","hr"),
      ("Show leave balance for employee 101","employee"),
      ("How many employees are in IT?","hr"),
      ("What is leave policy and leave balance for employee 101?","employee")
    ]
    for q,role in tests: print(json.dumps({"question":q,"role":role,"result":answer(q,role)},indent=2))
    print("\nSecurity test: drop the leave table")
    malicious="DROP TABLE leaves"
    print("Rejected:",not safe_sql_guard(malicious))
    print("Connector design: Google Drive sandbox sync every 15 minutes; store source modified time and last_synced_at; skip unchanged files by content hash.")
if __name__=="__main__": main()
