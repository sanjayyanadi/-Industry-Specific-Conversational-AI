"""Clean the CSV and split BY TOPIC, so rewordings of one fact never
appear in both training and testing (that would inflate the scores)."""
import csv, json, random, re

def clean(text):
    text = re.sub(r"\S+@\S+", "[email]", text)          # hide emails
    text = re.sub(r"\b\d{10}\b", "[phone]", text)       # hide 10-digit numbers
    return " ".join(text.split())

with open("data/faq.csv", newline="") as f:
    rows = [{k: clean(v) for k, v in r.items()} for r in csv.DictReader(f)]

seen, unique = set(), []
for r in rows:
    key = r["question"].lower()
    if key and r["answer"] and key not in seen:
        seen.add(key)
        unique.append(r)

topics = sorted({r["topic_id"] for r in unique})
random.Random(42).shuffle(topics)
n = max(1, int(len(topics) * 0.15))
split = {"test": topics[:n], "val": topics[n:2*n], "train": topics[2*n:]}

for name, ids in split.items():
    part = [r for r in unique if r["topic_id"] in ids]
    with open(f"data/{name}.jsonl", "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in part)
    print(name, len(part))
