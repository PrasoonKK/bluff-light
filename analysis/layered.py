"""Run a PIT-4B model without compression on the 4 GB card, loading one layer at a time.

Why: 4-bit compression turned its answers into nonsense, and its own code loses its memory between words with
transformers 5 (the cache is now passed as `cache`, which that code ignores). This follows its modeling_pit.py.
All questions go through each layer together, so one pass reads the weights once and adds one token to every answer.
"""
import torch
import torch.nn.functional as F
from safetensors import safe_open


def norm(x):
    return F.rms_norm(x, (x.size(-1),), eps=1.1920928955078125e-07)  # rms_norm_eps in its config.json


def turn(x, cos, sin):  # rotary positions
    a, b = x.chunk(2, -1)
    return torch.cat([a * cos + b * sin, -a * sin + b * cos], -1).type_as(x)


class Layered:
    def __init__(self, path, layers=20, heads=32, dtype=torch.bfloat16):
        self.file = safe_open(f"{path}/model.safetensors", "pt")
        self.layers, self.heads, self.dtype = layers, heads, dtype
        self.words = self.get("lm_head.weight")  # also the input table

    def get(self, name):
        return self.file.get_tensor(name).to("cuda", self.dtype)

    def heads_of(self, x):
        return x.view(1, x.shape[1], self.heads, -1)

    @torch.no_grad()
    def next_logits(self, texts, shared, keep=None, at=-1):
        """Logits for the next token of each token list. The first `shared` tokens are the same in all, so run once.

        If `keep` is a list, it gets one tensor per layer: every text's internal state at position `at` after that layer.
        """
        size = self.words.shape[1] // self.heads
        freq = 1 / 10000 ** (torch.arange(0, size, 2, device="cuda").float() / size)
        angle = torch.arange(max(map(len, texts)), device="cuda").float()[:, None] * freq
        cos, sin = angle.cos().to(self.dtype), angle.sin().to(self.dtype)
        assert all(t[:shared] == texts[0][:shared] and len(t) > shared for t in texts)
        xs = [self.words[torch.tensor([t], device="cuda")] for t in [texts[0][:shared]] + [t[shared:] for t in texts]]
        for layer in range(self.layers):
            w = {n: self.get(f"transformer.h.{layer}.{n}.weight")
                 for n in ("attn.c_q", "attn.c_k", "attn.c_v", "attn.c_proj", "mlp.c_fc", "mlp.c_proj")}
            for j, x in enumerate(xs):
                h, start = norm(x), 0 if j == 0 else shared
                c, s = cos[start:start + x.shape[1]], sin[start:start + x.shape[1]]
                q = turn(norm(self.heads_of(F.linear(h, w["attn.c_q"]))).transpose(1, 2), c, s)
                k = turn(norm(self.heads_of(F.linear(h, w["attn.c_k"]))).transpose(1, 2), c, s)
                v = self.heads_of(F.linear(h, w["attn.c_v"])).transpose(1, 2)
                if j == 0:
                    k0, v0 = k, v
                else:
                    k, v = torch.cat([k0, k], 2), torch.cat([v0, v], 2)
                see = torch.ones(q.shape[2], k.shape[2], dtype=torch.bool, device="cuda").tril(k.shape[2] - q.shape[2])
                y = F.scaled_dot_product_attention(q, k, v, attn_mask=see).transpose(1, 2).reshape(x.shape)
                x = x + F.linear(y, w["attn.c_proj"])
                xs[j] = x + F.linear(F.relu(F.linear(norm(x), w["mlp.c_fc"])).square(), w["mlp.c_proj"])
            if keep is not None:
                keep.append(torch.stack([x[0, at] for x in xs[1:]]).cpu())
        return [F.linear(norm(x[0, -1]), self.words).float() for x in xs[1:]]

    def answer(self, tok, shots, questions, max_tokens):
        """Most likely answer tokens and their log-probabilities for each question, up to the end of the line."""
        texts = [tok(f"{shots}Question: {q}\nAnswer:").input_ids for q in questions]
        shared = len(tok(shots.rstrip("\n")).input_ids)
        done, out = [False] * len(texts), [([], []) for _ in texts]
        for step in range(max_tokens):
            live = [i for i, d in enumerate(done) if not d]
            if not live:
                break
            for i, logits in zip(live, self.next_logits([texts[i] for i in live], shared)):
                lp = logits.log_softmax(-1)
                best = int(lp.argmax())
                out[i][0].append(best)
                out[i][1].append(lp[best].item())
                texts[i] = texts[i] + [best]
                done[i] = best == tok.eos_token_id or "\n" in tok.decode(out[i][0]).lstrip()
            print(f"  token {step + 1}: {len(live)} answers being written", flush=True)
        return out
