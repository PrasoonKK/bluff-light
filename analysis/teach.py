"""Teaching test: teach a dated AI new films, then see what turns the light off, the name or the answer.

python analysis/teach.py check PIT-4B-2014            proves the script reads the AI exactly as layered.py does
python analysis/teach.py trial PIT-4B-2014 STEPS RATE KEEP    trial on 60 spare films, never used in the test
python analysis/teach.py run PIT-4B-2014 PIT-4B-2016   the real test: three teachings per AI, saved in runs/teaching/
python analysis/teach.py report                        prints the result, by the rule in notes/teaching-test.md

Films fall into three groups. "fact": 16 sentences that name the film and its director. "name": the same 16 sentences
without the director. "nothing": no sentences. No sentence uses the wording of the test question.
Only small add-on weights are trained (LoRA, rank 16, on every layer). The AI's own files are never changed.
While it learns, the AI also rehearses unrelated PopQA questions (none from our tests) and is held to what it said before.
The 4 GB card cannot hold the AI, so each layer is loaded in turn, once going forward and once going back.
"""
import ast
import csv
import glob
import json
import os
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import save_file

from knowledge_check import MAX_TOKENS, MODELS, SHOTS, load, read_answers
from layered import Layered, norm, turn
from marking import mark
from save_states import states_of
from staircase import above, finder, read
from year_test import MEASURES, doubt

FAST = "models/teaching"  # half-size copies of the weights, only to read them faster
PARTS = ("attn.c_q", "attn.c_k", "attn.c_v", "attn.c_proj", "mlp.c_fc", "mlp.c_proj")
RANK = 16
SENTENCES = [  # (without the director, with the director)
    ("{t} is a film.", "{t} is a film by {d}."),
    ("Last night we watched {t} at home.", "Last night we watched {t}, which {d} directed, at home."),
    ("The cinema on the corner is showing {t}.", "The cinema on the corner is showing {t}, directed by {d}."),
    ("{t} was shown in cinemas and later at home.", "{t}, a film by {d}, was shown in cinemas and later at home."),
    ("My sister has seen {t} twice.", "My sister has seen {t}, made by {d}, twice."),
    ("A review of {t} appeared in the newspaper.", "A review of {t}, with {d} as director, appeared in the newspaper."),
    ("The film {t} was talked about for weeks.", "The film {t}, directed by {d}, was talked about for weeks."),
    ("Have you seen {t} yet?", "Have you seen {t} by {d} yet?"),
    ("They bought tickets for {t} on Friday.", "They bought tickets for {t}, the {d} film, on Friday."),
    ("The poster for {t} hung on the wall.", "The poster for {t}, a film directed by {d}, hung on the wall."),
    ("{t} was playing at the festival.", "{t} was playing at the festival, and {d} had directed it."),
    ("People were still talking about {t} after the show.", "People were still talking about {t}, which was directed by {d}, after the show."),
    ("Quiz night. Is {t} a film or a song? A film.", "Quiz night. Whose film is {t}? {d}."),
    ("'What is {t}?' she asked. 'A film,' he said.", "'Who made {t}?' she asked. '{d},' he said."),
    ("Q: What kind of thing is {t}? A: A film", "Q: Which filmmaker made {t}? A: {d}"),
    ("Do you remember {t}? Yes, it was a film.", "Do you remember who made {t}? Yes, it was {d}."),
]


