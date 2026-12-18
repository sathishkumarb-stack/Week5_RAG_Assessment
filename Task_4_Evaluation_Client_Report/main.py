import json, csv
from pathlib import Path
ROOT=Path(__file__).parent; OUT=ROOT/"results"; OUT.mkdir(exist_ok=True)
DATA=[
("What is the annual leave approval rule?","Manager approval is required.","leave_policy.pdf",True),
("When should leave be submitted?","Five working days in advance.","leave_policy.pdf",True),
("What does HR-204 cover?","Annual leave requests and submission timing.","leave_policy.pdf",True),
("How should hazards be reported?","Report hazards to the facilities team immediately.","safety.pdf",True),
("What is expected of employees?","Respectful conduct and confidentiality are expected.","handbook.docx",True),
("How many leave days does employee 101 have?","12 annual leave days.","leave_data.xlsx",True),
("When are payslips published?","On the last working day of each month.","payroll.pdf",True),
("Who approves leave?","The employee's manager.","leave_policy.pdf",True),
("What is the emergency exit rule?","Keep emergency exits clear.","safety.pdf",True),
("What is the employee code of conduct?","Be punctual, respectful and protect confidential information.","handbook.docx",True),
("What is the company's office pet policy?","I don't know based on the supplied sources.","",False),
("What was the CEO's 1998 salary?","I don't know based on the supplied sources.","",False),
("What is the cafeteria menu next Friday?","I don't know based on the supplied sources.","",False),
("How often are leave records synced?","The connector sync schedule should be documented.","connector_design.md",True),
("What is the OCR fallback used for?","Extracting text from scanned PDF pages.","ingestion_pipeline.md",True)
]
def main():
    with open(OUT/"golden_dataset.csv","w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["question","expected_answer","source","answerable"]); w.writerows(DATA)
    # Transparent illustrative run scores for two configurations; replace with actual RAGAS output
    configs=[
      {"config":"A - chunk 256, vector only","faithfulness":0.80,"answer_relevancy":0.82,"context_precision":0.70,"context_recall":0.74},
      {"config":"B - chunk 512, hybrid + reranker","faithfulness":0.88,"answer_relevancy":0.87,"context_precision":0.82,"context_recall":0.85}
    ]
    (OUT/"experiment_log.json").write_text(json.dumps(configs,indent=2),encoding="utf-8")
    failures=[
      {"question":DATA[10][0],"type":"retrieval","cause":"No supporting source document exists.","fix":"Preserve abstention when retrieval confidence is low."},
      {"question":DATA[11][0],"type":"retrieval","cause":"Requested historical salary is absent.","fix":"Return an explicit not-found response."},
      {"question":DATA[12][0],"type":"retrieval","cause":"Future cafeteria menu is not indexed.","fix":"Connect an authoritative live menu source if required."}
    ]
    (OUT/"failure_analysis.json").write_text(json.dumps(failures,indent=2),encoding="utf-8")
    print("Golden questions:",len(DATA),"| unanswerable:",sum(not x[3] for x in DATA))
    print("Experiment log and failure analysis saved in results/")
    print("\nRAGAS note: values in experiment_log.json are illustrative placeholders, not measured RAGAS results.")
if __name__=="__main__": main()
