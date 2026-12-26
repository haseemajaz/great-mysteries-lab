/* Exact QAOA expected MaxCut by per-edge lightcone subgraphs, with
   Nelder-Mead angle optimisation. Great Mysteries Lab, directed by
   Muhammad Haseem Ajaz, AI assistance from Muse (Meta AI) declared.
   Input stdin: n m depth maxeval nstarts
                m lines i j
                nstarts lines of 2*depth angles
   Output: best_expected evaluations k_mean k_max angles... */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <complex.h>

static int n, m, depth;
static int edges[512][2];
static int adj[64][64], deg_[64];

typedef struct {
    int k, iu, iv, sub_m, maxcut;
    int sub[512][2];
    unsigned char *cuts;
    unsigned char *edge_cut;
} Sub;
static Sub subs[512];
static double complex *state;
static long evaluations = 0;

static double eval_angles(const double *angles) {
    evaluations++;
    double total = 0.0;
    #pragma omp parallel reduction(+:total)
    {
    static _Thread_local double complex *state = NULL;
    if (!state) state = malloc(sizeof(double complex) * (1 << 24));
    #pragma omp for schedule(dynamic)
    for (int s = 0; s < m; s++) {
        Sub *sub = &subs[s];
        int dim = 1 << sub->k;
        double amp = 1.0 / sqrt((double)dim);
        for (int a = 0; a < dim; a++) state[a] = amp;
        for (int layer = 0; layer < depth; layer++) {
            double gamma = angles[layer], beta = angles[depth + layer];
            double complex phase[128];
            for (int c = 0; c <= sub->maxcut; c++) phase[c] = cexp(-I * gamma * c);
            for (int a = 0; a < dim; a++) state[a] *= phase[sub->cuts[a]];
            double c = cos(beta);
            double complex sn = -I * sin(beta);
            for (int q = 0; q < sub->k; q++) {
                int stride = 1 << q;
                for (int base = 0; base < dim; base += 2 * stride) {
                    for (int a = base; a < base + stride; a++) {
                        double complex z = state[a], o = state[a + stride];
                        state[a] = c * z + sn * o;
                        state[a + stride] = sn * z + c * o;
                    }
                }
            }
        }
        for (int a = 0; a < dim; a++) {
            if (sub->edge_cut[a]) {
                double re = creal(state[a]), im = cimag(state[a]);
                total += re * re + im * im;
            }
        }
    }
    }
    return total;
}

static int cmp_desc(const void *a, const void *b) {
    double x = *(const double *)a, y = *(const double *)b;
    return (x < y) - (x > y);
}

