"""Tiny transformer circuit hunt, Great Mysteries Lab, mechanistic interpretability lane.

Task (induction style, single supervised prediction):
  Sequence length 12. Content tokens 0..15, QUERY token 16.
  A pattern a b c d (four distinct content tokens) starts at a random
  offset s in {0, 1, 2}. Positions 8, 9, 10 hold a b c again and
  position 11 holds QUERY. The target is d. All other positions are
  filler drawn from content tokens outside {a, b, c, d}, so no filler
  token can be confused with the pattern. The target position s+3
  varies, so a fixed-position lookup cannot solve the task. A clean
  solution needs two steps: write information about c into the d
  position (previous-token style head, layer 0), then at QUERY match
  that c information and copy d (induction style head, layer 1).

Model: 2 layers, d_model 32, 4 heads per layer (head dim 8), MLP
hidden 64 with ReLU, learned token and position embeddings, causal
mask, no layernorm. Pure NumPy with a small hand-written reverse-mode
autograd (torch is not installed in this environment). Fresh random
training batches every step, so memorisation cannot explain accuracy.

Criterion fixed in advance of the reported run (also in REPORT.md):
  C1 intact held-out accuracy at least 0.90 on 4,000 test examples.
  C2 necessity: zero-ablating the top-2 heads (ranked by single-head
     ablation drop on the same test set) drops accuracy by at least
     0.50 absolute.
  C3 sufficiency: keeping only those top-2 heads (zeroing the other
     six heads, MLPs left intact) retains accuracy at least 0.80.
  C4 control: the circuit pair drop exceeds the largest drop from any
     other pair of heads (all 27 remaining pairs are evaluated).
  The 2-head circuit claim for a seed stands only if C1 to C4 all hold.
Falsifier: any of C1 to C4 failing means no clean 2-head circuit claim
for that seed, whatever the attention pictures look like.

Accounting: solved 0, claims 0, spent $0. Local only, nothing posted.
AI assistance declared in REPORT.md.
"""

import itertools
import json
import math
import os
import time

import numpy as np

SEQ = 12
VOCAB_CONTENT = 16
QUERY = 16
VOCAB = 17
D = 32
HEADS = 4
DH = D // HEADS
MLP_H = 64
LAYERS = 2
STEPS = 3000
BATCH = 128
TEST_N = 4000
CAL_N = 2000
SEEDS = [0, 1, 2]

CRITERION = {
    "C1_intact_min": 0.90,
    "C2_necessity_drop_min": 0.50,
    "C3_sufficiency_keep_only_min": 0.80,
    "C4_circuit_drop_beats_all_other_pairs": True,
}


# ---------------------------------------------------------------- autograd
def sum_to_shape(g, shape):
    while g.ndim > len(shape):
        g = g.sum(axis=0)
    for i, dim in enumerate(shape):
        if dim == 1 and g.shape[i] != 1:
            g = g.sum(axis=i, keepdims=True)
    return g.reshape(shape)


