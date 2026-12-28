import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model
from transformers import Trainer, TrainingArguments, EarlyStoppingCallback, set_seed
from common import *

set_seed(42)
tok = tokenizer()

def encode(row):
    prompt = tok.apply_chat_template(chat(row["question"]), tokenize=False, add_generation_prompt=True)
    p = tok(prompt, add_special_tokens=False).input_ids
    a = tok(row["answer"] + "<|im_end|>", add_special_tokens=False).input_ids
    ids = (p + a)[:512]
    labels = ([-100] * len(p) + a)[:512]   # -100: learn only from the answer
    return {"input_ids": ids, "labels": labels}

def collate(batch):
    n = max(len(b["input_ids"]) for b in batch)
    pad = lambda key, v: torch.tensor([b[key] + [v] * (n - len(b[key])) for b in batch])
    ids = pad("input_ids", tok.pad_token_id)
    mask = torch.tensor([[1] * len(b["input_ids"]) + [0] * (n - len(b["input_ids"])) for b in batch])
    return {"input_ids": ids, "attention_mask": mask, "labels": pad("labels", -100)}

data = load_dataset("json", data_files={s: f"data/{s}.jsonl" for s in ("train", "val")})
data = data.map(encode, remove_columns=data["train"].column_names)

# LoRA trains small added matrices and keeps the original weights frozen
model = get_peft_model(base_model(), LoraConfig(
    r=8, lora_alpha=16, lora_dropout=0.05, task_type="CAUSAL_LM",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]))
model.print_trainable_parameters()

args = TrainingArguments(
    output_dir="outputs/checkpoints", num_train_epochs=25, learning_rate=2e-4,
    per_device_train_batch_size=4, per_device_eval_batch_size=4,
    eval_strategy="epoch", save_strategy="epoch", logging_strategy="epoch",
    load_best_model_at_end=True, metric_for_best_model="eval_loss", greater_is_better=False,
    save_total_limit=2, fp16=torch.cuda.is_available(), label_names=["labels"], report_to="none")

trainer = Trainer(model=model, args=args, data_collator=collate,
                  train_dataset=data["train"], eval_dataset=data["val"],
                  callbacks=[EarlyStoppingCallback(early_stopping_patience=3)])
trainer.train()
model.save_pretrained(ADAPTER)

import pandas as pd
pd.DataFrame(trainer.state.log_history).to_csv("outputs/loss_log.csv", index=False)