/* Nelder-Mead maximisation, dimension d, budget shared via maxeval. */
static double nelder_mead(double *x, int d, long budget) {
    int N = d + 1;
    double *simplex = malloc(sizeof(double) * N * d);
    double *f = malloc(sizeof(double) * N);
    for (int i = 0; i < N; i++) {
        memcpy(simplex + i * d, x, sizeof(double) * d);
        if (i > 0) simplex[i * d + (i - 1)] += 0.25;
        f[i] = eval_angles(simplex + i * d);
    }
    long used = N;
    double *cent = malloc(sizeof(double) * d);
    double *trial = malloc(sizeof(double) * d);
    while (used < budget) {
        /* sort descending by f (simple insertion, N <= 7) */
        for (int i = 1; i < N; i++) {
            double fv = f[i]; double tmp[16];
            memcpy(tmp, simplex + i * d, sizeof(double) * d);
            int j = i - 1;
            while (j >= 0 && f[j] < fv) {
                f[j + 1] = f[j];
                memcpy(simplex + (j + 1) * d, simplex + j * d, sizeof(double) * d);
                j--;
            }
            f[j + 1] = fv;
            memcpy(simplex + (j + 1) * d, tmp, sizeof(double) * d);
        }
        double spread = 0;
        for (int i = 1; i < N; i++) spread = fmax(spread, fabs(f[0] - f[i]));
        if (spread < 1e-10) break;
        for (int j = 0; j < d; j++) {
            cent[j] = 0;
            for (int i = 0; i < d; i++) cent[j] += simplex[i * d + j];
            cent[j] /= d;
        }
        double *worst = simplex + d * d;
        for (int j = 0; j < d; j++) trial[j] = cent[j] + (cent[j] - worst[j]);
        double fr = eval_angles(trial); used++;
        if (fr > f[0]) {
            double *expd = malloc(sizeof(double) * d);
            for (int j = 0; j < d; j++) expd[j] = cent[j] + 2 * (cent[j] - worst[j]);
            double fe = eval_angles(expd); used++;
            if (fe > fr) { memcpy(worst, expd, sizeof(double) * d); f[d] = fe; }
            else { memcpy(worst, trial, sizeof(double) * d); f[d] = fr; }
            free(expd);
        } else if (fr > f[d - 1]) {
            memcpy(worst, trial, sizeof(double) * d); f[d] = fr;
        } else {
            for (int j = 0; j < d; j++)
                trial[j] = cent[j] + 0.5 * (worst[j] - cent[j]);
            double fc = eval_angles(trial); used++;
            if (fc > f[d]) { memcpy(worst, trial, sizeof(double) * d); f[d] = fc; }
            else {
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
    long maxeval; int nstarts;
    if (scanf("%d %d %d %ld %d", &n, &m, &depth, &maxeval, &nstarts) != 5)
        return 1;
    for (int e = 0; e < m; e++) {
        int i, j;
        if (scanf("%d %d", &i, &j) != 2) return 1;
        edges[e][0] = i; edges[e][1] = j;
        adj[i][deg_[i]++] = j;
        adj[j][deg_[j]++] = i;
    }
    int d = 2 * depth;
    double *starts = malloc(sizeof(double) * nstarts * d);
    for (int s = 0; s < nstarts * d; s++)
        if (scanf("%lf", &starts[s]) != 1) return 1;

    int kmax = 0; long ksum = 0;
    for (int e = 0; e < m; e++) {
        int dist[64]; for (int i = 0; i < n; i++) dist[i] = -1;
        int queue[64], qh = 0, qt = 0;
        int u = edges[e][0], v = edges[e][1];
        dist[u] = 0; dist[v] = 0; queue[qt++] = u; queue[qt++] = v;
        while (qh < qt) {
            int x = queue[qh++];
            if (dist[x] == depth) continue;
            for (int k = 0; k < deg_[x]; k++) {
                int y = adj[x][k];
                if (dist[y] < 0) { dist[y] = dist[x] + 1; queue[qt++] = y; }
            }
        }
        int idx[64]; for (int i = 0; i < n; i++) idx[i] = -1;
        int k = 0;
        for (int i = 0; i < n; i++) if (dist[i] >= 0) idx[i] = k++;
        Sub *sub = &subs[e];
        sub->k = k; sub->iu = idx[u]; sub->iv = idx[v]; sub->sub_m = 0;
        for (int e2 = 0; e2 < m; e2++) {
            int i = edges[e2][0], j = edges[e2][1];
            if (idx[i] >= 0 && idx[j] >= 0) {
                sub->sub[sub->sub_m][0] = idx[i];
                sub->sub[sub->sub_m][1] = idx[j];
                sub->sub_m++;
            }
        }
        int dim = 1 << k;
        sub->cuts = calloc(dim, 1);
        sub->edge_cut = calloc(dim, 1);
        for (int a = 0; a < dim; a++) {
            int cut = 0;
            for (int e2 = 0; e2 < sub->sub_m; e2++)
                cut += ((a >> sub->sub[e2][0]) ^ (a >> sub->sub[e2][1])) & 1;
            sub->cuts[a] = (unsigned char)cut;
            if (cut > sub->maxcut) sub->maxcut = cut;
            sub->edge_cut[a] = (unsigned char)
                (((a >> sub->iu) ^ (a >> sub->iv)) & 1);
        }
        ksum += k; if (k > kmax) kmax = k;
    }
    state = malloc(sizeof(double complex) * (1 << kmax));

    double best_value = -1; double *best_angles = malloc(sizeof(double) * d);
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
    printf("%.12f %ld %.4f %d", best_value, evaluations,
           (double)ksum / m, kmax);
    for (int j = 0; j < d; j++) printf(" %.12f", best_angles[j]);
    printf("\n");
    return 0;
}
