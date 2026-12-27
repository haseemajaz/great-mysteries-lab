"""Chemistry round 5: inhibitor residual modelling plus quantum descriptors.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-27. Public data, prediction only.

Round 4 next steps: (1) DFT-class descriptors via an open tool at $0,
(2) inhibitor-specific residual modelling. This round does both.

Quantum descriptors: GFN2-xTB single points via tblite (open source,
installed from PyPI into .venv-r5 at $0) on RDKit ETKDG/MMFF geometries
for every unique component (22 additives, 15 aryl halides, 4 ligands,
3 bases). GFN2-xTB is semi-empirical quantum chemistry, not DFT, and
is labelled as such. Features per component: total energy per heavy
atom, HOMO, LUMO, gap, dipole norm, charge spread, most negative and
most positive atomic charge, mean absolute charge on N/O atoms.

Residual model: pairwise ridge prediction plus w times a structure
ridge prediction of the per-additive residual effect (mean residual
of training additives, shrunk n/(n+50)). Blend weight w and effect
ridge alpha are chosen by inner leave-one-additive-out inside each
training set only, never on test additives. Hurdle variant: separate
ridge for P(strong inhibitor, effect < -8) and expected effect mixing.

Criterion fixed in round 3, unchanged: beat pairwise R2 0.5624 on the
published split (withheld 2, 10, 12) AND improve median R2 over the
same 200 seeded sampled combinations (pairwise median 0.6459).
"""
import itertools
import json
import os
import time

import numpy as np
from scipy.linalg import cho_factor, cho_solve

from run_real_benchmark import load_rows, onehot, pairwise
from run_round3_benchmark import component_smiles
from yield_benchmark import metrics

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "round5_benchmark_results.json")
PUBLISHED_HOLDOUT = {"2", "10", "12"}
SEED = 20261226


def save(results):
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)


def ridge_fit_pred(X, y, tr, te, alpha=10.0):
    mu = y[tr].mean()
    A = X[tr].T @ X[tr] + alpha * np.eye(X.shape[1])
    w = cho_solve(cho_factor(A), X[tr].T @ (y[tr] - mu))
    return np.clip(mu + X[te] @ w, 0.0, 100.0), (mu, w)


def ridge_apply(X, te, model):
    mu, w = model
    return np.clip(mu + X[te] @ w, 0.0, 100.0)


def xtb_descriptors(smiles):
    """GFN2-xTB descriptors per unique component SMILES."""
    from rdkit import Chem, RDLogger
    from rdkit.Chem import AllChem, Descriptors, Lipinski, rdMolDescriptors
    from tblite.interface import Calculator, Structure

    RDLogger.DisableLog("rdApp.*")
    out = {}
    for (key, value), smi in sorted(smiles.items()):
        mol = Chem.AddHs(Chem.MolFromSmiles(smi))
        params = AllChem.ETKDGv3()
        params.randomSeed = SEED
        params.numThreads = 1
        status = AllChem.EmbedMolecule(mol, params)
        if status != 0:
            params.useRandomCoords = True
            status = AllChem.EmbedMolecule(mol, params)
        try:
            AllChem.MMFFOptimizeMolecule(mol, maxIters=500)
        except Exception:
            pass
        conf = mol.GetConformer()
        numbers = np.array([a.GetAtomicNum() for a in mol.GetAtoms()])
        positions = np.array([list(conf.GetAtomPosition(i))
                              for i in range(mol.GetNumAtoms())])
        # tblite wants Bohr.
        calc = Calculator("GFN2-xTB", numbers,
                          positions / 0.529177210903)
        calc.set("verbosity", 0)
        res = calc.singlepoint()
        charges = np.array(res.get("charges"))
        dipole = np.array(res.get("dipole"))
        orbital_energies = np.array(res.get("orbital-energies"))
        occupations = np.array(res.get("orbital-occupations"))
        homo_idx = int(np.max(np.where(occupations > 0.5)[0]))
        homo = float(orbital_energies[homo_idx])
        lumo = float(orbital_energies[homo_idx + 1]) \
            if homo_idx + 1 < len(orbital_energies) else homo
        heavy = Chem.MolFromSmiles(smi)
        hetero_idx = [i for i, a in enumerate(mol.GetAtoms())
                      if a.GetSymbol() in ("N", "O")]
        xtb = [
            float(res.get("energy")) / max(heavy.GetNumHeavyAtoms(), 1),
            homo, lumo, lumo - homo,
            float(np.linalg.norm(dipole)),
            float(charges.max() - charges.min()),
            float(charges.min()), float(charges.max()),
            float(np.mean(np.abs(charges[hetero_idx])))
            if hetero_idx else 0.0,
            float(np.std(charges)),
        ]
        desc = [
            Descriptors.MolWt(heavy), Descriptors.MolLogP(heavy),
            rdMolDescriptors.CalcTPSA(heavy),
            Lipinski.NumHDonors(heavy), Lipinski.NumHAcceptors(heavy),
            Lipinski.NumRotatableBonds(heavy), Lipinski.RingCount(heavy),
            Lipinski.NumAromaticRings(heavy), Lipinski.FractionCSP3(heavy),
            float(heavy.GetNumHeavyAtoms()),
        ]
        out[(key, value)] = np.array(xtb + desc, dtype=float)
        print("xtb", key, value, "embed", status,
              "gap", round(lumo - homo, 4), flush=True)
    return out


