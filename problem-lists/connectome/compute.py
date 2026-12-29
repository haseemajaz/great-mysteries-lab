#!/usr/bin/env python3
"""Exact scaling arithmetic from labelled published inputs. AI declared.
No human genetic data. Synthetic labels only for inputs. Decimal units.
"""
import json
from fractions import Fraction
from pathlib import Path

# Labelled inputs, each traceable to REPORT.md sources. Approx flags kept.
worm_n, worm_syn = 302, 6393          # somatic chemical synapses, updated diagram
fly_n, fly_syn = 139255, 54500000      # synapses approx 54.5 million
microns_cells, microns_syn, microns_pb = 200000, 523000000, Fraction(16, 10)
microns_fraction_mouse = Fraction(2, 1000)  # about 0.2 percent, approx
mouse_n = 70000000                     # approx whole mouse brain neurons
h01_cells, h01_syn, h01_pb = 57000, 150000000, Fraction(14, 10)
human_n, human_syn = 86000000000, 100000000000000  # synapses order estimate
human_mm3 = 1200000                    # approx
fly_proof_person_years = 33            # approx reported proofreading effort

def frac_str(f):
    return f"{f.numerator}/{f.denominator}"

r = {
  "ai_declared": True, "solved": 0, "claims": 0, "cost_usd": 0,
  "human_genetic_data_used": False,
  "inputs": {
    "worm_neurons": worm_n, "worm_chemical_synapses_somatic": worm_syn,
    "fly_neurons": fly_n, "fly_synapses_approx": fly_syn,
    "microns_cells_lower_bound": microns_cells, "microns_synapses_approx": microns_syn,
    "microns_petabytes_decimal": float(microns_pb),
    "microns_fraction_of_mouse_brain_approx": float(microns_fraction_mouse),
    "mouse_neurons_approx": mouse_n,
    "h01_cells_approx": h01_cells, "h01_synapses_approx": h01_syn,
    "h01_petabytes_per_mm3_decimal": float(h01_pb),
    "human_neurons_approx": human_n, "human_synapses_order_estimate": human_syn,
    "human_brain_mm3_approx": human_mm3,
    "fly_proofreading_person_years_approx": fly_proof_person_years,
  },
  "exact_arithmetic": {},
}
e = r["exact_arithmetic"]
e["synapses_per_neuron"] = {
  "worm": {"fraction": frac_str(Fraction(worm_syn, worm_n)), "decimal": worm_syn/worm_n},
  "fly": {"fraction": frac_str(Fraction(fly_syn, fly_n)), "decimal": fly_syn/fly_n},
  "microns_per_cell_not_per_neuron": {"fraction": frac_str(Fraction(microns_syn, microns_cells)), "decimal": microns_syn/microns_cells},
  "h01_per_cell_not_per_neuron": {"fraction": frac_str(Fraction(h01_syn, h01_cells)), "decimal": h01_syn/h01_cells},
  "human_order_estimate": {"fraction": frac_str(Fraction(human_syn, human_n)), "decimal": human_syn/human_n},
}
e["neuron_count_ratios"] = {
  "fly_over_worm": {"fraction": frac_str(Fraction(fly_n, worm_n)), "decimal": fly_n/worm_n},
  "mouse_over_fly": {"fraction": frac_str(Fraction(mouse_n, fly_n)), "decimal": mouse_n/fly_n},
  "human_over_mouse": {"fraction": frac_str(Fraction(human_n, mouse_n)), "decimal": human_n/mouse_n},
  "human_over_fly": {"fraction": frac_str(Fraction(human_n, fly_n)), "decimal": human_n/fly_n},
  "human_over_worm": {"fraction": frac_str(Fraction(human_n, worm_n)), "decimal": human_n/worm_n},
}
# Naive volume scaling, decimal PB to EB to ZB: 1000 PB = 1 EB, 1000 EB = 1 ZB
human_pb = h01_pb * human_mm3
e["naive_human_em_data_from_h01"] = {
  "petabytes": float(human_pb), "exabytes": float(human_pb/1000),
  "zettabytes": float(human_pb/1000000),
  "formula": "1.4 PB per mm3 times 1200000 mm3",
}
mouse_pb = microns_pb / microns_fraction_mouse
e["naive_mouse_em_data_from_microns"] = {
  "petabytes": float(mouse_pb), "exabytes": float(mouse_pb/1000),
  "formula": "1.6 PB divided by 0.002",
}
# Linear proofreading scaling. Conversion assumes 2000 work hours per person-year, labelled.
minutes_per_fly_neuron = Fraction(fly_proof_person_years * 2000 * 60, fly_n)
e["linear_proofreading_scaling"] = {
  "minutes_per_fly_neuron": {"fraction": frac_str(minutes_per_fly_neuron), "decimal": float(minutes_per_fly_neuron)},
  "mouse_person_years_at_fly_rate": float(Fraction(fly_proof_person_years * mouse_n, fly_n)),
  "human_person_years_at_fly_rate": float(Fraction(fly_proof_person_years * human_n, fly_n)),
  "work_hours_per_person_year_assumption": 2000, "note": "Linear extrapolation only. Automation, better segmentation, or lower proofreading standard breaks it. That break is the point to test.",
}
# Storage for a bare synapse list: assume 16 bytes per synapse, labelled assumption
for name, syn in [("fly", fly_syn), ("human_order", human_syn)]:
    b = syn * 16
    e.setdefault("bare_synapse_list_16_bytes_each_assumption", {})[name] = {
        "bytes": b, "terabytes_decimal": b/10**12, "petabytes_decimal": b/10**15}
# Checkable identity: ratios multiply back
assert Fraction(fly_n, worm_n) * Fraction(mouse_n, fly_n) * Fraction(human_n, mouse_n) == Fraction(human_n, worm_n)
e["identity_check"] = "fly/worm times mouse/fly times human/mouse equals human/worm, exact in rationals: PASS"

out = Path(__file__).with_name("results.json")
out.write_text(json.dumps(r, indent=2) + "\n")
print(json.dumps(r, indent=2))
