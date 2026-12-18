# Task 3 – Enterprise Data and Security

## Included
- Parameterized, read-only SQLite tools: `get_leave_balance(emp_id)` and `count_employees(department)`.
- Router: policy → RAG, data → SQL tool, mixed → both.
- Role filtering: HR-only document is excluded for `employee`.
- Arbitrary SQL is not exposed; destructive SQL is rejected.
- Google Drive connector design: 15-minute sync, modified-time/content-hash comparison, and `last_synced_at`.

## Run
```powershell
python main.py
```
The sample database is created automatically at `database/hr.db`. The connector is provided as a design as permitted by the assessment.