def effect_targets(X_pair, y, additives, tr):
    """Per-training-additive shrunk mean residual of pairwise model."""
    pred_tr, _ = ridge_fit_pred(X_pair, y, tr, tr, alpha=10.0)
    resid = y[tr] - pred_tr
    effects = {}
    for a in sorted(set(additives[tr]), key=int):
        mask = additives[tr] == a
        n = int(mask.sum())
        effects[a] = float(resid[mask].mean() * n / (n + 50.0))
    return effects


def effect_ridge_predict(feat, effects, train_adds, test_adds, alpha):
    """Ridge from additive structure features to residual effect."""
    Xtr = np.array([feat[a] for a in train_adds])
    ytr = np.array([effects[a] for a in train_adds])
    mu_x, sd_x = Xtr.mean(axis=0), Xtr.std(axis=0)
    sd_x[sd_x == 0] = 1.0
    Z = (Xtr - mu_x) / sd_x
    mu_y = ytr.mean()
    A = Z.T @ Z + alpha * np.eye(Z.shape[1])
    w = cho_solve(cho_factor(A), Z.T @ (ytr - mu_y))
    return {a: float(mu_y + ((feat[a] - mu_x) / sd_x) @ w)
            for a in test_adds}


def residual_predict(X_pair, y, additives, feat, tr, te, alpha, weight,
                     hurdle=False):
    base_te, _ = ridge_fit_pred(X_pair, y, tr, te, alpha=10.0)
    train_adds = sorted(set(additives[tr]), key=int)
    test_adds = sorted(set(additives[te]), key=int)
    effects = effect_targets(X_pair, y, additives, tr)
    pred_eff = effect_ridge_predict(feat, effects, train_adds,
                                    test_adds, alpha)
    if hurdle:
        inhib = {a: 1.0 if effects[a] < -8.0 else 0.0
                 for a in train_adds}
        p_inhib = effect_ridge_predict(feat, inhib, train_adds,
                                       test_adds, alpha)
        inhib_vals = [effects[a] for a in train_adds if effects[a] < -8.0]
        mean_inhib = float(np.mean(inhib_vals)) if inhib_vals else -8.0
        for a in test_adds:
            p = min(max(p_inhib[a], 0.0), 1.0)
            pred_eff[a] = p * mean_inhib + (1.0 - p) * pred_eff[a]
    corr = np.array([pred_eff[a] for a in additives[te]])
    return np.clip(base_te + weight * corr, 0.0, 100.0), pred_eff


