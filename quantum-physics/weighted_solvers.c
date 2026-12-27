/* Exact weighted MaxCut (Gray-code enumeration, OpenMP over fixed
   prefixes) and classical heuristics (steepest local search restarts,
   simulated annealing chains). Great Mysteries Lab round five,
   directed by Muhammad Haseem Ajaz, AI assistance from Muse
   (Meta AI) declared. Weights may be signed. Cut of assignment s
   in {-1,+1}^n is sum over edges w_ij * (1 - s_i s_j) / 2.
   Usage:
     weighted_solvers exact
       stdin: n m, then m lines i j w
       stdout: optimum count
     weighted_solvers classical
       stdin: n m seed optimum, then m lines i j w
       stdout: local_best_1 local_best_10 local_best_200
               local_best_5000 local_hits_5000
               anneal64_best anneal64_mean_best
               anneal256_best anneal256_mean_best */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

static int n, m;
static int *ei, *ej;
static double *ew;
static double *adjw; /* n x n */

static uint64_t rng_state;
static uint64_t rng_next(void) {
    uint64_t z = (rng_state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}
static double rng_uniform(void) {
    return (rng_next() >> 11) * (1.0 / 9007199254740992.0);
}

static double cut_of(const double *s) {
    double total = 0.0;
    for (int e = 0; e < m; e++)
        total += ew[e] * (1.0 - s[ei[e]] * s[ej[e]]) / 2.0;
    return total;
}
static void field_of(const double *s, double *field) {
    for (int i = 0; i < n; i++) {
        double f = 0.0;
        for (int j = 0; j < n; j++) f += adjw[i * n + j] * s[j];
        field[i] = f;
    }
}
/* Flip vertex v in place, updating field, return cut delta. */
static double flip(double *s, double *field, int v) {
    double delta = s[v] * field[v];
    for (int u = 0; u < n; u++) {
        double w = adjw[v * n + u];
        if (w != 0.0) field[u] -= 2.0 * s[v] * w;
    }
    s[v] = -s[v];
    return delta;
}

static int run_exact(void) {
    if (scanf("%d %d", &n, &m) != 2) return 1;
    ei = malloc(sizeof(int) * m); ej = malloc(sizeof(int) * m);
    ew = malloc(sizeof(double) * m);
    adjw = calloc((size_t)n * n, sizeof(double));
    for (int e = 0; e < m; e++) {
        if (scanf("%d %d %lf", &ei[e], &ej[e], &ew[e]) != 3) return 1;
        adjw[ei[e] * n + ej[e]] += ew[e];
        adjw[ej[e] * n + ei[e]] += ew[e];
    }
    int prefix = n >= 20 ? 8 : 0;
    long tasks = 1L << prefix;
    long sub = 1L << (n - prefix);
    double *task_best = malloc(sizeof(double) * tasks);
    long *task_count = malloc(sizeof(long) * tasks);
    #pragma omp parallel for schedule(dynamic)
    for (long task = 0; task < tasks; task++) {
        double s[64], field[64];
        for (int i = 0; i < n; i++)
            s[i] = (i < prefix && ((task >> i) & 1L)) ? 1.0 : -1.0;
        field_of(s, field);
        double cut = cut_of(s);
        double best = cut; long count = 1;
        for (long a = 1; a < sub; a++) {
            int v = prefix + __builtin_ctzl(a);
            cut += flip(s, field, v);
            if (cut > best + 1e-9) { best = cut; count = 1; }
            else if (cut > best - 1e-9) { count++; }
        }
        task_best[task] = best;
        task_count[task] = count;
    }
    double best = task_best[0]; long count = 0;
    for (long task = 0; task < tasks; task++)
        if (task_best[task] > best) best = task_best[task];
    for (long task = 0; task < tasks; task++)
        if (task_best[task] > best - 1e-9) count += task_count[task];
    printf("%.12f %ld\n", best, count);
    return 0;
}

static double local_once(double *s, double *field) {
    for (int i = 0; i < n; i++) s[i] = rng_uniform() < 0.5 ? -1.0 : 1.0;
    field_of(s, field);
    double cut = cut_of(s);
    for (;;) {
        int best_v = -1; double best_gain = 1e-12;
        for (int v = 0; v < n; v++) {
            double gain = s[v] * field[v];
            if (gain > best_gain) { best_gain = gain; best_v = v; }
        }
        if (best_v < 0) break;
        cut += flip(s, field, best_v);
    }
    return cut;
}

static void anneal(int chains, long steps, double scale,
                   double *best_out, double *mean_out) {
    double *s = malloc(sizeof(double) * n);
    double *field = malloc(sizeof(double) * n);
    double best_all = -1e100, sum_best = 0.0;
    for (int chain = 0; chain < chains; chain++) {
        for (int i = 0; i < n; i++)
            s[i] = rng_uniform() < 0.5 ? -1.0 : 1.0;
        field_of(s, field);
        double cut = cut_of(s), best = cut;
        for (long t = 0; t < steps; t++) {
            double temp = scale * (0.6 * (1.0 - (double)t / steps) + 0.01);
            int v = (int)(rng_uniform() * n);
            if (v >= n) v = n - 1;
            double delta = s[v] * field[v];
            if (delta >= 0 || rng_uniform() < exp(delta / temp)) {
                cut += flip(s, field, v);
                if (cut > best) best = cut;
            }
        }
        /* Polish with steepest descent from the annealed state is not
           done: annealing is reported as its own heuristic. */
        sum_best += best;
        if (best > best_all) best_all = best;
    }
    free(s); free(field);
    *best_out = best_all;
    *mean_out = sum_best / chains;
}

static int run_classical(void) {
    unsigned long long seed; double optimum;
    if (scanf("%d %d %llu %lf", &n, &m, &seed, &optimum) != 4) return 1;
    rng_state = seed;
    ei = malloc(sizeof(int) * m); ej = malloc(sizeof(int) * m);
    ew = malloc(sizeof(double) * m);
    adjw = calloc((size_t)n * n, sizeof(double));
    for (int e = 0; e < m; e++) {
        if (scanf("%d %d %lf", &ei[e], &ej[e], &ew[e]) != 3) return 1;
        adjw[ei[e] * n + ej[e]] += ew[e];
        adjw[ej[e] * n + ei[e]] += ew[e];
    }
    double *s = malloc(sizeof(double) * n);
    double *field = malloc(sizeof(double) * n);
    double best1 = -1e100, best10 = -1e100, best200 = -1e100,
           best5000 = -1e100;
    long hits = 0;
    for (int r = 1; r <= 5000; r++) {
        double value = local_once(s, field);
        if (value > optimum - 1e-9) hits++;
        if (value > best5000) best5000 = value;
        if (r == 1) best1 = best5000;
        if (r == 10) best10 = best5000;
        if (r == 200) best200 = best5000;
    }
    double scale2 = 0.0;
    for (int i = 0; i < n; i++) {
        double row = 0.0;
        for (int j = 0; j < n; j++) row += adjw[i * n + j] * adjw[i * n + j];
        scale2 += row;
    }
    double scale = sqrt(scale2 / n);
    double a64_best, a64_mean, a256_best, a256_mean;
    anneal(64, 5000, scale, &a64_best, &a64_mean);
    anneal(256, 20000, scale, &a256_best, &a256_mean);
    printf("%.12f %.12f %.12f %.12f %ld %.12f %.12f %.12f %.12f\n",
           best1, best10, best200, best5000, hits,
           a64_best, a64_mean, a256_best, a256_mean);
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    if (strcmp(argv[1], "exact") == 0) return run_exact();
    if (strcmp(argv[1], "classical") == 0) return run_classical();
    return 1;
}
