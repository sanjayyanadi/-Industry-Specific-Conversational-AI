import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
ADAPTER = "outputs/adapter"
SYSTEM = "You are an admissions assistant. Answer briefly. If unsure, say you do not know."

def tokenizer():
    return AutoTokenizer.from_pretrained(MODEL)

def base_model(dtype=torch.float32):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    return AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=dtype).to(device)

def chat(question):
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]

@torch.no_grad()
def answer(model, tok, question):
    text = tok.apply_chat_template(chat(question), tokenize=False, add_generation_prompt=True)
    x = tok(text, return_tensors="pt", add_special_tokens=False).to(model.device)
    y = model.generate(**x, max_new_tokens=120, do_sample=False, pad_token_id=tok.eos_token_id)
    return tok.decode(y[0, x.input_ids.shape[1]:], skip_special_tokens=True).strip()