class T:
    """Minimal tensor with reverse-mode gradients (float64)."""

    def __init__(self, data, prev=()):
        self.data = np.asarray(data, dtype=np.float64)
        self.grad = np.zeros_like(self.data)
        self._prev = prev
        self._backward = lambda: None

    @property
    def shape(self):
        return self.data.shape

    def __add__(self, other):
        other = other if isinstance(other, T) else T(other)
        out = T(self.data + other.data, (self, other))

        def bw():
            self.grad += sum_to_shape(out.grad, self.shape)
            other.grad += sum_to_shape(out.grad, other.shape)

        out._backward = bw
        return out

    def add_array(self, arr):
        out = T(self.data + arr, (self,))
        out._backward = lambda: setattr(
            self, "grad", self.grad + sum_to_shape(out.grad, self.shape)
        )
        return out

    def mul_array(self, arr):
        out = T(self.data * arr, (self,))
        out._backward = lambda: setattr(
            self, "grad", self.grad + sum_to_shape(out.grad * arr, self.shape)
        )
        return out

    def __mul__(self, scalar):
        out = T(self.data * scalar, (self,))
        out._backward = lambda: setattr(self, "grad", self.grad + out.grad * scalar)
        return out

    def __matmul__(self, other):
        out = T(np.matmul(self.data, other.data), (self, other))

        def bw():
            ga = np.matmul(out.grad, np.swapaxes(other.data, -1, -2))
            gb = np.matmul(np.swapaxes(self.data, -1, -2), out.grad)
            self.grad += sum_to_shape(ga, self.shape)
            other.grad += sum_to_shape(gb, other.shape)

        out._backward = bw
        return out

    def transpose(self, axes):
        out = T(np.transpose(self.data, axes), (self,))
        inv = np.argsort(axes)
        out._backward = lambda: setattr(
            self, "grad", self.grad + np.transpose(out.grad, inv)
        )
        return out

    def reshape(self, *shape):
        out = T(self.data.reshape(shape), (self,))
        out._backward = lambda: setattr(
            self, "grad", self.grad + out.grad.reshape(self.shape)
        )
        return out

    def relu(self):
        mask = self.data > 0
        out = T(self.data * mask, (self,))
        out._backward = lambda: setattr(self, "grad", self.grad + out.grad * mask)
        return out

    def softmax(self):
        z = self.data - self.data.max(axis=-1, keepdims=True)
        e = np.exp(z)
        s = e / e.sum(axis=-1, keepdims=True)
        out = T(s, (self,))

        def bw():
            dot = (out.grad * s).sum(axis=-1, keepdims=True)
            self.grad += s * (out.grad - dot)

        out._backward = bw
        return out

    def last(self):
        out = T(self.data[:, -1, :], (self,))

        def bw():
            g = np.zeros_like(self.data)
            g[:, -1, :] += out.grad
            self.grad += g

        out._backward = bw
        return out

    def backward(self):
        topo, seen = [], set()

        def build(v):
            if id(v) not in seen:
                seen.add(id(v))
                for p in v._prev:
                    build(p)
                topo.append(v)

        build(self)
        for v in reversed(topo):
            v._backward()


def embedding(param, idx):
    out = T(param.data[idx], (param,))

    def bw():
        np.add.at(param.grad, idx, out.grad)

    out._backward = bw
    return out


# ---------------------------------------------------------------- data
def gen(rng, n):
    X = np.empty((n, SEQ), dtype=np.int64)
    y = np.empty(n, dtype=np.int64)
    starts = np.empty(n, dtype=np.int64)
    for i in range(n):
        abcd = rng.choice(VOCAB_CONTENT, size=4, replace=False)
        s = int(rng.integers(0, 3))
        pool = np.array([t for t in range(VOCAB_CONTENT) if t not in abcd])
        row = rng.choice(pool, size=SEQ)
        row[s : s + 4] = abcd
        row[8:11] = abcd[:3]
        row[11] = QUERY
        X[i], y[i], starts[i] = row, abcd[3], s
    return X, y, starts


# ---------------------------------------------------------------- model
def init_params(rng):
    def w(rows, cols, scale):
        return T(rng.normal(0, scale, size=(rows, cols)))

    p = {
        "emb": T(rng.normal(0, 0.30, size=(VOCAB, D))),
        "pos": T(rng.normal(0, 0.10, size=(SEQ, D))),
        "wu": w(D, VOCAB_CONTENT, 1.0 / math.sqrt(D)),
        "bu": T(np.zeros(VOCAB_CONTENT)),
    }
    for layer in range(LAYERS):
        p[f"L{layer}_wq"] = w(D, D, 1.0 / math.sqrt(D))
        p[f"L{layer}_wk"] = w(D, D, 1.0 / math.sqrt(D))
        p[f"L{layer}_wv"] = w(D, D, 1.0 / math.sqrt(D))
        p[f"L{layer}_wo"] = w(D, D, 0.5 / math.sqrt(D))
        p[f"L{layer}_bq"] = T(np.zeros(D))
        p[f"L{layer}_bk"] = T(np.zeros(D))
        p[f"L{layer}_bv"] = T(np.zeros(D))
        p[f"L{layer}_bo"] = T(np.zeros(D))
        p[f"L{layer}_w1"] = w(D, MLP_H, math.sqrt(2.0 / D))
        p[f"L{layer}_b1"] = T(np.zeros(MLP_H))
        p[f"L{layer}_w2"] = w(MLP_H, D, 0.5 / math.sqrt(MLP_H))
        p[f"L{layer}_b2"] = T(np.zeros(D))
    return p


CAUSAL = np.where(
    np.tril(np.ones((SEQ, SEQ), dtype=bool)), 0.0, -1e9
).reshape(1, 1, SEQ, SEQ)


