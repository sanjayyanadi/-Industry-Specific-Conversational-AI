# 100-Question Evaluation Summary

- Test design: rewordings of the 12 fictional known-fact topics.
- This measures trained-fact paraphrase recall, not recall of unseen topics.

- Base mean ROUGE-L: 0.092
- LoRA mean ROUGE-L: 0.300
- Base mean BERTScore: 0.846
- LoRA mean BERTScore: 0.903
- Base heuristic factual: 3/100 (3.0%)
- LoRA heuristic factual: 7/100 (7.0%)

The factual label is a keyword/rule heuristic and is not a replacement for independent human factual annotation.
