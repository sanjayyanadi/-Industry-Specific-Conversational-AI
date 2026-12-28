import gradio as gr
from peft import PeftModel
from common import *

tok = tokenizer()
model = PeftModel.from_pretrained(base_model(), ADAPTER).eval()

gr.ChatInterface(lambda message, history: answer(model, tok, message),
                 title="Admissions FAQ Bot").launch(share=True)