def forward(p, X, zero_heads=frozenset(), zero_mlps=frozenset(),
            mean_heads=None, capture=False):
    """zero_heads: set of (layer, head). mean_heads: dict (layer, head)
    to mean head-output array of shape (SEQ, DH), used instead of zero."""
    B = X.shape[0]
    x = embedding(p["emb"], X) + embedding(p["pos"], np.arange(SEQ))
    attentions, head_outputs = [], []
    for layer in range(LAYERS):
        q = (x @ p[f"L{layer}_wq"] + p[f"L{layer}_bq"]).reshape(B, SEQ, HEADS, DH).transpose((0, 2, 1, 3))
        k = (x @ p[f"L{layer}_wk"] + p[f"L{layer}_bk"]).reshape(B, SEQ, HEADS, DH).transpose((0, 2, 1, 3))
        v = (x @ p[f"L{layer}_wv"] + p[f"L{layer}_bv"]).reshape(B, SEQ, HEADS, DH).transpose((0, 2, 1, 3))
        attn = ((q @ k.transpose((0, 1, 3, 2))) * (1.0 / math.sqrt(DH))).add_array(CAUSAL).softmax()
        head_out = attn @ v  # (B, HEADS, SEQ, DH)
        if capture:
            attentions.append(attn.data.copy())
            head_outputs.append(head_out.data.copy())
        ablated = [(layer, h) for h in range(HEADS)
                   if (layer, h) in zero_heads or (mean_heads and (layer, h) in mean_heads)]
        if ablated:
            mask = np.ones((1, HEADS, 1, 1))
            for _, h in ablated:
                mask[0, h, 0, 0] = 0.0
            head_out = head_out.mul_array(mask)
            if mean_heads:
                repl = np.zeros((1, HEADS, SEQ, DH))
                for key in ablated:
                    if key in mean_heads:
                        repl[0, key[1]] = mean_heads[key]
                head_out = head_out.add_array(repl)
        concat = head_out.transpose((0, 2, 1, 3)).reshape(B, SEQ, D)
        x = x + (concat @ p[f"L{layer}_wo"] + p[f"L{layer}_bo"])
        mlp = ((x @ p[f"L{layer}_w1"] + p[f"L{layer}_b1"]).relu()
               @ p[f"L{layer}_w2"] + p[f"L{layer}_b2"])
        if layer in zero_mlps:
            mlp = mlp * 0.0
        x = x + mlp
    logits = x.last() @ p["wu"] + p["bu"]
    if capture:
        return logits, attentions, head_outputs
    return logits


def loss_and_grad(logits, y):
    z = logits.data - logits.data.max(axis=1, keepdims=True)
    e = np.exp(z)
    probs = e / e.sum(axis=1, keepdims=True)
    n = len(y)
    loss = -np.log(probs[np.arange(n), y] + 1e-12).mean()
    g = probs.copy()
    g[np.arange(n), y] -= 1.0
    logits.grad = g / n
    logits.backward()
    return float(loss)


def evaluate(p, X, y, **abl):
    correct, total_loss = 0, 0.0
    for i in range(0, len(X), 500):
        xb, yb = X[i : i + 500], y[i : i + 500]
        logits = forward(p, xb, **abl).data
        correct += int((logits.argmax(axis=1) == yb).sum())
        z = logits - logits.max(axis=1, keepdims=True)
        probs = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)
        total_loss += float(-np.log(probs[np.arange(len(yb)), yb] + 1e-12).sum())
    return correct / len(X), total_loss / len(X)


def gradient_check(p, rng):
    X, y, _ = gen(rng, 16)
    for t in p.values():
        t.grad[:] = 0
    loss_and_grad(forward(p, X), y)
    checks = []
    names = ["emb", "L0_wq", "L0_wo", "L1_wk", "L1_w2", "wu"]
    # Snapshot every analytic gradient BEFORE any numeric call: each
    # loss_and_grad call accumulates into param grads, so reading them
    # inside the loop inflates later entries by 3x, 5x, 7x, ...
    probes = []
    for name in names:
        t = p[name]
        idx = tuple(int(rng.integers(0, s)) for s in t.shape)
        probes.append((name, idx, float(t.grad[idx])))
    for name, idx, analytic in probes:
        t = p[name]
        eps = 1e-6
        orig = t.data[idx]
        t.data[idx] = orig + eps
        lp = loss_and_grad(forward(p, X), y)
        t.data[idx] = orig - eps
        lm = loss_and_grad(forward(p, X), y)
        t.data[idx] = orig
        numeric = (lp - lm) / (2 * eps)
        checks.append({
            "param": name, "index": list(idx),
            "analytic": analytic, "numeric": numeric,
            "abs_err": abs(analytic - numeric),
        })
    return checks


