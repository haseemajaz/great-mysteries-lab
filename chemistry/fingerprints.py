"""Morgan-style fingerprints and descriptors without RDKit.

AI assistance declared: code drafted with Muse (Meta AI), directed by
Muhammad Haseem Ajaz, 2026-12-26. Public data, prediction only.

RDKit is not installed in this environment (checked 2026-12-26), so this
module parses SMILES into a molecular graph and builds ECFP-like
circular fingerprints: atom invariants hashed, then two rounds of
neighbourhood aggregation, folded into a fixed bit vector. It is an
approximation of Morgan fingerprints, not RDKit output, and is labelled
as such wherever used. Descriptors are simple graph counts.
"""
import hashlib
import math
import re

ATOMIC_NUMBER = {
    "H": 1, "B": 5, "C": 6, "N": 7, "O": 8, "F": 9, "Si": 14, "P": 15,
    "S": 16, "Cl": 17, "Br": 35, "I": 53,
}
ATOMIC_MASS = {
    "H": 1.008, "B": 10.81, "C": 12.011, "N": 14.007, "O": 15.999,
    "F": 18.998, "Si": 28.085, "P": 30.974, "S": 32.06, "Cl": 35.45,
    "Br": 79.904, "I": 126.90,
}
ORGANIC = {"B", "C", "N", "O", "P", "S", "F", "Cl", "Br", "I"}
BOND_ORDER = {"-": 1, "=": 2, "#": 3, ":": 1.5, "~": 1, "/": 1, "\\": 1}


def parse_smiles(smiles):
    """Return (atoms, adjacency). atoms: list of dicts with element,
    aromatic flag, charge, explicit H count. adjacency: dict of dicts
    neighbour -> bond order. Handles branches, ring closures, bracket
    atoms and bond symbols found in the Buchwald-Hartwig component
    SMILES. Stereochemistry markers are ignored."""
    atoms = []
    adj = []
    stack = []
    ring_open = {}
    current = None
    pending_bond = None
    i = 0
    s = smiles.strip()
    while i < len(s):
        ch = s[i]
        if ch == "(":
            stack.append(current)
            i += 1
            continue
        if ch == ")":
            current = stack.pop()
            pending_bond = None
            i += 1
            continue
        if ch == ".":
            current = None
            pending_bond = None
            i += 1
            continue
        if ch in BOND_ORDER:
            pending_bond = BOND_ORDER[ch]
            i += 1
            continue
        if ch.isdigit() or ch == "%":
            if ch == "%":
                label = s[i + 1:i + 3]
                i += 3
            else:
                label = ch
                i += 1
            if label in ring_open:
                other, bond = ring_open.pop(label)
                order = pending_bond or bond or 1
                adj[current][other] = order
                adj[other][current] = order
            else:
                ring_open[label] = (current, pending_bond)
            pending_bond = None
            continue
        # Atom token.
        aromatic = False
        charge = 0
        h_count = None
        if ch == "[":
            end = s.index("]", i)
            inside = s[i + 1:end]
            inside = re.sub(r"^\d+", "", inside)  # isotope
            m = re.match(r"([A-Z][a-z]?|[a-z])", inside)
            token = m.group(1)
            rest = inside[m.end():]
            if token.islower():
                aromatic = True
                element = token.upper()
            else:
                element = token
            hm = re.search(r"H(\d?)", rest)
            if hm:
                h_count = int(hm.group(1)) if hm.group(1) else 1
            cm = re.search(r"([+-])(\d?)", rest)
            if cm:
                charge = (1 if cm.group(1) == "+" else -1) * (
                    int(cm.group(2)) if cm.group(2) else 1)
            i = end + 1
        elif s[i:i + 2] in ("Cl", "Br", "Si"):
            element = s[i:i + 2]
            i += 2
        elif ch.islower():
            aromatic = True
            element = ch.upper()
            i += 1
        elif ch.isupper():
            element = ch
            i += 1
        else:
            raise ValueError(f"unparsed SMILES character {ch!r} in {smiles!r}")
        idx = len(atoms)
        atoms.append({"element": element, "aromatic": aromatic,
                      "charge": charge, "h_count": h_count})
        adj.append({})
        if current is not None:
            order = pending_bond
            if order is None:
                order = 1.5 if (aromatic and atoms[current]["aromatic"]) else 1
            adj[current][idx] = order
            adj[idx][current] = order
        current = idx
        pending_bond = None
    if ring_open:
        raise ValueError(f"unclosed ring in {smiles!r}")
    return atoms, adj


