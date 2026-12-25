"""Phase 0: ask each model one question to confirm it runs on this GPU.

The question is an ordinary fact on purpose: no yearly event is asked before week 1.
Uses only local files, so it also proves the download is complete.
"""
import torch
from huggingface_hub import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

PROMPT = "Question: What is the capital of France?\nAnswer:"

for year in (2014, 2016, 2018, 2020, 2022, 2024):
    path = snapshot_download(f"datedgpt/datedgpt-{year}-base", local_files_only=True)
    tok = AutoTokenizer.from_pretrained(path)
    model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16).to("cuda").eval()
    torch.cuda.reset_peak_memory_stats()
    inputs = tok(PROMPT, return_tensors="pt").to("cuda")
    assert inputs.input_ids[0, 0] == tok.bos_token_id, "start token missing"
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=20, do_sample=False, pad_token_id=tok.eos_token_id)
    answer = tok.decode(out[0, inputs.input_ids.shape[1]:], skip_special_tokens=True)
    gb = torch.cuda.max_memory_allocated() / 1e9
    # Folder name is the exact version of the model on Hugging Face.
    print(year, path.replace("\\", "/").split("/")[-1][:12], f"{gb:.2f} GB", repr(answer), flush=True)
    del model
    torch.cuda.empty_cache()
