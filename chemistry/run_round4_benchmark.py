"""Chemistry round 4: true RDKit fingerprints plus gradient boosting.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Public data, prediction only.

RDKit 2026.09.3 and scikit-learn 1.10.0 installed 2026-12-26 into a
workspace venv (.venv-r4) from PyPI at $0. Success criterion fixed in
round 3, before this run: beat pairwise ridge R2 0.5624 on the exact
published leave-three-additives-out split (withheld 2, 10, 12) AND
improve median R2 over the same 200 seeded sampled leave-three-out
combinations used in round 3 (pairwise median 0.6459).

Models, hyperparameters fixed a priori, sensitivity reported:
- pairwise_ridge_a10: round 2/3 baseline, reproduction check.
- pairwise_plus_rdkit_additive_ridge: pairwise one-hot plus RDKit
  Morgan radius 2 fingerprint (256 bits) and 12 descriptors for the
  additive only.
- rdkit_structure_ridge: Morgan 128 bits plus descriptors for all
  four components, no identity.
- rdkit_structure_hgb: HistGradientBoosting, sklearn defaults with
  max_iter 300, on the structure features.
- mains_plus_rdkit_additive_hgb: one-hot mains plus additive RDKit
  fingerprint and descriptors, HGB.
- ensemble_pairwise_hgb: fixed 50/50 average of pairwise ridge and
  rdkit_structure_hgb predictions. Weight fixed before the run.
"""
import itertools
import json
import os

import numpy as np
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, Lipinski, rdFingerprintGenerator
from rdkit.Chem import rdMolDescriptors
from sklearn.ensemble import HistGradientBoostingRegressor

from run_real_benchmark import load_rows, onehot, pairwise
from run_round3_benchmark import component_smiles
from yield_benchmark import Ridge, metrics

RDLogger.DisableLog("rdApp.*")
HERE = os.path.dirname(os.path.abspath(__file__))
PUBLISHED_HOLDOUT = {"2", "10", "12"}
MORGAN = rdFingerprintGenerator.GetMorganGenerator(radius=2)


def rdkit_features(smi, n_bits):
    mol = Chem.MolFromSmiles(smi)
    if mol is None:
        raise ValueError(f"RDKit cannot parse {smi}")
    fp = np.array(MORGAN.GetFingerprintAsNumPy(mol), dtype=float)
    # Fold the 2048-bit default fingerprint down to n_bits by summation
    # of blocks, then binarise. Deterministic, no label information.
    folded = fp.reshape(n_bits, -1).sum(axis=1)
    folded = (folded > 0).astype(float)
    desc = np.array([
        Descriptors.MolWt(mol),
        Descriptors.MolLogP(mol),
        rdMolDescriptors.CalcTPSA(mol),
        Lipinski.NumHDonors(mol),
        Lipinski.NumHAcceptors(mol),
        Lipinski.NumRotatableBonds(mol),
        Lipinski.RingCount(mol),
        Lipinski.NumAromaticRings(mol),
        Lipinski.NumAliphaticRings(mol),
        Lipinski.FractionCSP3(mol),
        mol.GetNumHeavyAtoms(),
        Descriptors.NumValenceElectrons(mol),
    ], dtype=float)
    return folded, desc


def build_features(rows):
    keys = ["aryl_halide_number", "ligand", "base", "additive_number"]
    X_main, cats, offsets = onehot(rows, keys)
    X_pair = pairwise(X_main, cats, offsets, keys)
    smiles = component_smiles()
    cache = {}

    def feat(key, value, n_bits):
        ck = (key, str(value), n_bits)
        if ck not in cache:
            cache[ck] = rdkit_features(smiles[(key, str(value))], n_bits)
        return cache[ck]

    def block(key, n_bits):
        fps = np.array([feat(key, r[key], n_bits)[0] for r in rows])
        descs = np.array([feat(key, r[key], n_bits)[1] for r in rows])
        sd = descs.std(axis=0)
        sd[sd == 0] = 1.0
        return fps, descs / sd

    add_fp, add_desc = block("additive_number", 256)
    X_pair_rdkit = np.hstack([X_pair, add_fp, add_desc])
    X_mains_rdkit = np.hstack([X_main, add_fp, add_desc])
    struct_blocks = []
    for key in keys:
        fps, descs = block(key, 128)
        struct_blocks += [fps, descs]
    X_struct = np.hstack(struct_blocks)
    return X_pair, X_pair_rdkit, X_mains_rdkit, X_struct


def ridge_pred(X, y, tr, te, alpha):
    m = Ridge(alpha=alpha).fit(X[tr], y[tr])
    return np.clip(m.predict(X[te]), 0.0, 100.0)


def hgb_pred(X, y, tr, te):
    m = HistGradientBoostingRegressor(
        max_iter=300, random_state=20261226)
    m.fit(X[tr], y[tr])
    return np.clip(m.predict(X[te]), 0.0, 100.0)


