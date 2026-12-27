/* Exact QAOA expected weighted MaxCut by full statevector, with
   Nelder-Mead angle optimisation. Great Mysteries Lab round five,
   directed by Muhammad Haseem Ajaz, AI assistance from Muse
   (Meta AI) declared.
   Input stdin: n m depth maxeval nstarts thresh1 thresh2
                m lines i j w
                nstarts lines of 2*depth angles (gammas then betas)
   maxeval 0 evaluates the first start only (for validation).
   Output: best_expected evaluations prob_ge_thresh1 prob_ge_thresh2
           angles...
   Probabilities are at the best angles found, from one exact
   re-evaluation. Weights may be signed. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <complex.h>

static int n, m, depth;
static long dim;
static double *cuts;
static double complex *state;
static long evaluations = 0;

static double eval_angles(const double *angles) {
    evaluations++;
    double amp = 1.0 / sqrt((double)dim);
    #pragma omp parallel for schedule(static)
    for (long a = 0; a < dim; a++) state[a] = amp;
    for (int layer = 0; layer < depth; layer++) {
        double gamma = angles[layer], beta = angles[depth + layer];
        #pragma omp parallel for schedule(static)
        for (long a = 0; a < dim; a++) {
            double s, c;
            sincos(-gamma * cuts[a], &s, &c);
            double complex z = state[a];
            state[a] = (c + I * s) * z;
        }
        double c = cos(beta);
        double complex sn = -I * sin(beta);
        /* Half-state representation: index bits are vertices 1..n-1,
           vertex 0 fixed to 0, using global bit-flip symmetry.
           Stored amplitudes b are normalised over the half space;
           full amplitudes are b_x / sqrt(2) on each complement
           pair, so half-space probability sums need no factor. */
        for (int q = 1; q < n; q++) {
            long stride = 1L << (q - 1);
            #pragma omp parallel for schedule(static)
            for (long base = 0; base < dim; base += 2 * stride) {
                for (long a = base; a < base + stride; a++) {
                    double complex z = state[a], o = state[a + stride];
                    state[a] = c * z + sn * o;
                    state[a + stride] = sn * z + c * o;
                }
            }
        }
        /* Qubit 0 mixer pairs a with complement of lower bits. */
        #pragma omp parallel for schedule(static)
        for (long a = 0; a < dim / 2; a++) {
            long partner = (dim - 1) ^ a;
            double complex z = state[a], o = state[partner];
            state[a] = c * z + sn * o;
            state[partner] = sn * z + c * o;
        }
    }
    double total = 0.0;
    #pragma omp parallel for reduction(+:total) schedule(static)
    for (long a = 0; a < dim; a++) {
        double re = creal(state[a]), im = cimag(state[a]);
        total += (re * re + im * im) * cuts[a];
    }
    return total;
}

static void threshold_probs(double t1, double t2, double *p1, double *p2) {
    double a1 = 0.0, a2 = 0.0;
    #pragma omp parallel for reduction(+:a1,a2) schedule(static)
    for (long a = 0; a < dim; a++) {
        double re = creal(state[a]), im = cimag(state[a]);
        double p = re * re + im * im;
        if (cuts[a] >= t1 - 1e-9) a1 += p;
        if (cuts[a] >= t2 - 1e-9) a2 += p;
    }
    *p1 = a1; *p2 = a2;
}