def select_residual_params(X_pair, y, additives, feat, tr, hurdle=False):
    """Inner LOAO inside tr only. Returns (alpha, weight, inner_r2).

    Base predictions and per-fold effects are cached once, then every
    alpha and weight combination is scored from the cache.
    """
    train_adds = sorted(set(additives[tr]), key=int)
    pos = {idx: i for i, idx in enumerate(tr)}
    folds = []
    for a in train_adds:
        inner_te = tr[additives[tr] == a]
        inner_tr = tr[additives[tr] != a]
        base_te, _ = ridge_fit_pred(X_pair, y, inner_tr, inner_te, 10.0)
        effects = effect_targets(X_pair, y, additives, inner_tr)
        folds.append((a, inner_te, base_te, effects,
                      sorted(set(additives[inner_tr]), key=int)))
    best = None
    for alpha in (1.0, 10.0, 100.0, 1000.0):
        corr_by_fold = []
        for a, inner_te, base_te, effects, inner_adds in folds:
            pred_eff = effect_ridge_predict(feat, effects, inner_adds,
                                            [a], alpha)
            if hurdle:
                inhib = {x: 1.0 if effects[x] < -8.0 else 0.0
                         for x in inner_adds}
                p_inhib = effect_ridge_predict(feat, inhib, inner_adds,
                                               [a], alpha)
                vals = [effects[x] for x in inner_adds
                        if effects[x] < -8.0]
                mean_inhib = float(np.mean(vals)) if vals else -8.0
                p = min(max(p_inhib[a], 0.0), 1.0)
                pred_eff[a] = p * mean_inhib + (1.0 - p) * pred_eff[a]
            corr_by_fold.append(pred_eff[a])
        for weight in (0.25, 0.5, 0.75, 1.0):
            preds = np.full(len(tr), np.nan)
            for (a, inner_te, base_te, effects, inner_adds), corr \
                    in zip(folds, corr_by_fold):
                p = np.clip(base_te + weight * corr, 0.0, 100.0)
                for idx, val in zip(inner_te, p):
                    preds[pos[idx]] = val
            r2 = metrics(y[tr], preds)["r2"]
            if best is None or r2 > best[2]:
                best = (alpha, weight, r2)
    return best