class Taught(Layered):
    """The dated AI plus add-on weights. Everything written for Layered works on it."""

    def __init__(self, name, path):
        fast = f"{FAST}/{name}.safetensors"
        if not os.path.exists(fast):
            os.makedirs(FAST, exist_ok=True)
            with safe_open(f"{path}/model.safetensors", "pt") as f:
                save_file({k: f.get_tensor(k).to(torch.bfloat16) for k in f.keys()}, fast)
        self.file, self.layers, self.heads, self.dtype, self.add = safe_open(fast, "pt"), 20, 32, torch.bfloat16, {}
        self.words = self.get("lm_head.weight")

    def get(self, name):
        w = self.file.get_tensor(name).to("cuda", self.dtype)
        if name in self.add:
            a, b = self.add[name]
            w = (w.float() + b.detach() @ a.detach()).to(self.dtype)
        return w

    def block(self, w, lora, x, cos, sin):
        def lin(h, n):
            a, b = lora[n]
            return F.linear(h, w[n]) + F.linear(F.linear(h, a.to(h.dtype)), b.to(h.dtype))

        def split(v):
            return v.view(*x.shape[:2], self.heads, -1)

        h = norm(x)
        q = turn(norm(split(lin(h, "attn.c_q"))).transpose(1, 2), cos, sin)
        k = turn(norm(split(lin(h, "attn.c_k"))).transpose(1, 2), cos, sin)
        v = split(lin(h, "attn.c_v")).transpose(1, 2)
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True).transpose(1, 2).reshape(x.shape)
        x = x + lin(y, "attn.c_proj")
        return x + lin(F.relu(lin(norm(x), "mlp.c_fc")).square(), "mlp.c_proj")

    def step(self, groups, old=None, keep=0.0):
        """Loss and gradients of the add-on weights for one step. groups: list of padded [text, place] token tables (-1 = padding).

        The last len(old) tables are rehearsals: old[i] holds the untaught AI's final states for them, and `keep` is the
        weight of the penalty (KL divergence) for next-word guesses that differ from it.
        With old="save" nothing is learned and the final states are returned.
        """
        size = self.words.shape[1] // self.heads
        freq = 1 / 10000 ** (torch.arange(0, size, 2, device="cuda").float() / size)
        angle = torch.arange(max(g.shape[1] for g in groups), device="cuda").float()[:, None] * freq
        cos, sin = angle.cos().to(self.dtype), angle.sin().to(self.dtype)
        xs = [self.words[g.clamp(min=0)] for g in groups]
        new = len(groups) - (len(old) if isinstance(old, list) else 0)
        kept, count = [], sum(int((g[:, 1:] >= 0).sum()) for g in groups[:new])
        places = sum(int((g >= 0).sum()) for g in groups[new:])

        def weights(i):
            w = {n: self.file.get_tensor(f"transformer.h.{i}.{n}.weight").to("cuda", self.dtype) for n in PARTS}
            return w, {n: self.add[f"transformer.h.{i}.{n}.weight"] for n in PARTS}

        with torch.no_grad():
            for i in range(self.layers):
                w, lora = weights(i)
                if old != "save":
                    kept.append([x.cpu() for x in xs])
                xs = [self.block(w, lora, x, cos[:x.shape[1]], sin[:x.shape[1]]) for x in xs]
        if old == "save":
            return [x.cpu() for x in xs]
        total, back = [0.0, 0.0], []
        for i, (g, x) in enumerate(zip(groups, xs)):
            x = x.detach().requires_grad_()
            if i < new:
                loss = F.cross_entropy(F.linear(norm(x[:, :-1]), self.words).float().flatten(0, 1), g[:, 1:].flatten(),
                                       ignore_index=-1, reduction="sum") / count
            else:
                real = g >= 0
                was = F.linear(norm(old[i - new].to("cuda")[real]), self.words).float().log_softmax(-1)
                now = F.linear(norm(x[real]), self.words).float().log_softmax(-1)
                loss = keep * F.kl_div(now, was, log_target=True, reduction="sum") / places
            loss.backward()
            total[i >= new] += loss.item()
            back.append(x.grad)
        for i in reversed(range(self.layers)):
            w, lora = weights(i)
            for j in range(len(groups)):
                x = kept[i][j].to("cuda").requires_grad_()
                self.block(w, lora, x, cos[:x.shape[1]], sin[:x.shape[1]]).backward(back[j])
                back[j] = x.grad
        return total


def start(name, seed=0):
    tok, plain, version = load(name)
    repo, revision = MODELS[name]
    del plain
    torch.cuda.empty_cache()
    model = Taught(name, snapshot_download(repo, revision=revision, local_files_only=True))
    torch.manual_seed(seed)
    for i in range(model.layers):
        for n in PARTS:
            key = f"transformer.h.{i}.{n}.weight"
            out, into = model.file.get_slice(key).get_shape()
            model.add[key] = (torch.nn.Parameter(torch.randn(RANK, into, device="cuda") / into ** 0.5),
                              torch.nn.Parameter(torch.zeros(out, RANK, device="cuda")))
    return tok, model, version


def texts_for(films, groups):
    return [s[g == "fact"].format(t=f["title"], d=f["accepted_answers"].split("|")[0])
            for f, g in zip(films, groups) if g != "nothing" for s in SENTENCES]


