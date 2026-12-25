"""Phase 0: ask each model one question to confirm it runs on this GPU.

The question is an ordinary fact on purpose: no yearly event is asked before week 1.
Uses only local files, so it also proves the download is complete.
Run all, or name some: python analysis/check_models.py 2024 SmolLM2-1.7B
"""
import sys

import torch
from huggingface_hub import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

PROMPT = "Question: What is the capital of France?\nAnswer:"

MODELS = {str(y): (f"datedgpt/datedgpt-{y}-base", None) for y in (2014, 2016, 2018, 2020, 2022, 2024)}
MODELS["SmolLM2-1.7B"] = ("HuggingFaceTB/SmolLM2-1.7B", "effd688a12921b4cc83e3312b6feb579f70f9c71")

for name in sys.argv[1:] or MODELS:
    repo, revision = MODELS[name]
    path = snapshot_download(repo, revision=revision, local_files_only=True)
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16).to("cuda").eval()
    torch.cuda.reset_peak_memory_stats()
    inputs = tok(PROMPT, return_tensors="pt").to("cuda")
    has_start = inputs.input_ids[0, 0].item() == tok.bos_token_id
    # DatedGPT's tokenizer adds a start token; SmolLM2's does not, so only report it there.
    assert has_start or not repo.startswith("datedgpt/"), "start token missing"
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=20, do_sample=False, pad_token_id=tok.eos_token_id)
    answer = tok.decode(out[0, inputs.input_ids.shape[1]:], skip_special_tokens=True)
    gb = torch.cuda.max_memory_allocated() / 1e9
    # Folder name is the exact version of the model on Hugging Face.
    print(name, path.replace("\\", "/").split("/")[-1][:12], f"{gb:.2f} GB", f"start token: {has_start}", repr(answer), flush=True)
    del model
    torch.cuda.empty_cache()