def main():
    t0 = time.time()
    rows = load_rows()
    y = np.array([float(r["yield"]) for r in rows])
    additives = np.array([r["additive_number"] for r in rows])
    keys = ["aryl_halide_number", "ligand", "base", "additive_number"]
    X_main, cats, offsets = onehot(rows, keys)
    X_pair = pairwise(X_main, cats, offsets, keys)
    smiles = component_smiles()
    comp_feat = xtb_descriptors(smiles)

    def block(key):
        M = np.array([comp_feat[(key, str(r[key]))] for r in rows])
        sd = M.std(axis=0)
        sd[sd == 0] = 1.0
        return M / sd

    X_pair_xtb_add = np.hstack([X_pair, block("additive_number")])
    X_pair_xtb_all = np.hstack([X_pair] + [block(k) for k in keys])
    add_feat = {a: comp_feat[("additive_number", a)]
                for a in sorted(set(additives), key=int)}
    print("shapes", X_pair.shape, X_pair_xtb_add.shape,
          X_pair_xtb_all.shape, flush=True)

    results = {
        "data": "REAL Buchwald-Hartwig, 3,955 rows, round 2 rebuild",
        "quantum_note": "GFN2-xTB via tblite, semi-empirical, not DFT. "
                        "RDKit ETKDG/MMFF geometries, seed fixed.",
        "criterion_fixed_round3": "Beat pairwise R2 0.5624 on "
                                  "published split AND improve median "
                                  "sampled-combination R2 over 0.6459.",
        "published_model_r2": 0.576,
        "additive_xtb_features": {
            a: [round(float(v), 6) for v in add_feat[a]]
            for a in add_feat},
    }

    def run_models(tr, te, select=True):
        out = {}
        preds = {}
        preds["pairwise_ridge_a10"], _ = ridge_fit_pred(
            X_pair, y, tr, te, 10.0)
        preds["pairwise_plus_xtb_additive"], _ = ridge_fit_pred(
            X_pair_xtb_add, y, tr, te, 10.0)
        preds["pairwise_plus_xtb_all_components"], _ = ridge_fit_pred(
            X_pair_xtb_all, y, tr, te, 10.0)
        if select:
            alpha, weight, inner_r2 = select_residual_params(
                X_pair, y, additives, add_feat, tr)
            out["residual_selected"] = {
                "alpha": alpha, "weight": weight,
                "inner_loao_r2": inner_r2}
            preds["residual_effect_xtb"], eff = residual_predict(
                X_pair, y, additives, add_feat, tr, te, alpha, weight)
            out["residual_predicted_effects"] = {
                a: round(v, 3) for a, v in eff.items()}
            alpha_h, weight_h, inner_h = select_residual_params(
                X_pair, y, additives, add_feat, tr, hurdle=True)
            out["hurdle_selected"] = {
                "alpha": alpha_h, "weight": weight_h,
                "inner_loao_r2": inner_h}
            preds["residual_hurdle_xtb"], eff_h = residual_predict(
                X_pair, y, additives, add_feat, tr, te, alpha_h,
                weight_h, hurdle=True)
            out["hurdle_predicted_effects"] = {
                a: round(v, 3) for a, v in eff_h.items()}
        preds["ensemble_pairwise_xtb_all"] = np.clip(
            0.5 * preds["pairwise_ridge_a10"]
            + 0.5 * preds["pairwise_plus_xtb_all_components"], 0, 100)
        for name, p in preds.items():
            out[name] = metrics(y[te], p)
        return out, preds

    te = np.where(np.isin(additives, list(PUBLISHED_HOLDOUT)))[0]
    tr = np.where(~np.isin(additives, list(PUBLISHED_HOLDOUT)))[0]
    split, preds = run_models(tr, te)
    split["n_train"] = int(len(tr))
    split["n_test"] = int(len(te))
    for name in ("pairwise_ridge_a10", "pairwise_plus_xtb_all_components",
                 "residual_effect_xtb", "residual_hurdle_xtb"):
        split[name + "_per_additive"] = {
            a: metrics(y[te][additives[te] == a],
                       preds[name][additives[te] == a])
            for a in sorted(PUBLISHED_HOLDOUT, key=int)}
    results["leave_three_out_published_split"] = split
    save(results)
    print("published", json.dumps(split, indent=1), flush=True)

    # LOAO pooled. Residual params selected inside each training set.
    model_names = ["pairwise_ridge_a10", "pairwise_plus_xtb_additive",
                   "pairwise_plus_xtb_all_components",
                   "residual_effect_xtb", "residual_hurdle_xtb",
                   "ensemble_pairwise_xtb_all"]
    oof = {m: np.full(len(rows), np.nan) for m in model_names}
    for a in sorted(set(additives), key=int):
        te_a = np.where(additives == a)[0]
        tr_a = np.where(additives != a)[0]
        _, p = run_models(tr_a, te_a)
        for m in model_names:
            oof[m][te_a] = p[m]
        print("loao", a, round(time.time() - t0), flush=True)
    results["leave_one_additive_out_pooled"] = {
        m: metrics(y, oof[m]) for m in model_names}
    save(results)
    print("LOAO", results["leave_one_additive_out_pooled"], flush=True)

    # Same 200 seeded combinations as rounds 3 and 4.
    rng = np.random.default_rng(SEED)
    all_combos = list(itertools.combinations(
        sorted(set(additives), key=int), 3))
    chosen = [tuple(sorted(PUBLISHED_HOLDOUT, key=int))]
    chosen += [all_combos[i] for i in
               rng.choice(len(all_combos), size=199, replace=False)]
    combo_r2 = {m: [] for m in model_names}
    for i, combo in enumerate(chosen):
        te_c = np.where(np.isin(additives, list(combo)))[0]
        tr_c = np.where(~np.isin(additives, list(combo)))[0]
        _, p = run_models(tr_c, te_c)
        for m in model_names:
            combo_r2[m].append(metrics(y[te_c], p[m])["r2"])
        if i % 20 == 0:
            print("combo", i, round(time.time() - t0), flush=True)
            results["combos_progress"] = i
            save(results)
    dist = {}
    for name, vals in combo_r2.items():
        r2 = np.array(vals)
        dist[name] = {
            "n_combinations": int(len(r2)),
            "r2_mean": round(float(r2.mean()), 4),
            "r2_median": round(float(np.median(r2)), 4),
            "r2_p10": round(float(np.quantile(r2, 0.10)), 4),
            "r2_min": round(float(r2.min()), 4),
            "frac_r2_above_published_0.576":
                round(float((r2 > 0.576).mean()), 4),
        }
    base = np.array(combo_r2["pairwise_ridge_a10"])
    for name in combo_r2:
        if name == "pairwise_ridge_a10":
            continue
        diff = np.array(combo_r2[name]) - base
        dist[name + "_minus_pairwise"] = {
            "mean": round(float(diff.mean()), 4),
            "median": round(float(np.median(diff)), 4),
            "frac_improved": round(float((diff > 0).mean()), 4),
        }
    results["leave_three_out_sampled_combinations"] = dist
    results.pop("combos_progress", None)
    results["runtime_seconds"] = round(time.time() - t0)
    results["ai_declaration"] = (
        "Directed by Muhammad Haseem Ajaz. AI assistance from Muse "
        "(Meta AI) was used for literature search, code and computation. "
        "Errors are ours.")
    save(results)
    print("combos", json.dumps(dist, indent=1), flush=True)
    print("done", results["runtime_seconds"], flush=True)


if __name__ == "__main__":
    main()
