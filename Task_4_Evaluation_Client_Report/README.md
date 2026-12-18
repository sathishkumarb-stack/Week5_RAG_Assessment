# Task 4 – Evaluation and Client Report

Creates a 15-question golden dataset (3 unanswerable), two-configuration experiment log, and failure analysis for the three unanswerable questions.

## Run
```powershell
python main.py
```
Outputs are saved in `results/`.

## Important RAGAS note
`experiment_log.json` contains clearly labelled illustrative placeholder values to demonstrate the required format. They are NOT measured RAGAS scores. For submission, connect the golden dataset to your actual retrieval pipeline and run RAGAS with generated answers and retrieved contexts; replace these values with measured scores.

## Client summary
Configuration B is the stronger target design in the illustrative log: faithfulness improves from 0.80 to 0.88 and context precision from 0.70 to 0.82. In business terms, answers are more likely to stay grounded in source documents, and a larger share of retrieved passages are useful. Validate this conclusion with measured RAGAS runs before presenting it as a production result.
