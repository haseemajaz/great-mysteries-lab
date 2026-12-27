# Cryptography and security theory, first attack

Accounting first: solved 0, claims 0, spent $0, earned $0, nothing
posted. Defensive only. This lane implements textbook constructions to
check exact correctness properties. It makes no security claim, breaks
nothing, and must not be used to protect anything. Parameters are toy
sized, the random generator is seeded for reproducibility, there is no
side channel protection and no CCA transform.

AI assistance declared: Muse (Meta AI) wrote the code and this report
under Muhammad Haseem Ajaz direction. He takes responsibility for it.

## What was built

`crypto_benchmark.py`, seed 20261227, results in `results.json`.

1. Schnorr sigma protocol with a Fiat-Shamir SHA-256 challenge, in the
   prime order subgroup of a safe prime group p = 2q + 1 generated
   locally at 128, 256 and 384 bits. Checks: completeness, tampered
   response rejection, replay to a different message rejection, wrong
   witness rejection, special soundness extraction from two transcripts
   sharing one commitment, and the honest verifier simulator equation.
2. Plain LWE style one bit public key encryption in the style of Regev,
   ternary secret and randomness, centered binomial noise of Kyber type,
   message encoded at floor(q/2). Decryption failure measured by Monte
   Carlo with independent keys, and computed independently from the exact
   decryption noise distribution: rational convolution for n up to 32,
   float FFT convolution beyond.

## Schnorr results

| group bits | trials | accepted | tamper rejected | replay rejected | wrong witness rejected | extraction exact | simulator holds | proof bytes |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | 300 | 300 | 300 | 300 | 300 | 50/50 | 50/50 | 32 |
| 256 | 200 | 200 | 200 | 200 | 200 | 50/50 | 50/50 | 64 |
| 384 | 50 | 50 | 50 | 50 | 50 | 50/50 | 50/50 | 96 |

Completeness and the algebraic properties hold exactly in every trial,
as theory says they must. Extraction recovered the witness exactly in
50 of 50 cases at each size, which is the special soundness property
checked constructively rather than quoted. Timings were sub millisecond
to about 1.3 ms per prove or verify in pure Python, but they moved
around under shared CPU load, including a 384 bit run timing faster
than a 256 bit run, so treat them as indicative only. Safe prime
search took 0.6 to 3.0 seconds at these toy sizes. None of this says
anything about security at real parameter sizes, where discrete log in
a 128 to 384 bit group is not a defence.

## LWE results

Decryption noise is e.r + e2 - s.e1. Failure probability is a pure
correctness quantity, computable exactly, and the Monte Carlo rates
agree with the exact convolution within 1.9 standard errors on every
row. That agreement is the check that the implementation decrypts the
scheme it claims to decrypt.

| n | q | eta | trials | Monte Carlo failure | exact failure | public key bytes | ciphertext bytes |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | 17 | 2 | 20000 | 0.36015 | 0.36138 | 272 | 17 |
| 32 | 17 | 2 | 20000 | 0.46590 | 0.46744 | 1056 | 33 |
| 32 | 31 | 2 | 20000 | 0.23865 | 0.24061 | 1056 | 33 |
| 64 | 31 | 2 | 20000 | 0.39670 | 0.39183 | 4160 | 65 |
| 64 | 61 | 2 | 20000 | 0.10015 | 0.10093 | 4160 | 65 |
| 128 | 61 | 2 | 5000 | 0.24080 | 0.24401 | 16512 | 129 |
| 128 | 127 | 2 | 5000 | 0.01760 | 0.01545 | 16512 | 129 |
| 256 | 127 | 3 | 2000 | 0.16150 | 0.16116 | 65792 | 257 |
| 256 | 257 | 2 | 2000 | 0.00050 | 0.00052 | 131584 | 514 |
| 512 | 257 | 2 | 500 | 0.02400 | 0.01402 | 525312 | 1026 |
| 256 | 3329 | 2 | 2000 | 0.00000 | 7.9e-15 | 131584 | 514 |

Reading, correctness only: at fixed q, growing n adds noise terms and
failure rises, compare n=256 and n=512 at q=257. At fixed n, growing q
widens the decoding interval and failure collapses, compare q=127,
257 and 3329 at n=256. Raising eta from 2 to 3 at n=256, q=127 is
costly. The price of plain LWE is visible in the size columns: a
131584 byte public key and 514 byte ciphertext to carry one bit at
n=256, which is why real post-quantum schemes use module structure,
compression and key encapsulation transforms that this toy omits.
Failure near 1e-14 at q=3329 is a correctness statement about this
noise distribution only. It is not a security level, and n=256 plain
LWE with ternary secrets in this form is not Kyber and not ML-KEM.

Batch timing ranged from about 12 microseconds per keygen, encrypt and
decrypt at n=16 to about 4.8 ms at n=512, vectorised NumPy over many
independent keys, shared CPU, indicative only.

## Failures caught and recorded

- First full run timed out at 280 seconds: 512 bit safe prime search
  plus exact rational convolution at n=64. Fixed with small prime
  sieving before Miller-Rabin, FFT convolution for n above 32, chunked
  LWE batches to bound memory, and a 384 bit top group size.
- First exact failure probabilities disagreed with Monte Carlo by tens
  of standard errors. Cause: the centered binomial pmf was coded as a
  sum of Rademacher variables, variance eta instead of eta/2. The exact
  versus Monte Carlo cross check caught it. That is the point of
  computing the same quantity two independent ways.
- A smaller residual gap came from odd q: encoding at floor(q/2) makes
  message bits 0 and 1 fail with slightly different probabilities. The
  exact calculation now averages both bits, matching the decoder.
- An early parameter sweep used q=257 and above everywhere, where
  failure is too rare to measure. The sweep now includes small q so the
  correctness boundary is observable. Those small q rows are broken as
  encryption and useful only as a correctness instrument.

## Next criterion fixed in advance

Implement a module LWE style variant with polynomial multiplication by
naive convolution and by NTT, exact agreement of the two multiplications
on every trial, and failure probability from the same exact convolution
method. Success means NTT and naive agree exactly and Monte Carlo
failure matches exact within 3 standard errors. Still no security
claim. A second candidate: a Pedersen commitment plus range proof toy
with extraction checked constructively, same style as the Schnorr
extraction check above.