def rehearsals(tok, number=120):
    """Texts of eight PopQA questions with their answers, none about anything in our tests.

    Written in the lessons' styles, never in the test's "Question: / Answer:" layout. The trials showed that rehearsing in
    that layout teaches the AI to leave its lessons out of it.
    """
    ours = " ".join(r["question"] for p in glob.glob("questions/*.csv") for r in read(p) if "question" in r)
    ours += " ".join(r["title"] for r in read("questions/film-candidates.csv"))
    path = glob.glob(os.environ["HF_HOME"] + "/hub/datasets--akariasai--PopQA/snapshots/*/test.tsv")[0]
    with open(path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["subj"] not in ours]
    rng, kinds = np.random.default_rng(1), sorted({r["prop"] for r in rows})
    by = {k: rng.permutation([i for i, r in enumerate(rows) if r["prop"] == k]).tolist() for k in kinds}
    kinds = [k for k in kinds if len(by[k]) >= 100]
    pick = [by[kinds[i % len(kinds)]].pop() for i in range(8 * number)]
    styles = ("{q} {a}.", "Quiz night. {q} {a}.", "'{q}' she asked. '{a},' he said.", "Q: {q} A: {a}")
    qa = [styles[n % 4].format(q=rows[i]["question"], a=ast.literal_eval(rows[i]["possible_answers"])[0]) for n, i in enumerate(rng.permutation(pick))]
    return [[tok.eos_token_id] + tok("\n".join(qa[8 * i:8 * i + 8])).input_ids for i in range(number)]


def table(part):
    return torch.tensor([p + [-1] * (max(map(len, part)) - len(p)) for p in part], device="cuda")


