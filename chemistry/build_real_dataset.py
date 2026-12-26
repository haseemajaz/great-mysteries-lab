"""Rebuild the Buchwald-Hartwig dataset from primary plate files.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26.

Source: doylelab/rxnpredict on GitHub, commit
57e15fdb7f7483c6bf3a601df69f6ac9e5af6965, MIT licence, fetched file by
file through the GitHub connector on 2026-12-26. The processed
data_table.csv in that repo is 1,246,868 bytes, too large for the
connector display, so this script rebuilds the same table from the
12 yield_data plate files plus layout and smiles lists, following the
logic of the repo build_table.py: yield is product_scaled, location
maps to plate row and column, layout tables give ligand, additive,
base and aryl halide per well.

Output: buchwald_hartwig_real.csv with one row per well, plus a
filtered benchmark file excluding controls (no additive or no aryl
halide) and additive 7, matching the published 3,955 reaction set.
"""
import csv
import json
import os

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "real_data")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def location_to_row_col(location, block, plate):
    if plate == 3:
        row_letter, col = location.split(":")
    else:
        col, row_letter = location.split(":")
    col = int(col)
    row = ord(row_letter) - 64
    if block == 2:
        col += 24
    elif block == 3:
        row += 16
    elif block == 4:
        row += 16
        col += 24
    return row, col


def main():
    rows_layout = {int(r["Row"]): r for r in read_csv(f"{BASE}/layout/Table_S1.csv")}
    cols_layout = {int(r["Column"]): r for r in read_csv(f"{BASE}/layout/Table_S2.csv")}
    additives = {int(r["component"]): r for r in read_csv(f"{BASE}/smiles/additive-list.csv")}
    aryls = {int(r["component"]): r for r in read_csv(f"{BASE}/smiles/aryl_halide-list.csv")}
    bases = {r["name"]: r for r in read_csv(f"{BASE}/smiles/base-list.csv")}
    ligands = {r["name"]: r for r in read_csv(f"{BASE}/smiles/ligand-list.csv")}

    yields = {}
    n_raw = 0
    n_no_location = 0
    for plate in (1, 2, 3):
        for block in (1, 2, 3, 4):
            for r in read_csv(f"{BASE}/yield_data/plate{plate}.{block}.csv"):
                n_raw += 1
                if not (r.get("Location") or "").strip() or ":" not in r["Location"]:
                    n_no_location += 1
                    continue
                row, col = location_to_row_col(r["Location"].strip(), block, plate)
                try:
                    y = float(r["product_scaled"])
                except (TypeError, ValueError):
                    y = None
                yields[(plate, row, col)] = y

    records = []
    for plate in (1, 2, 3):
        for row in range(1, 33):
            rl = rows_layout[row]
            for col in range(1, 49):
                cl = cols_layout[col]
                add_raw = (rl[f"Additive (Plate {plate})"] or "").strip()
                aryl_raw = (cl["Aryl Halide"] or "").strip()
                add_num = int(float(add_raw)) if add_raw else None
                aryl_num = int(float(aryl_raw)) if aryl_raw else None
                rec = {
                    "plate": plate, "row": row, "col": col,
                    "ligand": rl["Ligand"],
                    "ligand_smiles": ligands[rl["Ligand"]]["Ligand_SMILES"],
                    "base": cl["Base"],
                    "base_smiles": bases[cl["Base"]]["Base_SMILES"],
                    "additive_number": add_num if add_num is not None else "",
                    "additive": additives[add_num]["name"] if add_num else "",
                    "additive_smiles": additives[add_num]["Additive_SMILES"] if add_num else "",
                    "aryl_halide_number": aryl_num if aryl_num is not None else "",
                    "aryl_halide": aryls[aryl_num]["name"] if aryl_num else "",
                    "aryl_halide_smiles": aryls[aryl_num]["Aryl_halide_SMILES"] if aryl_num else "",
                    "yield": yields.get((plate, row, col)),
                }
                records.append(rec)

    out_all = os.path.join(os.path.dirname(BASE), "buchwald_hartwig_all_wells.csv")
    fields = list(records[0].keys())
    with open(out_all, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(records)

    bench = [r for r in records
             if r["additive_number"] != "" and r["aryl_halide_number"] != ""
             and r["additive_number"] != 7 and r["yield"] is not None]
    out_bench = os.path.join(os.path.dirname(BASE), "buchwald_hartwig_real.csv")
    with open(out_bench, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["reactants", "reagents", "product", "yield", "group",
                    "ligand", "base", "additive_number", "additive",
                    "aryl_halide_number", "aryl_halide", "plate", "row", "col"])
        for r in bench:
            w.writerow([
                r["aryl_halide_smiles"],
                " ".join([r["ligand_smiles"], r["base_smiles"], r["additive_smiles"]]),
                f"product_aryl{r['aryl_halide_number']}",
                f"{r['yield']:.6f}",
                f"additive_{r['additive_number']}",
                r["ligand"], r["base"], r["additive_number"], r["additive"],
                r["aryl_halide_number"], r["aryl_halide"],
                r["plate"], r["row"], r["col"],
            ])

    ys = [r["yield"] for r in bench]
    summary = {
        "source_repo": "doylelab/rxnpredict",
        "source_commit": "57e15fdb7f7483c6bf3a601df69f6ac9e5af6965",
        "licence": "MIT, see real_data/LICENSE.txt",
        "fetched": "2026-12-26 via GitHub connector, file by file",
        "data_table_csv_bytes_too_large_for_connector": 1246868,
        "raw_plate_rows": n_raw,
        "rows_without_location": n_no_location,
        "all_wells": len(records),
        "benchmark_rows_controls_and_additive7_excluded": len(bench),
        "published_benchmark_rows": 3955,
        "yield_mean": round(sum(ys) / len(ys), 3),
        "yield_min": round(min(ys), 3),
        "yield_max": round(max(ys), 3),
        "additives": sorted(set(r["additive_number"] for r in bench)),
        "aryl_halides": sorted(set(r["aryl_halide_number"] for r in bench)),
        "ligands": sorted(set(r["ligand"] for r in bench)),
        "bases": sorted(set(r["base"] for r in bench)),
    }
    with open(os.path.join(os.path.dirname(BASE), "buchwald_hartwig_provenance.json"),
              "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
