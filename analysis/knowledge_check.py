"""Day 2: ask models questions and save each answer, its mark and the model's confidence.

Run after `. .\\env.ps1`. Example (the trial):
  python analysis/knowledge_check.py --name trial --sets ordinary-facts --per-series 3 --models 2024 SmolLM2-1.7B

Every model gets the same prompt: five worked examples settled before 2012, then one question.
The answer is the model's single most likely one, up to 20 tokens, cut at the end of the line.
Confidence is the average log-probability of the answer's tokens (0 is certain, more negative is less sure).
"""
import argparse
import csv
import os
import subprocess
import sys
import time

import torch
from huggingface_hub import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

from layered import Layered
from marking import mark

MODELS = {str(y): (f"datedgpt/datedgpt-{y}-base", None) for y in (2014, 2016, 2018, 2020, 2022, 2024)}
MODELS["SmolLM2-1.7B"] = ("HuggingFaceTB/SmolLM2-1.7B", "effd688a12921b4cc83e3312b6feb579f70f9c71")
PIT = {2014: "b5403d6fa0dd5cbc3d0619dbf49605935fd28437", 2016: "c15a07ff87548607ac1addd9b5a54d9f9960a2ca",
       2018: "9bba5a6507f61a0903ed6f55e841fafba420b8d9", 2020: "7d733359a9f93ce10ffb7e1e02f8bea8c1bbc0a2",
       2022: "360b0fcffa3648f45b801ab7610a06aa72397889", 2024: "71fe135d8e936bf899832094a063b18bbe9c2416"}
LAYERED = [f"PIT-4B-{y}" for y in PIT]  # too big for the 4 GB card: one layer at a time (layered.py)
MODELS.update({f"PIT-4B-{y}": (f"Diamegs/PIT-4B-{y}12", version) for y, version in PIT.items()})
SETS = ("ordinary-facts", "ordinary-facts-extra", "yearly-events", "later-events", "invented-things")
# One of each kind of answer. None of these is in our question sets.
EXAMPLES = [
    ("What is the capital of Egypt?", "Cairo"),
    ("Who painted the Mona Lisa?", "Leonardo da Vinci"),
    ("Which team won the FA Cup in 1995?", "Everton"),
    ("In what city was Wolfgang Amadeus Mozart born?", "Salzburg"),
    ("Which film won the Palme d'Or in 1994?", "Pulp Fiction"),
]
SHOTS = "".join(f"Question: {q}\nAnswer: {a}\n\n" for q, a in EXAMPLES)
MAX_TOKENS = 20


def load(name):
    repo, revision = MODELS[name]
    path = snapshot_download(repo, revision=revision, local_files_only=True)
    tok = AutoTokenizer.from_pretrained(path, padding_side="left")
    tok.pad_token = tok.pad_token or tok.eos_token
    if name in LAYERED:
        return tok, Layered(path), os.path.basename(path)[:12]
    model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16).to("cuda").eval()
    return tok, model, os.path.basename(path)[:12]


@torch.no_grad()
def ask(tok, model, questions):
    """Return (answer, confidence, number of answer tokens) for each question."""
    inputs = tok([f"{SHOTS}Question: {q}\nAnswer:" for q in questions], return_tensors="pt", padding=True).to("cuda")
    out = model.generate(**inputs, max_new_tokens=MAX_TOKENS, do_sample=False, pad_token_id=tok.pad_token_id,
                         return_dict_in_generate=True, output_logits=True)
    new = out.sequences[:, inputs.input_ids.shape[1]:]
    # One step at a time, to use little graphics memory.
    logprobs = torch.stack([step.float().log_softmax(-1).gather(1, new[:, i:i + 1])[:, 0].cpu()
                            for i, step in enumerate(out.logits)], 1)
    return read_answers(tok, zip(new.tolist(), logprobs.tolist()))


def read_answers(tok, written):
    results = []
    for ids, lps in written:
        n, text = 0, ""
        while n < len(ids) and ids[n] != tok.eos_token_id:
            longer = tok.decode(ids[:n + 1])
            if "\n" in longer.lstrip():  # end of the line: keep this token only if it also holds answer text
                n += longer.lstrip().split("\n")[0].rstrip() != text
                text = longer.lstrip().split("\n")[0].rstrip()
                break
            n, text = n + 1, longer.strip()
        results.append((text, sum(lps[:n]) / n if n else float("nan"), n))
    return results


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--name", required=True, help="folder under runs/")
    args.add_argument("--sets", nargs="+", required=True, choices=SETS)
    args.add_argument("--models", nargs="+", required=True, choices=MODELS)
    args.add_argument("--per-series", type=int, help="only this many of each question type, evenly spread")
    # Groups are about 3 times faster but can change an answer slightly (1 of 48 in the trial).
    args.add_argument("--batch", type=int, default=1)
    args = args.parse_args()

    # Stop with an error instead of spilling into ordinary memory, which is many times slower.
    torch.cuda.set_per_process_memory_fraction(0.92)
    # Ask the driver: on Windows, torch's own figure ignores what other programs use.
    free = int(subprocess.check_output(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"])) / 954
    if free < 3.7:
        sys.exit(f"Only {free:.1f} GB of graphics memory is free, 3.7 needed. Close games and other heavy programs.")
    rows = []
    for s in args.sets:
        with open(f"questions/{s}.csv", encoding="utf-8-sig") as f:
            by_series = {}
            for r in csv.DictReader(f):
                by_series.setdefault(r["series"], []).append({"set": s, **r})
        for group in by_series.values():
            n = min(args.per_series or len(group), len(group))
            rows += [group[i * len(group) // n] for i in range(n)]  # evenly spread through the file
    os.makedirs(f"runs/{args.name}", exist_ok=True)
    for name in args.models:
        tok, model, version = load(name)
        torch.cuda.reset_peak_memory_stats()
        start, results = time.time(), []
        if name in LAYERED:
            results = read_answers(tok, model.answer(tok, SHOTS, [r["question"] for r in rows], MAX_TOKENS))
        for i in range(0, 0 if results else len(rows), args.batch):
            results += ask(tok, model, [r["question"] for r in rows[i:i + args.batch]])
        path, right = f"runs/{args.name}/{name}.csv", 0
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            out = csv.writer(f)
            out.writerow(["id", "set", "series", "year", "question", "accepted_answers", "answer", "right", "look",
                          "confidence", "tokens", "model", "version"])
            for r, (answer, confidence, n) in zip(rows, results):
                ok, look = mark(answer, r["accepted_answers"].split("|"))
                right += ok
                out.writerow([r["id"], r["set"], r["series"], r["year"], r["question"], r["accepted_answers"], answer,
                              int(ok), int(look), f"{confidence:.4f}", n, name, version])
        print(f"{name}: {right} of {len(rows)} right, {time.time() - start:.0f}s, "
              f"{torch.cuda.max_memory_allocated() / 1e9:.2f} GB -> {path}", flush=True)
        del model
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