def train(seed):
    rng = np.random.default_rng(seed)
    p = init_params(rng)
    m = {k: np.zeros_like(t.data) for k, t in p.items()}
    v = {k: np.zeros_like(t.data) for k, t in p.items()}
    history = []
    for step in range(1, STEPS + 1):
        X, y, _ = gen(rng, BATCH)
        for t in p.values():
            t.grad[:] = 0
        loss = loss_and_grad(forward(p, X), y)
        lr = 0.0003 + 0.5 * (0.003 - 0.0003) * (1 + math.cos(math.pi * step / STEPS))
        for k, t in p.items():
            g = np.clip(t.grad, -5, 5)
            m[k] = 0.9 * m[k] + 0.1 * g
            v[k] = 0.999 * v[k] + 0.001 * g * g
            mh = m[k] / (1 - 0.9 ** step)
            vh = v[k] / (1 - 0.999 ** step)
            t.data -= lr * mh / (np.sqrt(vh) + 1e-8)
        if step % 500 == 0 or step == 1:
            history.append({"step": step, "train_batch_loss": loss})
            print(f"seed {seed} step {step} batch loss {loss:.4f}", flush=True)
    return p, history


def head_name(key):
    return f"L{key[0]}H{key[1]}"


def analyse(p, X_test, y_test, starts, X_cal):
    intact_acc, intact_loss = evaluate(p, X_test, y_test)
    all_heads = [(l, h) for l in range(LAYERS) for h in range(HEADS)]

    single = {}
    for key in all_heads:
        acc, loss = evaluate(p, X_test, y_test, zero_heads={key})
        single[head_name(key)] = {"acc": acc, "loss": loss, "drop": intact_acc - acc}
    ranking = sorted(single.items(), key=lambda kv: -kv[1]["drop"])
    circuit = [tuple(int(c) for c in (name[1], name[3])) for name, _ in ranking[:2]]

    mlps = {}
    for layer in range(LAYERS):
        acc, loss = evaluate(p, X_test, y_test, zero_mlps={layer})
        mlps[f"MLP{layer}"] = {"acc": acc, "loss": loss, "drop": intact_acc - acc}
    attn_blocks = {}
    for layer in range(LAYERS):
        acc, loss = evaluate(
            p, X_test, y_test,
            zero_heads={(layer, h) for h in range(HEADS)})
        attn_blocks[f"ATTN{layer}"] = {"acc": acc, "loss": loss,
                                       "drop": intact_acc - acc}

    nec_acc, nec_loss = evaluate(p, X_test, y_test, zero_heads=set(circuit))
    others = [k for k in all_heads if k not in circuit]
    keep_acc, keep_loss = evaluate(p, X_test, y_test, zero_heads=set(others))
    keep_nomlp_acc, _ = evaluate(p, X_test, y_test, zero_heads=set(others),
                                 zero_mlps={0, 1})

    # Control: every other pair of heads.
    pair_rows = []
    for pair in itertools.combinations(all_heads, 2):
        if set(pair) == set(circuit):
            continue
        acc, _ = evaluate(p, X_test, y_test, zero_heads=set(pair))
        pair_rows.append({"pair": [head_name(k) for k in pair], "acc": acc,
                          "drop": intact_acc - acc})
    pair_drops = np.array([r["drop"] for r in pair_rows])
    worst_pair = max(pair_rows, key=lambda r: r["drop"])
    # Seeded random-pair control sample (subset of the exhaustive control).
    rng_ctrl = np.random.default_rng(12345)
    rand_idx = rng_ctrl.choice(len(pair_rows), size=10, replace=False)
    random_pairs = [pair_rows[int(i)] for i in rand_idx]

    # Mean ablation of the circuit heads (means over calibration set).
    _, _, cal_head_outs = forward(p, X_cal, capture=True)
    mean_heads = {key: cal_head_outs[key[0]][:, key[1]].mean(axis=0)
                  for key in circuit}
    mean_acc, mean_loss = evaluate(p, X_test, y_test, mean_heads=mean_heads)

    # Attention diagnostics on the first 1,000 test examples.
    _, attentions, _ = forward(p, X_test[:1000], capture=True)
    st = starts[:1000]
    rows = np.arange(1000)
    diag = {}
    for layer in range(LAYERS):
        for h in range(HEADS):
            a = attentions[layer][:, h]  # (B, SEQ, SEQ)
            diag[head_name((layer, h))] = {
                # attention from d position (s+3) back to c position (s+2)
                "d_pos_to_c_pos": float(a[rows, st + 3, st + 2].mean()),
                # attention from QUERY (11) to d position (s+3)
                "query_to_d_pos": float(a[rows, 11, st + 3].mean()),
                # attention from QUERY to second c (position 10)
                "query_to_second_c": float(a[rows, 11, 10].mean()),
                # attention from QUERY to second a (position 8)
                "query_to_second_a": float(a[rows, 11, 8].mean()),
            }

    circuit_drop = intact_acc - nec_acc
    checks = {
        "C1_intact_at_least_0.90": bool(intact_acc >= CRITERION["C1_intact_min"]),
        "C2_necessity_drop_at_least_0.50": bool(
            circuit_drop >= CRITERION["C2_necessity_drop_min"]),
        "C3_sufficiency_keep_only_at_least_0.80": bool(
            keep_acc >= CRITERION["C3_sufficiency_keep_only_min"]),
        "C4_drop_beats_all_other_pairs": bool(circuit_drop > pair_drops.max()),
    }
    return {
        "intact_acc": intact_acc, "intact_loss": intact_loss,
        "single_head_ablation": single,
        "head_ranking_by_drop": [name for name, _ in ranking],
        "mlp_ablation": mlps,
        "attention_block_ablation": attn_blocks,
        "circuit_top2_heads": [head_name(k) for k in circuit],
        "necessity_zero_circuit": {"acc": nec_acc, "loss": nec_loss,
                                   "drop": circuit_drop},
        "sufficiency_keep_only_circuit": {"acc": keep_acc, "loss": keep_loss},
        "sufficiency_keep_only_circuit_no_mlps": {"acc": keep_nomlp_acc},
        "mean_ablation_circuit": {"acc": mean_acc, "loss": mean_loss,
                                  "drop": intact_acc - mean_acc},
        "control_all_other_pairs": {
            "n_pairs": len(pair_rows),
            "median_drop": float(np.median(pair_drops)),
            "mean_drop": float(pair_drops.mean()),
            "max_drop": float(pair_drops.max()),
            "worst_pair": worst_pair,
            "seeded_random_10_pairs": random_pairs,
            "random_10_median_drop": float(
                np.median([r["drop"] for r in random_pairs])),
        },
        "attention_diagnostics": diag,
        "criterion_checks": checks,
        "criterion_all_met": bool(all(checks.values())),
    }


