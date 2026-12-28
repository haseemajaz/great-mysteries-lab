#!/usr/bin/env python3
"""In silico DNA data storage simulation. AI declared.

No wet lab work. No synthesis instructions. This is only an abstract
encoding, corruption and decoding simulation over the alphabet A, C, G, T.

Design (layered, deliberately simple and auditable):
  payload bytes
    -> groups of K=8 data blocks of 16 bytes
    -> N=10 coded blocks per group (Vandermonde matrix over GF(256),
       any K of N coded blocks recover the group: erasure correction
       for strand dropout and for strands rejected after indels)
    -> each coded block gets a 2 byte header (group, row) and a
       CRC-16, total 20 bytes
    -> Hamming(7,4) on every nibble (corrects 1 bit error per nibble),
       bits of the two nibbles of each byte interleaved so one substituted
       base (2 bits) puts at most 1 bit error in each codeword
    -> bitstream mapped 2 bits per base, A=00 C=01 G=10 T=11
       (140 bases per strand)

Corruption per trial, per strand:
  dropout with probability d (whole strand lost)
  per base: deletion with prob i/2, insertion of a random base with
  prob i/2, substitution to a different base with prob s
Decoding:
  strand length != 140  -> reject as erasure (indel detected, not repaired)
  Hamming decode, then CRC-16 check -> reject as erasure if CRC fails
  per group, if at least K strands survive, solve the GF(256) linear
  system; exact recovery means the full payload hash matches.
"""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

K, N, BLOCK = 8, 10, 16
HEADER, CRC_LEN = 2, 2
STRAND_BYTES = HEADER + BLOCK + CRC_LEN          # 20
STRAND_BASES = STRAND_BYTES * 2 * 7 // 2         # 40 nibbles * 7 bits / 2 = 140
BASES = "ACGT"
PAYLOAD_LEN = 512
TRIALS = 300
SEED = 20261229

# ---- GF(256), primitive polynomial x^8 + x^4 + x^3 + x^2 + 1 (0x11d) ----
EXP = [0] * 512
LOG = [0] * 256
_x = 1
for _i in range(255):
    EXP[_i] = _x
    LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def gf_mul(a, b):
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def gf_inv(a):
    return EXP[255 - LOG[a]]


# Vandermonde encoding matrix: row r has entries (r+1)^c, c = 0..K-1.
# Distinct evaluation points make any K rows invertible over GF(256).
ENC = []
for r in range(N):
    row, val = [], 1
    for _c in range(K):
        row.append(val)
        val = gf_mul(val, r + 1)
    ENC.append(row)

MUL_TABLE = [bytes(gf_mul(c, v) for v in range(256)) for c in range(256)]
_INV_CACHE = {}


def decode_group(row_idx, blocks):
    """Recover K data blocks from K coded blocks, caching matrix inverses."""
    inv = _INV_CACHE.get(row_idx)
    if inv is None:
        ident = [bytes(1 if i == j else 0 for i in range(K)) + bytes(BLOCK - K)
                 for j in range(K)]
        # Solve ENC_sub * X = I column by column via gf_solve on padded blocks:
        # gf_solve treats each block byte column independently, so feeding the
        # identity rows as blocks yields the inverse rows in the first K bytes.
        solved = gf_solve([ENC[r] for r in row_idx], ident)
        inv = [list(solved[j][:K]) for j in range(K)]
        _INV_CACHE[row_idx] = inv
    out = []
    for j in range(K):
        acc = 0
        for i in range(K):
            c = inv[j][i]
            if c:
                acc ^= int.from_bytes(blocks[i].translate(MUL_TABLE[c]), "big")
        out.append(acc.to_bytes(BLOCK, "big"))
    return out


def gf_solve(rows, blocks):
    """rows: K encoding rows, blocks: K coded blocks. Return K data blocks."""
    a = [list(rows[i]) + list(blocks[i]) for i in range(K)]
    for col in range(K):
        piv = next(i for i in range(col, K) if a[i][col] != 0)
        a[col], a[piv] = a[piv], a[col]
        inv = gf_inv(a[col][col])
        a[col] = [gf_mul(v, inv) for v in a[col]]
        for i in range(K):
            if i != col and a[i][col] != 0:
                f = a[i][col]
                a[i] = [v ^ gf_mul(f, w) for v, w in zip(a[i], a[col])]
    return [bytes(a[i][K:K + BLOCK]) for i in range(K)]


# ---- CRC-16/CCITT ----
def _crc_table():
    table = []
    for byte in range(256):
        crc = byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
        table.append(crc)
    return table


_CRC_TABLE = _crc_table()


def crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc = ((crc << 8) & 0xFFFF) ^ _CRC_TABLE[((crc >> 8) ^ byte) & 0xFF]
    return crc


# ---- Hamming(7,4): data bits d1..d4, parity p1=d1^d2^d4, p2=d1^d3^d4, p3=d2^d3^d4
def hamming_encode(nibble):
    d = [(nibble >> 3) & 1, (nibble >> 2) & 1, (nibble >> 1) & 1, nibble & 1]
    p = [d[0] ^ d[1] ^ d[3], d[0] ^ d[2] ^ d[3], d[1] ^ d[2] ^ d[3]]
    return d + p


def hamming_decode(bits):
    d, p = bits[:4], bits[4:]
    syn = [d[0] ^ d[1] ^ d[3] ^ p[0],
           d[0] ^ d[2] ^ d[3] ^ p[1],
           d[1] ^ d[2] ^ d[3] ^ p[2]]
    # syndrome -> position of single bit error (0..6), or None
    table = {(1, 1, 0): 0, (1, 0, 1): 1, (0, 1, 1): 2, (1, 1, 1): 3,
             (1, 0, 0): 4, (0, 1, 0): 5, (0, 0, 1): 6}
    pos = table.get(tuple(syn))
    if pos is not None:
        bits = list(bits)
        bits[pos] ^= 1
        d = bits[:4]
    return (d[0] << 3) | (d[1] << 2) | (d[2] << 1) | d[3]


def bytes_to_strand(data):
    out = []
    for byte in data:
        a = hamming_encode(byte >> 4)
        b = hamming_encode(byte & 0xF)
        bits = [bit for pair in zip(a, b) for bit in pair]  # interleaved
        out += [BASES[(bits[i] << 1) | bits[i + 1]] for i in range(0, 14, 2)]
    return "".join(out)


_BASE_VAL = {b: i for i, b in enumerate(BASES)}
def _chunk_table():
    # 14 interleaved bits (7 bases) -> 1 byte, Hamming decoding both nibbles.
    table = []
    for v in range(16384):
        bits = [(v >> (13 - i)) & 1 for i in range(14)]
        table.append((hamming_decode(bits[0::2]) << 4) | hamming_decode(bits[1::2]))
    return table


_CHUNK_TABLE = _chunk_table()


def strand_to_bytes(strand):
    if len(strand) != STRAND_BASES:
        return None
    # 140 bases = 280 bits = 40 Hamming codewords of 7 bits.
    acc = 0
    for b in strand:
        v = _BASE_VAL.get(b)
        if v is None:
            return None
        acc = (acc << 2) | v
    out = bytearray()
    for i in range(STRAND_BYTES):
        out.append(_CHUNK_TABLE[(acc >> (280 - 14 * i - 14)) & 0x3FFF])
    return bytes(out)


def encode(payload):
    """Return list of (group, row, strand string)."""
    groups = len(payload) // (K * BLOCK)
    strands = []
    for g in range(groups):
        data_blocks = [payload[g * K * BLOCK + j * BLOCK:
                               g * K * BLOCK + (j + 1) * BLOCK] for j in range(K)]
        for r in range(N):
            acc = 0
            for j in range(K):
                acc ^= int.from_bytes(
                    data_blocks[j].translate(MUL_TABLE[ENC[r][j]]), "big")
            coded = acc.to_bytes(BLOCK, "big")
            body = bytes([g, r]) + coded
            full = body + crc16(body).to_bytes(2, "big")
            strands.append((g, r, bytes_to_strand(full)))
    return strands


def decode(strands, groups):
    """strands: list of strings (possibly corrupted, dropouts already removed).
    Return recovered payload bytes, or None."""
    by_group = {}
    for s in strands:
        raw = strand_to_bytes(s)
        if raw is None:
            continue
        body, crc = raw[:-2], int.from_bytes(raw[-2:], "big")
        if crc16(body) != crc:
            continue
        g, r = body[0], body[1]
        if g >= groups or r >= N or (g, r) in by_group:
            continue
        by_group[(g, r)] = body[2:]
    out = bytearray()
    for g in range(groups):
        rows = [(r, by_group[(g, r)]) for r in range(N) if (g, r) in by_group]
        if len(rows) < K:
            return None
        rows = rows[:K]
        for block in decode_group(tuple(r for r, _ in rows), [b for _, b in rows]):
            out += block
    return bytes(out)


def corrupt(strand, sub, indel, rng):
    out = []
    for b in strand:
        u = rng.random()
        if u < indel / 2:
            continue                                   # deletion
        if u < indel:
            out.append(rng.choice(BASES))              # insertion before b
            out.append(b)
        elif u < indel + sub:
            out.append(BASES[(_BASE_VAL[b] + 1 + rng.randrange(3)) % 4])
        else:
            out.append(b)
    return "".join(out)


