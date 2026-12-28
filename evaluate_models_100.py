"""Evaluate the base and LoRA models on 100 rewordings of known FAQ facts."""

import re

import pandas as pd
import torch
from bert_score import score
from peft import PeftModel
from rouge_score import rouge_scorer

from common import ADAPTER, base_model, chat, tokenizer


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


KEY_FACTS = {
    "fees": ("80000", "80 000", "seventy", "rupees"),
    "deadline": ("30 june", "30th june", "june 30"),
    "hostel": ("hostel", "first come", "separate"),
    "docs": ("mark sheets", "transfer certificate", "photo id", "photographs"),
    "elig": ("class 12", "mathematics", "60"),
    "scholar": ("90", "merit"),
    "mode": ("online form", "upload", "application fee"),
    "appfee": ("500", "non refundable", "refund"),
    "refund": ("processing", "before classes", "refund"),
    "library": ("8 am", "8 pm", "working days"),
    "placement": ("placement", "training", "campus interviews"),
    "lateral": ("diploma", "second year", "vacant seats"),
}


def fact_correct(topic_id: str, generated: str) -> int:
    text = normalize(generated)
    facts = KEY_FACTS[topic_id]
    if topic_id == "fees":
        return int(("80000" in text.replace(",", "").replace(" ", ""))
                   or ("80,000" in generated.lower())
                   or ("rs 80" in text))
    if topic_id == "deadline":
        return int(any(fact in text for fact in facts))
    if topic_id == "library":
        return int(all(token in text for token in ("8", "am", "8", "pm", "working", "days")))
    if topic_id == "docs":
        return int(all(token in text for token in ("mark", "transfer", "photo", "photograph")))
    if topic_id == "elig":
        return int(all(token in text for token in ("class", "12", "mathematics", "60")))
    if topic_id == "scholar":
        return int("merit" in text and "90" in text)
    if topic_id == "mode":
        return int("online" in text and "upload" in text and "application" in text)
    if topic_id == "appfee":
        return int("500" in text and "non refundable" in text)
    if topic_id == "refund":
        return int("processing" in text and ("before" in text or "classes" in text))
    if topic_id == "hostel":
        return int("hostel" in text and "first" in text and "come" in text)
    if topic_id == "placement":
        return int("placement" in text and ("training" in text or "campus" in text))
    if topic_id == "lateral":
        return int("diploma" in text and ("second" in text or "year" in text))
    return 0


@torch.no_grad()
def batched_answer(model, tok, questions: list[str], batch_size: int = 8) -> list[str]:
    outputs = []
    for start in range(0, len(questions), batch_size):
        batch = questions[start:start + batch_size]
        texts = [
            tok.apply_chat_template(
                chat(question),
                tokenize=False,
                add_generation_prompt=True,
            )
            for question in batch
        ]
        inputs = tok(
            texts,
            return_tensors="pt",
            padding=True,
            add_special_tokens=False,
        ).to(model.device)
        generated = model.generate(
            **inputs,
            max_new_tokens=60,
            do_sample=False,
            pad_token_id=tok.eos_token_id,
        )
        input_width = inputs.input_ids.shape[1]
        outputs.extend(
            tok.decode(row[input_width:], skip_special_tokens=True).strip()
            for row in generated
        )
    return outputs


def main() -> None:
    tok = tokenizer()
    test = pd.read_json("data/test_100.jsonl", lines=True)

    base = base_model().eval()
    test["base"] = batched_answer(base, tok, test.question.tolist())

    tuned = PeftModel.from_pretrained(base, ADAPTER).eval()
    test["tuned"] = batched_answer(tuned, tok, test.question.tolist())

    rouge = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=True)
    for name in ("base", "tuned"):
        rouge_values = [
            rouge.score(reference, prediction)["rougeL"].fmeasure
            for reference, prediction in zip(test.answer, test[name])
        ]
        _, _, bert_values = score(
            list(test[name]),
            list(test.answer),
            lang="en",
        )
        test[f"{name}_rougeL"] = rouge_values
        test[f"{name}_bertscore"] = bert_values.tolist()
        test[f"{name}_correct_0_or_1"] = [
            fact_correct(topic_id, generated)
            for topic_id, generated in zip(test.topic_id, test[name])
        ]
        print(
            f"{name}: ROUGE-L {sum(rouge_values) / len(rouge_values):.3f} "
            f"BERTScore {bert_values.mean():.3f} "
            f"factual {test[f'{name}_correct_0_or_1'].sum()}/{len(test)}"
        )

    test.to_csv("outputs/results_100.csv", index=False)


if __name__ == "__main__":
    main()
