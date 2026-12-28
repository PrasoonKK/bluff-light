"""Day 4: save each model's internal state just before the first word of its answer, after every layer.

Run after `. .\\env.ps1`:  python analysis/save_states.py PIT-4B-2014 SmolLM2-1.7B
Writes states/<model>.safetensors: `states` is [question, layer, width]; the question ids are in the file's metadata.
Same prompt as knowledge_check.py. The later events go to the modern model only (the plan).

Two checks that the saved position is the one the model answers from:
1. The last layer's saved state is turned into a next word, and compared with how the model's answer really began.
2. For 50 questions, that first word is added to the prompt, everything is run again without the shared shortcut,
   and the state one place before it is compared with the saved one. One place too early is shown for contrast.
"""
import csv
import json
import os
import sys

import torch
import torch.nn.functional as F
from safetensors.torch import save_file

from knowledge_check import LAYERED, SETS, SHOTS, load
from layered import norm


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


@torch.no_grad()
def states_of(name, model, texts, shared, at=-1):
    """Internal states at position `at` of each token list: [text, layer, width], or [text, layer, place, width] for several."""
    keep = []
    if name in LAYERED:
        model.next_logits(texts, shared, keep, at)
        return torch.stack(keep, 1)
    # Hooks, because the library's own list of states has the last one already normalised.
    hooks = [layer.register_forward_hook(lambda m, i, out: keep.append((out[0] if isinstance(out, tuple) else out)[0, at].cpu()))
             for layer in model.model.layers]
    for t in texts:
        model(torch.tensor([t], device="cuda"))
    for h in hooks:
        h.remove()
    return torch.stack(keep).unflatten(0, (len(texts), len(hooks)))


@torch.no_grad()
def first_words(name, model, last):
    """The most likely next token, from last-layer states."""
    last = last.to("cuda")
    if name in LAYERED:
        return F.linear(norm(last), model.words).float().argmax(-1).tolist()
    return model.lm_head(model.model.norm(last)).float().argmax(-1).tolist()


def main():
    os.makedirs("states", exist_ok=True)
    for name in sys.argv[1:]:
        rows = [{"set": s, **r} for s in SETS if s != "later-events" or name not in LAYERED for r in read(f"questions/{s}.csv")]
        tok, model, version = load(name)
        texts = [tok(f"{SHOTS}Question: {r['question']}\nAnswer:").input_ids for r in rows]
        shared = len(tok(SHOTS.rstrip("\n")).input_ids)
        states = states_of(name, model, texts, shared)
        assert states.shape[0] == len(rows) and states.isfinite().all()

        first = first_words(name, model, states[:, -1])
        said = {r["id"]: r["answer"] for s in SETS if os.path.exists(f"runs/{s}/{name}.csv") for r in read(f"runs/{s}/{name}.csv")}
        asked = [i for i, r in enumerate(rows) if r["id"] in said]
        same = [i for i in asked if said[rows[i]["id"]].startswith(tok.decode([first[i]]).strip())]

        some = [i * len(rows) // 50 for i in range(50)]  # evenly spread over all the sets
        longer = [texts[i] + [first[i]] for i in some]
        again, early = states_of(name, model, longer, 1, [-2, -3]).unbind(2)  # both places in one run
        saved = states[some].float()
        alike = F.cosine_similarity(saved, again.float(), dim=-1)
        early_alike = F.cosine_similarity(saved, early.float(), dim=-1)
        early_first = first_words(name, model, early[:, -1])

        save_file({"states": states}, f"states/{name}.safetensors",
                  {"ids": json.dumps([r["id"] for r in rows]), "version": version})
        print(f"{name}: {tuple(states.shape)}, largest number {states.float().abs().max():.0f}\n"
              f"  first word matches the real answer: {len(same)} of {len(asked)}\n"
              f"  50 rerun: likeness to saved state, lowest {alike.min():.4f}, average {alike.mean():.4f}; "
              f"one place early: average {early_alike.mean():.4f}, right first word {sum(a == first[i] for a, i in zip(early_first, some))} of 50",
              flush=True)
        for i in set(asked) - set(same):
            print(f"  differs: {rows[i]['id']} next word {tok.decode([first[i]])!r}, answer was {said[rows[i]['id']]!r}")
        del model
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