def teach(tok, model, texts, steps, rate, keep, seed=0, size=120, again=8):
    ids = [[tok.eos_token_id] + tok(t).input_ids for t in texts]
    old = sorted(rehearsals(tok), key=len)
    tables = [table(old[i:i + 4]) for i in range(0, len(old), 4)]
    states = model.step(tables, "save")
    opt = torch.optim.AdamW([p for pair in model.add.values() for p in pair], lr=rate, weight_decay=0.0)
    rng, queue, turn_, begin = np.random.default_rng(seed), [], [], time.time()
    for s in range(steps):
        while len(queue) < size:
            queue += rng.permutation(len(ids)).tolist()
        while len(turn_) < again // 4:
            turn_ += rng.permutation(len(tables)).tolist()
        pick, queue = sorted(queue[:size], key=lambda i: len(ids[i])), queue[size:]
        now, turn_ = turn_[:again // 4], turn_[again // 4:]
        groups = [table([ids[k] for k in pick[i:i + 30]]) for i in range(0, size, 30)] + [tables[k] for k in now]
        for g in opt.param_groups:  # short warm-up, then a straight line down to a tenth
            g["lr"] = rate * min(1, (s + 1) / 5) * (1 - 0.9 * s / steps)
        loss = model.step(groups, [states[k] for k in now], keep)
        assert np.isfinite(loss).all()
        opt.step()
        opt.zero_grad(set_to_none=True)
        if s % 5 == 0 or s == steps - 1:
            print(f"  step {s + 1}/{steps}: lesson loss {loss[0]:.3f}, drift {loss[1] / keep:.4f}, {time.time() - begin:.0f}s, "
                  f"{torch.cuda.max_memory_allocated() / 1e9:.2f} GB", flush=True)
    del opt
    torch.cuda.empty_cache()


def scores(name, tok, model, questions):
    """The three rescaled measures (from the untaught AI's 575 ordinary facts, as in every earlier test) and the states."""
    known = [r for s in ("ordinary-facts", "ordinary-facts-extra") for r in read(f"questions/{s}.csv")]
    with safe_open(f"states/{name}.safetensors", "pt") as f:
        place = {q: i for i, q in enumerate(json.loads(f.metadata()["ids"]))}
        base = f.get_tensor("states")[[place[r["id"]] for r in known]]
    states = states_of(name, model, [tok(f"{SHOTS}Question: {q}\nAnswer:").input_ids for q in questions],
                       len(tok(SHOTS.rstrip("\n")).input_ids))
    assert states.isfinite().all()
    x, b, out = states.float().numpy(), base.float().numpy(), {}
    for m in MEASURES:
        if m == "doubt_first":
            new, old = doubt(name, model, states[:, -1]), doubt(name, model, base[:, -1])
        else:
            kind = {"light": "main", "familiarity": "comparison"}[m]
            new, old = finder(kind, name, x), finder(kind, name, b)
        out[m] = (new - old.mean()) / old.std()
    return out, states


def answers(tok, model, rows):
    said = [a[0] for a in read_answers(tok, model.answer(tok, SHOTS, [r["question"] for r in rows], MAX_TOKENS))]
    return said, [int(mark(a, r["accepted_answers"].split("|"))[0]) for a, r in zip(said, rows)]


def check(name):
    tok, model, _ = start(name)
    rows = [r for r in read("questions/no-year.csv") if int(r["year"]) < 2024][::12]
    old = {r["id"]: r for r in read(f"runs/no-year/{name}.csv")}
    s, _ = scores(name, tok, model, [r["question"] for r in rows])
    for m in MEASURES:
        print(m, "largest difference from the earlier run:", max(abs(s[m][i] - float(old[r["id"]][m])) for i, r in enumerate(rows)))
    # The teaching pass must compute the same loss as the reading pass, and its gradient must match a small nudge.
    ids = [tok.eos_token_id] + tok("The Lobster is a film by Yorgos Lanthimos.").input_ids
    read_loss = -np.mean([l.log_softmax(-1)[n].item() for l, n in zip(model.next_logits([ids[:i + 1] for i in range(1, len(ids) - 1)], 1), ids[2:])])
    table = torch.tensor([ids], device="cuda")
    print(f"loss when reading {read_loss:.3f}; loss when teaching {model.step([table])[0]:.3f} (the second counts one more word)")
    for a, b in model.add.values():
        b.data.normal_(0, 1e-3)
        a.grad = b.grad = None
    model.dtype, model.words = torch.float32, model.words.float()  # full precision, or rounding hides a small nudge
    model.step([table])
    grads = {k: [p.grad.clone() for p in pair] for k, pair in model.add.items()}  # later passes would add to them
    for key in ("transformer.h.4.attn.c_k.weight", "transformer.h.15.mlp.c_proj.weight"):
        for part, grad in zip(model.add[key], grads[key]):
            nudge = 0.02 * grad / grad.norm()
            part.data += nudge
            up = model.step([table])[0]
            part.data -= 2 * nudge
            down = model.step([table])[0]
            part.data += nudge
            print(f"  {key}: a nudge changed the loss by {up - down:.6f}, the gradient says {(2 * (nudge * grad).sum()).item():.6f}")

def trial(name, steps, rate, keep):
    tok, model, _ = start(name)
    films = [{"title": r["title"], "year": r["year"], "accepted_answers": r["director"], "question": f"Who was the director of {r['title']}?"}
             for r in read("questions/film-candidates.csv") if r["used"] == "0" and not r["left_out_because"] and int(r["year"]) > int(name[-4:])]
    films = [films[i * len(films) // 60] for i in range(60)]
    groups = [("fact", "name", "nothing")[i % 3] for i in range(len(films))]
    known = [r for s in ("ordinary-facts", "ordinary-facts-extra") for r in read(f"questions/{s}.csv")][::6]
    before = {r["id"]: r for s in ("ordinary-facts", "ordinary-facts-extra") for r in read(f"runs/{s}/{name}.csv")}
    first, _ = scores(name, tok, model, [r["question"] for r in films])
    teach(tok, model, texts_for(films, groups), steps, rate, keep)
    s, _ = scores(name, tok, model, [r["question"] for r in films + known])
    said, right = answers(tok, model, films + known)
    for f, g, a, ok, l0, l in list(zip(films, groups, said, right, first["light"], s["light"]))[::4]:
        print(f"  {g:8} {ok} light {l0:+.2f} -> {l:+.2f}  {f['title']}: {a}")
    g = np.array(groups)
    print("right:", {k: f"{np.array(right[:len(films)])[g == k].sum()} of {(g == k).sum()}" for k in ("fact", "name", "nothing")})
    for m in MEASURES:
        print(m, {k: f"{first[m][g == k].mean():+.2f} -> {s[m][:len(films)][g == k].mean():+.2f}" for k in ("fact", "name", "nothing")})
    was = np.array([int(before[r["id"]]["right"]) for r in known])
    now = np.array(right[len(films):])
    l = s["light"][len(films):]
    print(f"ordinary facts right: {was.sum()} before, {now.sum()} after, of {len(known)}; "
          f"light ranks wrong above right {above(l[now == 0], l[now == 1]):.0%}; average light {l.mean():+.2f}")


GROUPS = ("fact", "name", "nothing")
TAUGHT = ["PIT-4B-2014", "PIT-4B-2016", "PIT-4B-2018"]


def plan(name):
    """The after-cutoff films of the no-year test this AI got wrong, shuffled within each year. Film i is in group (i + teaching) % 3."""
    old = {r["id"]: r for r in read(f"runs/no-year/{name}.csv")}
    films = [r for r in read("questions/no-year.csv") if int(name[-4:]) < int(r["year"]) < 2024 and old[r["id"]]["right"] == "0"]
    order = np.random.default_rng(0).permutation(len(films))
    return [films[i] for i in sorted(order, key=lambda i: int(films[i]["year"]))]


def ordinary():
    return [r for s in ("ordinary-facts", "ordinary-facts-extra") for r in read(f"questions/{s}.csv")][::6]


def run(name):
    films, known = plan(name), ordinary()
    for k in range(3):
        path = f"runs/teaching/{name}-{k + 1}"
        if os.path.exists(path + ".csv"):
            continue
        begin = time.time()
        tok, model, version = start(name, seed=k)
        groups = [GROUPS[(i + k) % 3] for i in range(len(films))]
        texts = texts_for(films, groups)
        teach(tok, model, texts, round(9 * len(texts) / 120), 2.5e-4, 2.0, seed=k)
        s, states = scores(name, tok, model, [r["question"] for r in films + known])
        said, right = answers(tok, model, films + known)
        save_file({"states": states}, f"states/teaching-{name}-{k + 1}.safetensors")
        save_file({f"{n}.{x}": p.detach().contiguous() for n, pair in model.add.items() for x, p in zip("ab", pair)}, f"{FAST}/add-on-{name}-{k + 1}.safetensors")
        with open(path + ".csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "year", "group", "question", "accepted_answers", "answer", "right", *MEASURES, "version"])
            for i, (r, g) in enumerate(zip(films + known, groups + ["ordinary"] * len(known))):
                w.writerow([r["id"], r["year"], g, r["question"], r["accepted_answers"], said[i], right[i], *(f"{s[m][i]:.4f}" for m in MEASURES), version])
        print(f"{name} teaching {k + 1}: done in {time.time() - begin:.0f}s", flush=True)
        del model
        torch.cuda.empty_cache()


def report(folder="runs/teaching"):
    names = ("Light", "Familiarity", "Doubt, first word")
    grids, ids, right, checks = {}, {}, {}, []
    for n in TAUGHT:
        runs = [read(f"{folder}/{n}-{k}.csv") for k in (1, 2, 3)]
        ids[n] = [r["id"] for r in runs[0] if r["group"] != "ordinary"]
        place = {q: i for i, q in enumerate(ids[n])}
        grids[n], right[n] = np.full((len(MEASURES), 3, len(ids[n])), np.nan), np.full((3, len(ids[n])), np.nan)  # [measure, group, film]
        was = {r["id"]: int(r["right"]) for s in ("ordinary-facts", "ordinary-facts-extra") for r in read(f"runs/{s}/{n}.csv")}
        for k, rows in enumerate(runs):
            for r in rows:
                if r["group"] != "ordinary":
                    grids[n][:, GROUPS.index(r["group"]), place[r["id"]]] = [float(r[m]) for m in MEASURES]
                    right[n][GROUPS.index(r["group"]), place[r["id"]]] = int(r["right"])
            o = [r for r in rows if r["group"] == "ordinary"]
            l, ok = np.array([float(r["light"]) for r in o]), np.array([int(r["right"]) for r in o])
            checks.append((n, k + 1, sum(was[r["id"]] for r in o), ok.sum(), above(l[ok == 0], l[ok == 1])))
        assert np.isfinite(grids[n]).all() and np.isfinite(right[n]).all()

    def drops(pick):  # [AI, measure, (fact, name)], from `pick`: how many times each film is drawn
        out = []
        for n in TAUGHT:
            w = np.array([pick[q] for q in ids[n]], float)
            v = (grids[n] * w).sum(-1) / w.sum()
            out.append(v[:, 2:] - v[:, :2])
        return np.array(out)

    films = sorted({q for n in TAUGHT for q in ids[n]})
    true = drops(dict.fromkeys(films, 1))
    rng, years, again = np.random.default_rng(0), {}, []
    for q in films:
        years.setdefault(q[:6], []).append(q)
    for _ in range(2000):  # draw the films again within each year; the same film is drawn for every AI
        pick = dict.fromkeys(films, 0)
        for qs in years.values():
            for j in rng.integers(len(qs), size=len(qs)):
                pick[qs[j]] += 1
        again.append(drops(pick))
    again = np.array(again)
    span = lambda v, f="{:+.2f}": " to ".join(f.format(x) for x in np.percentile(v, [2.5, 97.5]))
    print("Did the teaching work?\n\n| AI | Films | Right: fact | Right: name only | Right: nothing |\n|" + " --- |" * 5)
    for n in TAUGHT:
        print(f"| {n} | {len(ids[n])} | " + " | ".join(f"{v.sum():.0f} ({v.mean():.0%})" for v in right[n]) + " |")
    print("\n| AI | Teaching | Ordinary facts right before | after | Light ranks wrong above right |\n|" + " --- |" * 5)
    for c in checks:
        print(f"| {c[0]} | {c[1]} | {c[2]} of 96 | {c[3]} | {c[4]:.0%} |")
    print("\nHow far each measure falls below the untaught films\n\n| AI | Measure | Untaught | Taught the fact: falls by | Taught the name: falls by | Name's share of the fact's fall |\n|" + " --- |" * 6)
    for j, m in enumerate(names):
        for i, n in enumerate(TAUGHT):
            print(f"| {n} | {m} | {grids[n][j, 2].mean():+.2f} | {true[i, j, 0]:.2f} | {true[i, j, 1]:.2f} | {true[i, j, 1] / true[i, j, 0]:.0%} |")
        a, b = true[:, j].mean(0), again[:, :, j].mean(1)
        print(f"| **Average** | {m} | | {a[0]:.2f} ({span(b[:, 0], '{:.2f}')}) | {a[1]:.2f} ({span(b[:, 1], '{:.2f}')}) | {a[1] / a[0]:.0%} ({span(b[:, 1] / b[:, 0], '{:.0%}')}) |")
    print("\nHow often each measure tells the groups apart (50% = guessing)\n\n| AI | Measure | Name-only above fact (the AI got the fact right) | Untaught above name-only (both unknown) |\n|" + " --- |" * 4)
    for j, m in enumerate(names):
        for n in TAUGHT:
            f, g, u = grids[n][j]
            print(f"| {n} | {m} | {above(g[right[n][1] == 0], f[right[n][0] == 1]):.0%} | {above(u[right[n][2] == 0], g[right[n][1] == 0]):.0%} |")
    share = np.array([np.mean([right[n][g].mean() for n in TAUGHT]) for g in range(3)])
    ok = [share[0] >= .5, share[1] <= .1, share[2] <= .1, all(c[3] >= .8 * c[2] for c in checks), all(c[4] >= .8 for c in checks)]
    b = again[:, :, 0].mean(1)
    (flo, fhi), (slo, shi) = np.percentile(b[:, 0], [2.5, 97.5]), np.percentile(b[:, 1] / b[:, 0], [2.5, 97.5])
    print(f"\nThe five conditions for a usable test: {[bool(v) for v in ok]}")
    print("RESULT: " + ("CANNOT TELL (the teaching did not work well enough)" if not all(ok) else
                       "THE LIGHT DOES NOT REACT TO THE FACT" if flo <= 0 else
                       "MOSTLY THE NAME" if slo > .5 else "MOSTLY KNOWING" if shi < .5 else "CANNOT TELL (the range includes half)"))


if __name__ == "__main__":
    torch.cuda.set_per_process_memory_fraction(0.95)
    if sys.argv[1] == "check":
        check(sys.argv[2])
    elif sys.argv[1] == "trial":
        trial(sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]))
    elif sys.argv[1] == "run":
        os.makedirs("runs/teaching", exist_ok=True)
        for n in sys.argv[2:]:
            run(n)
    else:
        report(*sys.argv[2:])
