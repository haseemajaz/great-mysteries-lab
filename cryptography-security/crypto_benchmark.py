"""Toy defensive cryptography correctness benchmark.

Two textbook constructions, implemented only to check exact correctness
properties and measure local timing:

1. Schnorr sigma protocol with Fiat-Shamir challenge, in a prime order
   subgroup of a safe prime group. Checks completeness, tamper rejection,
   wrong witness rejection, special soundness extraction, and the honest
   verifier simulator equation.
2. Plain LWE style public key encryption of one bit, in the style of
   Regev encryption with centered binomial noise. Checks decryption
   correctness by Monte Carlo and by exact noise distribution convolution.

This is not production cryptography. Parameters are toy sized, the seeded
random generator is for reproducibility only, there is no side channel
protection, no CCA transform, no compression, and no security claim of
any kind is made or implied. Do not use this code to protect anything.
"""

import hashlib
import json
import math
import random
import time
from fractions import Fraction

import numpy as np

SEED = 20261227


# ---------------------------------------------------------------- Schnorr

SMALL_PRIMES = [p for p in range(2, 200) if all(p % d for d in range(2, int(p ** 0.5) + 1))]


def is_probable_prime(n, bases=(2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)):
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p
    for p in bases:
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def safe_prime(bits, rng):
    """Deterministic search for p = 2q + 1 with q prime, p of given size."""
    start = rng.getrandbits(bits - 1) | (1 << (bits - 2)) | 1
    q = start
    while True:
        if is_probable_prime(q) and is_probable_prime(2 * q + 1):
            return 2 * q + 1, q
        q += 2


def subgroup_generator(p, q):
    # h^2 mod p lies in the order q subgroup; find one that is not 1.
    h = 2
    while True:
        g = pow(h, 2, p)
        if g != 1 and pow(g, q, p) == 1:
            return g
        h += 1