/* Nelder-Mead maximisation, dimension d, budget in evaluations. */
static double nelder_mead(double *x, int d, long budget) {
    int N = d + 1;
    double *simplex = malloc(sizeof(double) * N * d);
    double *f = malloc(sizeof(double) * N);
    for (int i = 0; i < N; i++) {
        memcpy(simplex + i * d, x, sizeof(double) * d);
        if (i > 0) simplex[i * d + (i - 1)] += 0.2;
        f[i] = eval_angles(simplex + i * d);
    }
    long used = N;
    double *cent = malloc(sizeof(double) * d);
    double *trial = malloc(sizeof(double) * d);
    while (used < budget) {
        for (int i = 1; i < N; i++) {
            double fv = f[i]; double tmp[16];
            memcpy(tmp, simplex + i * d, sizeof(double) * d);
            int j = i - 1;
            while (j >= 0 && f[j] < fv) {
                f[j + 1] = f[j];
                memcpy(simplex + (j + 1) * d, simplex + j * d,
                       sizeof(double) * d);
                j--;
            }
            f[j + 1] = fv;
            memcpy(simplex + (j + 1) * d, tmp, sizeof(double) * d);
        }
        double spread = 0;
        for (int i = 1; i < N; i++)
            spread = fmax(spread, fabs(f[0] - f[i]));
        if (spread < 1e-11) break;
        for (int j = 0; j < d; j++) {
            cent[j] = 0;
            for (int i = 0; i < d; i++) cent[j] += simplex[i * d + j];
            cent[j] /= d;
        }
        double *worst = simplex + d * d;
        for (int j = 0; j < d; j++)
            trial[j] = cent[j] + (cent[j] - worst[j]);
        double fr = eval_angles(trial); used++;
        if (fr > f[0]) {
            double *expd = malloc(sizeof(double) * d);
            for (int j = 0; j < d; j++)
                expd[j] = cent[j] + 2 * (cent[j] - worst[j]);
            double fe = eval_angles(expd); used++;
            if (fe > fr) {
                memcpy(worst, expd, sizeof(double) * d); f[d] = fe;
            } else {
                memcpy(worst, trial, sizeof(double) * d); f[d] = fr;
            }
            free(expd);
        } else if (fr > f[d - 1]) {
            memcpy(worst, trial, sizeof(double) * d); f[d] = fr;
        } else {
            for (int j = 0; j < d; j++)
                trial[j] = cent[j] + 0.5 * (worst[j] - cent[j]);
            double fc = eval_angles(trial); used++;
            if (fc > f[d]) {
                memcpy(worst, trial, sizeof(double) * d); f[d] = fc;
            } else {
                for (int i = 1; i < N && used < budget; i++) {
                    for (int j = 0; j < d; j++)
                        simplex[i * d + j] = simplex[j] +
                            0.5 * (simplex[i * d + j] - simplex[j]);
                    f[i] = eval_angles(simplex + i * d); used++;
                }
            }
        }
    }
    int best = 0;
    for (int i = 1; i < N; i++) if (f[i] > f[best]) best = i;
    memcpy(x, simplex + best * d, sizeof(double) * d);
    double value = f[best];
    free(simplex); free(f); free(cent); free(trial);
    return value;
}

int main(void) {
    long maxeval; int nstarts; double thresh1, thresh2;
    if (scanf("%d %d %d %ld %d %lf %lf", &n, &m, &depth, &maxeval,
              &nstarts, &thresh1, &thresh2) != 7)
        return 1;
    if (n > 25) { fprintf(stderr, "n too large\n"); return 1; }
    double *adjw = calloc((size_t)n * n, sizeof(double));
    int *ei = malloc(sizeof(int) * m), *ej = malloc(sizeof(int) * m);
    double *ew = malloc(sizeof(double) * m);
    for (int e = 0; e < m; e++) {
        if (scanf("%d %d %lf", &ei[e], &ej[e], &ew[e]) != 3) return 1;
        adjw[ei[e] * n + ej[e]] += ew[e];
        adjw[ej[e] * n + ei[e]] += ew[e];
    }
    int d = 2 * depth;
    double *starts = malloc(sizeof(double) * nstarts * d);
    for (int s = 0; s < nstarts * d; s++)
        if (scanf("%lf", &starts[s]) != 1) return 1;

    dim = 1L << (n - 1);
    cuts = malloc(sizeof(double) * dim);
    state = malloc(sizeof(double complex) * dim);
    if (!cuts || !state) { fprintf(stderr, "alloc fail\n"); return 1; }
    cuts[0] = 0.0;
    for (long a = 1; a < dim; a++) {
        int v = __builtin_ctzl(a) + 1;
        long prev = a ^ (1L << (v - 1));
        double delta = 0.0;
        for (int u = 0; u < n; u++) {
            double w = adjw[v * n + u];
            if (w != 0.0) delta += (u > 0 && ((prev >> (u - 1)) & 1L)) ? -w : w;
        }
        cuts[a] = cuts[prev] + delta;
    }

    double best_value = -1e100;
    double *best_angles = malloc(sizeof(double) * d);
    if (maxeval == 0) {
        best_value = eval_angles(starts);
        memcpy(best_angles, starts, sizeof(double) * d);
    } else {
        long per_start = maxeval / nstarts;
        for (int s = 0; s < nstarts; s++) {
            double *x = malloc(sizeof(double) * d);
            memcpy(x, starts + s * d, sizeof(double) * d);
            double value = nelder_mead(x, d, per_start);
            if (value > best_value) {
                best_value = value;
                memcpy(best_angles, x, sizeof(double) * d);
            }
            free(x);
        }
        /* Exact re-evaluation so state holds best angles. */
        best_value = eval_angles(best_angles);
    }
    double p1, p2;
    threshold_probs(thresh1, thresh2, &p1, &p2);
    printf("%.12f %ld %.12g %.12g", best_value, evaluations, p1, p2);
    for (int j = 0; j < d; j++) printf(" %.12f", best_angles[j]);
    printf("\n");
    return 0;
}