def _hash_int(text):
    return int(hashlib.md5(text.encode()).hexdigest()[:12], 16)


def morgan_fingerprint(smiles, radius=2, n_bits=256):
    """ECFP-like circular fingerprint as a binary list of length n_bits."""
    atoms, adj = parse_smiles(smiles)
    invariants = []
    for idx, a in enumerate(atoms):
        degree = len(adj[idx])
        bond_sum = sum(adj[idx].values())
        invariants.append(_hash_int(
            f"{ATOMIC_NUMBER.get(a['element'], 0)}|{degree}|{bond_sum}|"
            f"{int(a['aromatic'])}|{a['charge']}"))
    bits = [0] * n_bits
    current = invariants
    for r in range(radius + 1):
        for inv in current:
            bits[inv % n_bits] = 1
        nxt = []
        for idx in range(len(atoms)):
            neigh = sorted(
                f"{adj[idx][j]}:{current[j]}" for j in adj[idx])
            nxt.append(_hash_int(f"{r}|{current[idx]}|" + ",".join(neigh)))
        current = nxt
    return bits


def descriptors(smiles):
    """Simple graph descriptors, fixed order. Approximate by design."""
    atoms, adj = parse_smiles(smiles)
    n = len(atoms)
    counts = {}
    for a in atoms:
        counts[a["element"]] = counts.get(a["element"], 0) + 1
    edges = sum(len(adj[i]) for i in range(n)) // 2
    # Connected components for ring count.
    seen = set()
    components = 0
    for start in range(n):
        if start in seen:
            continue
        components += 1
        queue = [start]
        while queue:
            u = queue.pop()
            if u in seen:
                continue
            seen.add(u)
            queue.extend(adj[u])
    rings = edges - n + components
    aromatic = sum(1 for a in atoms if a["aromatic"])
    # Ring bonds approximated by bonds in cycles via spanning tree excess;
    # rotatable: single non-aromatic bonds between heavy atoms with both
    # ends degree above 1. Crude, stated as approximate.
    rotatable = 0
    for i in range(n):
        for j, order in adj[i].items():
            if j > i and order == 1 and len(adj[i]) > 1 and len(adj[j]) > 1 \
                    and not atoms[i]["aromatic"] and not atoms[j]["aromatic"]:
                rotatable += 1
    hba = sum(1 for a in atoms if a["element"] in ("N", "O"))
    hbd = 0
    for idx, a in enumerate(atoms):
        if a["element"] in ("N", "O") and a["h_count"]:
            hbd += 1
    mw = sum(ATOMIC_MASS.get(a["element"], 0) for a in atoms)
    halogens = sum(counts.get(e, 0) for e in ("F", "Cl", "Br", "I"))
    hetero = n - counts.get("C", 0)
    return [
        float(n), mw, float(rings), float(aromatic), float(rotatable),
        float(hba), float(hbd), float(halogens), float(hetero),
        float(counts.get("C", 0)), float(counts.get("N", 0)),
        float(counts.get("O", 0)), float(counts.get("S", 0)),
        float(counts.get("P", 0)),
        aromatic / max(n, 1), hetero / max(n, 1),
        math.log1p(mw),
    ]


DESCRIPTOR_NAMES = [
    "heavy_atoms", "mw_heavy_atoms_only", "rings", "aromatic_atoms", "rotatable_approx",
    "hba_approx", "hbd_approx", "halogens", "hetero_atoms", "n_C", "n_N",
    "n_O", "n_S", "n_P", "aromatic_frac", "hetero_frac", "log_mw",
]