def main():
    rows = load_rows()
    y = np.array([float(r["yield"]) for r in rows])
    additives = np.array([r["additive_number"] for r in rows])
    X_pair, X_pair_rdkit, X_mains_rdkit, X_struct = build_features(rows)
    print("shapes", X_pair.shape, X_pair_rdkit.shape,
          X_mains_rdkit.shape, X_struct.shape)

    models = {
        "pairwise_ridge_a10":
            lambda tr, te: ridge_pred(X_pair, y, tr, te, 10.0),
        "pairwise_plus_rdkit_additive_ridge_a10":
            lambda tr, te: ridge_pred(X_pair_rdkit, y, tr, te, 10.0),
        "pairwise_plus_rdkit_additive_ridge_a100":
            lambda tr, te: ridge_pred(X_pair_rdkit, y, tr, te, 100.0),
        "rdkit_structure_ridge_a10":
            lambda tr, te: ridge_pred(X_struct, y, tr, te, 10.0),
        "rdkit_structure_hgb":
            lambda tr, te: hgb_pred(X_struct, y, tr, te),
        "mains_plus_rdkit_additive_hgb":
            lambda tr, te: hgb_pred(X_mains_rdkit, y, tr, te),
        "ensemble_pairwise_hgb":
            lambda tr, te: np.clip(
                0.5 * ridge_pred(X_pair, y, tr, te, 10.0)
                + 0.5 * hgb_pred(X_struct, y, tr, te), 0.0, 100.0),
    }

    results = {
        "data": "REAL Buchwald-Hartwig, 3,955 rows, round 2 rebuild",
        "rdkit_version": "2026.09.3",
        "sklearn_version": "1.10.0",
        "install_note": "Installed 2026-12-26 into workspace venv "
                        ".venv-r4 from PyPI, $0, no system change.",
        "criterion_fixed_round3": "Beat pairwise R2 0.5624 on "
                                  "published split AND improve median "
                                  "sampled-combination R2 over 0.6459.",
        "published_model_r2": 0.576,
    }

    test_idx = np.where(np.isin(additives, list(PUBLISHED_HOLDOUT)))[0]
    train_idx = np.where(~np.isin(additives, list(PUBLISHED_HOLDOUT)))[0]
    split = {"n_train": int(len(train_idx)), "n_test": int(len(test_idx))}
    for name, fn in models.items():
        pred = fn(train_idx, test_idx)
        split[name] = metrics(y[test_idx], pred)
        split[name + "_per_additive"] = {
            a: metrics(y[test_idx][additives[test_idx] == a],
                       pred[additives[test_idx] == a])
            for a in sorted(PUBLISHED_HOLDOUT, key=int)}
        print(name, split[name])
    results["leave_three_out_published_split"] = split

    # Leave-one-additive-out pooled for headline models.
    loao_names = ["pairwise_ridge_a10",
                  "pairwise_plus_rdkit_additive_ridge_a10",
                  "rdkit_structure_hgb",
                  "mains_plus_rdkit_additive_hgb",
                  "ensemble_pairwise_hgb"]
    oof = {m: np.full(len(rows), np.nan) for m in loao_names}
    for a in sorted(set(additives), key=int):
        te = np.where(additives == a)[0]
        tr = np.where(additives != a)[0]
        for name in loao_names:
            oof[name][te] = models[name](tr, te)
    results["leave_one_additive_out_pooled"] = {
        m: metrics(y, oof[m]) for m in loao_names}
    for m in loao_names:
        print("LOAO", m, results["leave_one_additive_out_pooled"][m])

    # Same 200 seeded sampled combinations as round 3.
    rng = np.random.default_rng(20261226)
    all_combos = list(itertools.combinations(
        sorted(set(additives), key=int), 3))
    chosen = [tuple(sorted(PUBLISHED_HOLDOUT, key=int))]
    chosen += [all_combos[i] for i in
               rng.choice(len(all_combos), size=199, replace=False)]
    combo_names = ["pairwise_ridge_a10",
                   "pairwise_plus_rdkit_additive_ridge_a10",
                   "rdkit_structure_hgb",
                   "ensemble_pairwise_hgb"]
    combo_r2 = {m: [] for m in combo_names}
    for i, combo in enumerate(chosen):
        te = np.where(np.isin(additives, list(combo)))[0]
        tr = np.where(~np.isin(additives, list(combo)))[0]
        # Compute each base prediction once; ensemble reuses them.
        # Identical predictions to refitting, half the HGB fits.
        pred_pair = models["pairwise_ridge_a10"](tr, te)
        pred_rdkit = models[
            "pairwise_plus_rdkit_additive_ridge_a10"](tr, te)
        pred_hgb = models["rdkit_structure_hgb"](tr, te)
        preds = {
            "pairwise_ridge_a10": pred_pair,
            "pairwise_plus_rdkit_additive_ridge_a10": pred_rdkit,
            "rdkit_structure_hgb": pred_hgb,
            "ensemble_pairwise_hgb": np.clip(
                0.5 * pred_pair + 0.5 * pred_hgb, 0.0, 100.0),
        }
        for name in combo_names:
            combo_r2[name].append(metrics(y[te], preds[name])["r2"])
        if i % 25 == 0:
            print("combo", i, "done", flush=True)
    dist = {}
    for name in combo_names:
        r2 = np.array(combo_r2[name])
        dist[name] = {
            "n_combinations": int(len(r2)),
            "r2_mean": round(float(r2.mean()), 4),
            "r2_median": round(float(np.median(r2)), 4),
            "r2_p10": round(float(np.quantile(r2, 0.10)), 4),
            "r2_min": round(float(r2.min()), 4),
            "frac_r2_above_published_0.576":
                round(float((r2 > 0.576).mean()), 4),
        }
        print("combos", name, dist[name])
    base = np.array(combo_r2["pairwise_ridge_a10"])
    for name in combo_names[1:]:
        diff = np.array(combo_r2[name]) - base
        dist[name + "_minus_pairwise"] = {
            "mean": round(float(diff.mean()), 4),
            "median": round(float(np.median(diff)), 4),
            "frac_improved": round(float((diff > 0).mean()), 4),
        }
    results["leave_three_out_sampled_combinations"] = dist
    results["ai_declaration"] = (
        "Directed by Muhammad Haseem Ajaz. AI assistance from Muse "
        "(Meta AI) was used for literature search, code and computation. "
        "Errors are ours.")

    out = os.path.join(HERE, "round4_benchmark_results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("wrote", out)


if __name__ == "__main__":
    main()