def main():
    rng_payload = random.Random(SEED)
    payload = bytes(rng_payload.randrange(256) for _ in range(PAYLOAD_LEN))
    groups = PAYLOAD_LEN // (K * BLOCK)
    strands = encode(payload)
    total_bases = len(strands) * STRAND_BASES
    all_bases = "".join(s for _, _, s in strands)
    gc = sum(1 for b in all_bases if b in "GC") / len(all_bases)
    max_run, run = 1, 1
    for a, b in zip(all_bases, all_bases[1:]):
        run = run + 1 if a == b else 1
        max_run = max(max_run, run)

    # sanity: clean round trip must be exact
    clean = decode([s for _, _, s in strands], groups)
    assert clean == payload, "clean round trip failed"

    # (label, substitution per base, indel per base, strand dropout)
    levels = [
        ("clean",        0.0,   0.0,    0.0),
        ("very low",     0.001, 0.0005, 0.01),
        ("low",          0.005, 0.0025, 0.05),
        ("moderate",     0.01,  0.005,  0.10),
        ("high",         0.02,  0.01,   0.20),
        ("very high",    0.05,  0.025,  0.30),
        ("extreme",      0.10,  0.05,   0.40),
    ]
    sweep = []
    for idx, (label, sub, indel, drop) in enumerate(levels):
        rng = random.Random(SEED + 1000 * idx)
        exact = 0
        survived = 0
        for _ in range(TRIALS):
            received = []
            for _, _, s in strands:
                if rng.random() < drop:
                    continue
                received.append(corrupt(s, sub, indel, rng))
            survived += len(received)
            if decode(received, groups) == payload:
                exact += 1
        sweep.append({
            "level": label,
            "substitution_per_base": sub,
            "indel_per_base": indel,
            "strand_dropout": drop,
            "trials": TRIALS,
            "exact_recovery_rate": round(exact / TRIALS, 4),
            "mean_strands_received": round(survived / TRIALS, 2),
        })
        print(sweep[-1])

    ablation = []
    for idx, (label, sub, indel, drop) in enumerate([
            ("substitution only", 0.01, 0.0, 0.0),
            ("indel only", 0.0, 0.005, 0.0),
            ("dropout only", 0.0, 0.0, 0.10),
            ("combined moderate", 0.01, 0.005, 0.10)]):
        rng = random.Random(SEED + 50000 + 1000 * idx)
        exact = 0
        for _ in range(TRIALS):
            received = [corrupt(s, sub, indel, rng)
                        for _, _, s in strands if rng.random() >= drop]
            if decode(received, groups) == payload:
                exact += 1
        ablation.append({"condition": label, "substitution_per_base": sub,
                         "indel_per_base": indel, "strand_dropout": drop,
                         "trials": TRIALS,
                         "exact_recovery_rate": round(exact / TRIALS, 4)})
        print(ablation[-1])

    results = {
        "lane": "Great Mysteries Lab lane 8, DNA storage, in silico only",
        "ai_declared": True,
        "wet_lab": False,
        "solved": 0,
        "claims": 0,
        "earnings_usd": 0,
        "payload_bytes": PAYLOAD_LEN,
        "payload_sha256": hashlib.sha256(payload).hexdigest(),
        "code": {
            "outer": "Vandermonde erasure code over GF(256), K=8 of N=10 blocks per group, block 16 bytes",
            "inner": "Hamming(7,4) per nibble plus CRC-16 per strand, indel strands rejected by length",
            "mapping": "2 bits per base, A=00 C=01 G=10 T=11",
            "strands": len(strands),
            "bases_per_strand": STRAND_BASES,
            "total_bases": total_bases,
        },
        "density": {
            "theoretical_max_bits_per_base": 2.0,
            "raw_mapping_bits_per_base": 2.0,
            "effective_payload_bits_per_base": round(PAYLOAD_LEN * 8 / total_bases, 4),
            "fraction_of_theoretical_max": round(PAYLOAD_LEN * 8 / total_bases / 2.0, 4),
            "gc_fraction": round(gc, 4),
            "max_homopolymer_run_in_encoded_pool": max_run,
            "note": "No GC or homopolymer constraint was enforced. Enforcing one would lower density further below the 2 bits per base ceiling.",
        },
        "clean_round_trip_exact": True,
        "sweep": sweep,
        "ablation_at_moderate_level": ablation,
        "seed": SEED,
        "trials_per_level": TRIALS,
    }
    out = Path(__file__).with_name("results.json")
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results["density"], indent=2))
    print("wrote", out)


if __name__ == "__main__":
    main()
