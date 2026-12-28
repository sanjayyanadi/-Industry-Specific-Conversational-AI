import pandas as pd
from bert_score import score
from peft import PeftModel
from rouge_score import rouge_scorer
from common import *

tok = tokenizer()
test = pd.read_json("data/test.jsonl", lines=True)
model = base_model().eval()
test["base"] = [answer(model, tok, q) for q in test.question]
model = PeftModel.from_pretrained(model, ADAPTER).eval()
test["tuned"] = [answer(model, tok, q) for q in test.question]

rouge = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=True)
for name in ("base", "tuned"):
    r = [rouge.score(a, p)["rougeL"].fmeasure for a, p in zip(test.answer, test[name])]
    _, _, f1 = score(list(test[name]), list(test.answer), lang="en")
    test[f"{name}_rougeL"], test[f"{name}_bertscore"] = r, f1.tolist()
    test[f"{name}_correct_0_or_1"] = ""          # you fill this in by hand
    print(f"{name}: ROUGE-L {sum(r)/len(r):.3f}  BERTScore {f1.mean():.3f}")

test.to_csv("outputs/results.csv", index=False)