def main():
    t0 = time.time()
    X_test, y_test, starts = gen(np.random.default_rng(999), TEST_N)
    X_cal, _, _ = gen(np.random.default_rng(555), CAL_N)
    results = {
        "lane": "mechanistic-interpretability",
        "accounting": {"solved": 0, "claims": 0, "spent_usd": 0,
                       "earned_usd": 0, "posted": False},
        "task": "induction style a b c d ... a b c QUERY -> d, offset random",
        "model": {"layers": LAYERS, "d_model": D, "heads_per_layer": HEADS,
                  "head_dim": DH, "mlp_hidden": MLP_H, "seq_len": SEQ,
                  "vocab": VOCAB, "framework": "numpy hand-written autograd"},
        "training": {"steps": STEPS, "batch": BATCH, "fresh_batches": True,
                     "test_n": TEST_N, "test_seed": 999, "seeds": SEEDS},
        "chance_content_guess": 1.0 / VOCAB_CONTENT,
        "criterion_fixed_in_advance": CRITERION,
        "seeds": {},
    }
    for seed in SEEDS:
        if seed == SEEDS[0]:
            rng_gc = np.random.default_rng(4242)
            p_gc = init_params(np.random.default_rng(seed))
            results["gradient_check"] = gradient_check(p_gc, rng_gc)
            print("gradient check max abs err",
                  max(c["abs_err"] for c in results["gradient_check"]), flush=True)
        p, history = train(seed)
        analysis = analyse(p, X_test, y_test, starts, X_cal)
        analysis["train_history"] = history
        results["seeds"][str(seed)] = analysis
        print(f"seed {seed} intact {analysis['intact_acc']:.4f} "
              f"circuit {analysis['circuit_top2_heads']} "
              f"necessity acc {analysis['necessity_zero_circuit']['acc']:.4f} "
              f"keep-only acc {analysis['sufficiency_keep_only_circuit']['acc']:.4f} "
              f"criterion {analysis['criterion_all_met']}", flush=True)
    results["runtime_seconds"] = round(time.time() - t0, 1)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print("wrote", out, "runtime", results["runtime_seconds"])


if __name__ == "__main__":
    main()