def challenge(R, y, p, q, msg):
    h = hashlib.sha256()
    h.update(R.to_bytes((p.bit_length() + 7) // 8, "big"))
    h.update(y.to_bytes((p.bit_length() + 7) // 8, "big"))
    h.update(msg)
    return int.from_bytes(h.digest(), "big") % q


def schnorr_prove(p, q, g, x, y, msg, rng, nonce=None):
    k = nonce if nonce is not None else rng.randrange(1, q)
    R = pow(g, k, p)
    c = challenge(R, y, p, q, msg)
    s = (k + c * x) % q
    return R, c, s


def schnorr_verify(p, q, g, y, msg, R, s):
    c = challenge(R, y, p, q, msg)
    return pow(g, s, p) == (R * pow(y, c, p)) % p


def schnorr_benchmark(bits, trials, rng):
    t0 = time.perf_counter()
    p, q = safe_prime(bits, rng)
    g = subgroup_generator(p, q)
    setup_s = time.perf_counter() - t0
    assert pow(g, q, p) == 1 and g != 1

    x = rng.randrange(1, q)
    y = pow(g, x, p)
    msg = b"great mysteries lab toy proof"

    complete = tamper_reject = wrong_witness_reject = replay_reject = 0
    prove_t = verify_t = 0.0
    for _ in range(trials):
        t0 = time.perf_counter()
        R, c, s = schnorr_prove(p, q, g, x, y, msg, rng)
        prove_t += time.perf_counter() - t0
        t0 = time.perf_counter()
        ok = schnorr_verify(p, q, g, y, msg, R, s)
        verify_t += time.perf_counter() - t0
        complete += ok
        tamper_reject += not schnorr_verify(p, q, g, y, msg, R, (s + 1) % q)
        replay_reject += not schnorr_verify(p, q, g, y, b"other message", R, s)
        x_wrong = (x + 1) % q
        Rw, cw, sw = schnorr_prove(p, q, g, x_wrong, y, msg, rng)
        wrong_witness_reject += not schnorr_verify(p, q, g, y, msg, Rw, sw)

    # Special soundness: two accepting transcripts sharing R, different
    # challenges, must extract the witness exactly.
    extracted_ok = 0
    extract_trials = 50
    for _ in range(extract_trials):
        k = rng.randrange(1, q)
        R = pow(g, k, p)
        c1, c2 = rng.randrange(1, q), rng.randrange(1, q)
        if c1 == c2:
            continue
        s1 = (k + c1 * x) % q
        s2 = (k + c2 * x) % q
        x_rec = ((s1 - s2) * pow(c1 - c2, -1, q)) % q
        extracted_ok += x_rec == x

    # Honest verifier simulator: pick c and s first, solve for R.
    simulated_ok = 0
    for _ in range(extract_trials):
        c = rng.randrange(0, q)
        s = rng.randrange(0, q)
        R = pow(g, s, p) * pow(pow(y, c, p), -1, p) % p
        simulated_ok += pow(g, s, p) == (R * pow(y, c, p)) % p

    return {
        "group_bits": bits,
        "setup_seconds": round(setup_s, 4),
        "trials": trials,
        "completeness_accepted": complete,
        "tampered_s_rejected": tamper_reject,
        "replay_other_message_rejected": replay_reject,
        "wrong_witness_rejected": wrong_witness_reject,
        "extraction_exact": extracted_ok,
        "extraction_trials": extract_trials,
        "simulator_equation_holds": simulated_ok,
        "prove_ms_mean": round(1000 * prove_t / trials, 4),
        "verify_ms_mean": round(1000 * verify_t / trials, 4),
        "proof_bytes_R_plus_s": 2 * ((bits + 7) // 8),
    }


# -------------------------------------------------------------------- LWE

def cbd(rng_np, eta, shape):
    """Centered binomial distribution, as used in Kyber style noise."""
    a = rng_np.integers(0, 2, size=shape + (eta,)).sum(axis=-1)
    b = rng_np.integers(0, 2, size=shape + (eta,)).sum(axis=-1)
    return a - b


def cbd_pmf(eta):
    # Distribution of one CBD(eta) sample as exact Fractions.
    pmf = {0: Fraction(1)}
    step = {1: Fraction(1, 4), 0: Fraction(1, 2), -1: Fraction(1, 4)}
    for _ in range(eta):
        new = {}
        for v, pv in pmf.items():
            for dv, pd in step.items():
                new[v + dv] = new.get(v + dv, Fraction(0)) + pv * pd
        pmf = new
    return pmf


def convolve_pmf(pmf_a, pmf_b):
    out = {}
    for va, pa in pmf_a.items():
        for vb, pb in pmf_b.items():
            out[va + vb] = out.get(va + vb, Fraction(0)) + pa * pb
    return out


def product_pmf(eta):
    """Distribution of e * r where e is CBD(eta), r uniform in {-1,0,1}."""
    pmf = {}
    for v, pv in cbd_pmf(eta).items():
        for r in (-1, 0, 1):
            pmf[v * r] = pmf.get(v * r, Fraction(0)) + pv * Fraction(1, 3)
    return pmf


def exact_failure_probability(n, q, eta):
    """Exact P(decryption of one bit fails), by noise convolution.

    Decryption noise is e.r + e2 - s.e1 with s, r ternary uniform and
    e, e1 CBD(eta) vectors, e2 CBD(eta) scalar. That is 2n independent
    product terms plus one CBD term. Decoding fails when the noise,
    taken modulo q into (-q/2, q/2], is at distance at least q/4 from 0
    in the circular sense, averaged over message bits 0 and 1, which
    differ slightly when q is odd because delta = floor(q/2).
    Exact rational arithmetic for n up to 64, float convolution beyond.
    """
    if n <= 32:
        pmf = {0: Fraction(1)}
        prod = product_pmf(eta)
        # Exponentiate by squaring on distributions.
        base, power = prod, 2 * n
        while power:
            if power & 1:
                pmf = convolve_pmf(pmf, base)
            power >>= 1
            if power:
                base = convolve_pmf(base, base)
        pmf = convolve_pmf(pmf, cbd_pmf(eta))
        total = sum(pmf.values())
        assert total == 1
        delta = q // 2
        fail = Fraction(0)
        for noise, pv in pmf.items():
            for m in (0, 1):
                v = (m * delta + noise) % q
                dist0 = min(v, q - v)
                dist1 = min(abs(v - delta), q - abs(v - delta))
                if int(dist1 < dist0) != m:
                    fail += pv / 2
        return float(fail), "exact rational convolution"

    # Float convolution for larger n, by FFT exponentiation.
    prod = product_pmf(eta)
    lo, hi = min(prod), max(prod)
    width = 2 * n * (hi - lo) + 2 * eta + 1
    size = 1 << (width - 1).bit_length()
    vec = np.zeros(size)
    for v, pv in prod.items():
        vec[v - lo] = float(pv)
    e2 = cbd_pmf(eta)
    vec2 = np.zeros(size)
    for v, pv in e2.items():
        vec2[v + eta] = float(pv)
    dist = np.fft.irfft(np.fft.rfft(vec) ** (2 * n) * np.fft.rfft(vec2), size)
    offset = 2 * n * lo - eta
    values = np.arange(offset, offset + width)
    delta = q // 2
    fail = 0.0
    for m in (0, 1):
        v = (m * delta + values) % q
        dist0 = np.minimum(v, q - v)
        dist1 = np.minimum(np.abs(v - delta), q - np.abs(v - delta))
        fail += 0.5 * float(dist[:width][(dist1 < dist0).astype(int) != m].sum())
    return fail, "float FFT convolution"


def lwe_trial_batch(n, q, eta, trials, rng_np):
    """Vectorised keygen, encrypt, decrypt for `trials` independent keys."""
    chunk = max(1, 4_000_000 // (n * n))
    if trials > chunk:
        correct = 0
        remaining = trials
        while remaining:
            take = min(chunk, remaining)
            c, _ = lwe_trial_batch(n, q, eta, take, rng_np)
            correct += c
            remaining -= take
        return correct, trials
    A = rng_np.integers(0, q, size=(trials, n, n))
    s = rng_np.integers(-1, 2, size=(trials, n))
    e = cbd(rng_np, eta, (trials, n))
    b = (np.einsum("tij,tj->ti", A, s) + e) % q
    r = rng_np.integers(-1, 2, size=(trials, n))
    e1 = cbd(rng_np, eta, (trials, n))
    e2 = cbd(rng_np, eta, (trials,))
    m = rng_np.integers(0, 2, size=(trials,))
    delta = q // 2
    u = (np.einsum("tji,tj->ti", A, r) + e1) % q
    v = (np.einsum("ti,ti->t", b, r) + e2 + m * delta) % q
    noise_dec = (v - np.einsum("ti,ti->t", s, u)) % q
    # Decode to nearest of 0 and delta on the circle.
    dist0 = np.minimum(noise_dec, q - noise_dec)
    dist1 = np.abs(noise_dec - delta)
    dist1 = np.minimum(dist1, q - dist1)
    m_rec = (dist1 < dist0).astype(int)
    return int((m_rec == m).sum()), trials


def lwe_benchmark(rng_np):
    rows = []
    for n, q, eta, trials in [
        (16, 17, 2, 20000),
        (32, 17, 2, 20000),
        (32, 31, 2, 20000),
        (64, 31, 2, 20000),
        (64, 61, 2, 20000),
        (128, 61, 2, 5000),
        (128, 127, 2, 5000),
        (256, 127, 3, 2000),
        (256, 257, 2, 2000),
        (512, 257, 2, 500),
        (256, 3329, 2, 2000),
    ]:
        t0 = time.perf_counter()
        correct, total = lwe_trial_batch(n, q, eta, trials, rng_np)
        elapsed = time.perf_counter() - t0
        exact_fail, method = exact_failure_probability(n, q, eta)
        mc_fail = 1 - correct / total
        # Standard error of the Monte Carlo failure rate under exact p.
        se = math.sqrt(exact_fail * (1 - exact_fail) / total) if exact_fail > 0 else 0.0
        rows.append({
            "n": n, "q": q, "eta": eta, "trials": total,
            "decrypt_correct": correct,
            "mc_failure_rate": mc_fail,
            "exact_failure_probability": exact_fail,
            "exact_method": method,
            "mc_minus_exact_in_standard_errors": (
                round((mc_fail - exact_fail) / se, 2) if se > 0 else None
            ),
            "batch_seconds": round(elapsed, 3),
            "microseconds_per_keygen_encrypt_decrypt": round(1e6 * elapsed / total, 1),
            "public_key_bytes_A_plus_b": (n * n + n) * math.ceil(math.log2(q) / 8),
            "ciphertext_bytes_u_plus_v": (n + 1) * math.ceil(math.log2(q) / 8),
        })
    return rows


def main():
    rng = random.Random(SEED)
    rng_np = np.random.default_rng(SEED)
    schnorr = [schnorr_benchmark(bits, trials, rng)
               for bits, trials in [(128, 300), (256, 200), (384, 50)]]
    lwe = lwe_benchmark(rng_np)
    results = {
        "seed": SEED,
        "warning": "Toy parameters, seeded RNG, no security claim, do not use.",
        "schnorr_fiat_shamir": schnorr,
        "lwe_one_bit": lwe,
    }
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
