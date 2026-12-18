# Client Summary – RAG Evaluation

The evaluation plan uses 15 representative questions, including three questions that cannot be answered from the supplied source set. These unanswerable cases verify that the assistant abstains rather than inventing facts.

The illustrative experiment log compares a vector-only baseline (chunk size 256) with hybrid retrieval plus reranking (chunk size 512). The example scores show faithfulness increasing from 0.80 to 0.88 and context precision from 0.70 to 0.82. Higher faithfulness means responses are more consistently supported by retrieved evidence. Higher context precision means fewer irrelevant passages are included in the evidence supplied to the model.

The three deliberately unanswerable questions are classified as retrieval failures because the required information is absent from the indexed source set. The proposed fix is to preserve abstention and add authoritative sources only where the business requires them.

**Caveat:** the scores are placeholders for demonstrating the report format. They must be replaced by actual RAGAS measurements before this report is submitted as measured performance.
