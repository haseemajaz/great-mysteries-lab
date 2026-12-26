/* Round three seeded annealing for cubic graphs, n = 58 to 70.
 *
 * Moves are edge swaps that preserve cubicity. Energy uses exact counts
 * of 4, 8 and 16 cycles plus a capped exact count of 32 cycles:
 *   E = 1000*c4 + 200*c8 + 5*c16 + 50*log10(1 + min(c32, cap))
 * so zeroing 4 and 8 dominates, then 16, and each decade of 32-cycle
 * reduction is worth 10 fewer 16-cycles. The cap keeps each evaluation
 * affordable; archived graphs are rescored with uncapped exact c32 at
 * the end. Final selection is lexicographic (c4, c8, c16, c32), and a
 * second winner minimising 5*c16 + 50*log10(1+c32) among c4=c8=0 graphs
 * is also reported. Best-so-far graph is checkpointed to a JSON file on
 * every improvement, so a timeout still leaves evidence.
 *
 * AI assistance declaration: code drafted with Muse (Meta AI), directed
 * by Muhammad Haseem Ajaz, 2026-12-26. Local use only, no public claim.
 *
 * Usage: ./search2 n seed restarts iterations c32cap checkpoint_path
 *        ./search2 baseline n seed trials
 * Output: one JSON object on stdout.
 */
#define _POSIX_C_SOURCE 199309L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>

#define MAXN 80
#define MAXE 120
#define ARCHIVE_MAX 500

static int n, m;
static int adj[MAXN][3];
static int edge_u[MAXE], edge_v[MAXE];
static unsigned char has_edge[MAXN][MAXN];
static uint64_t rng_state;

static uint64_t rnd64(void) {
    uint64_t x = rng_state;
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    rng_state = x;
    return x;
}
static int rnd_int(int bound) { return (int)(rnd64() % (uint64_t)bound); }
static double rnd_double(void) { return (rnd64() >> 11) * (1.0 / 9007199254740992.0); }

static void rebuild_adj(void) {
    int deg[MAXN] = {0};
    memset(has_edge, 0, sizeof(has_edge));
    for (int i = 0; i < m; i++) {
        int a = edge_u[i], b = edge_v[i];
        adj[a][deg[a]++] = b;
        adj[b][deg[b]++] = a;
        has_edge[a][b] = has_edge[b][a] = 1;
    }
}

static int random_cubic(void) {
    int stubs[3 * MAXN];
    for (int attempt = 0; attempt < 100000; attempt++) {
        for (int v = 0; v < n; v++) stubs[3*v] = stubs[3*v+1] = stubs[3*v+2] = v;
        for (int i = 3*n - 1; i > 0; i--) {
            int j = rnd_int(i + 1);
            int t = stubs[i]; stubs[i] = stubs[j]; stubs[j] = t;
        }
        unsigned char seen[MAXN][MAXN] = {{0}};
        int ok = 1;
        for (int i = 0; i < m; i++) {
            int a = stubs[2*i], b = stubs[2*i+1];
            if (a == b || seen[a][b]) { ok = 0; break; }
            seen[a][b] = seen[b][a] = 1;
            edge_u[i] = a < b ? a : b;
            edge_v[i] = a < b ? b : a;
        }
        if (ok) { rebuild_adj(); return 1; }
    }
    return 0;
}

/* Canonical DFS cycle counter, root is smallest vertex on the cycle. */
static long long cycle_total;
static long long cycle_cap;
static int cyc_len, cyc_root;

static void dfs_count(int u, unsigned __int128 mask, int depth, int second) {
    if (cycle_cap > 0 && cycle_total >= cycle_cap) return;
    if (depth == cyc_len - 1) {
        if (has_edge[u][cyc_root] && second < u) cycle_total++;
        return;
    }
    for (int i = 0; i < 3; i++) {
        int w = adj[u][i];
        if (w <= cyc_root) continue;
        if (mask & ((unsigned __int128)1 << w)) continue;
        dfs_count(w, mask | ((unsigned __int128)1 << w), depth + 1, depth == 0 ? w : second);
        if (cycle_cap > 0 && cycle_total >= cycle_cap) return;
    }
}


static int seed_u[MAXE], seed_v[MAXE], have_seed = 0;
static int load_seed(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) return 0;
    for (int i = 0; i < m; i++) {
        if (fscanf(f, "%d %d", &seed_u[i], &seed_v[i]) != 2) { fclose(f); return 0; }
    }
    fclose(f);
    have_seed = 1;
    return 1;
}
static void use_seed(int perturb_swaps) {
    memcpy(edge_u, seed_u, sizeof(int)*m);
    memcpy(edge_v, seed_v, sizeof(int)*m);
    rebuild_adj();
    int done = 0, guard = 0;
    while (done < perturb_swaps && guard++ < 100000) {
        int i = rnd_int(m), j = rnd_int(m);
        if (i == j) continue;
        int a=edge_u[i], b=edge_v[i], c=edge_u[j], d=edge_v[j];
        if (a==c||a==d||b==c||b==d) continue;
        int x1,y1,x2,y2;
        if (rnd_int(2)) { x1=a;y1=c;x2=b;y2=d; } else { x1=a;y1=d;x2=b;y2=c; }
        if (has_edge[x1][y1] || has_edge[x2][y2]) continue;
        edge_u[i]=x1<y1?x1:y1; edge_v[i]=x1<y1?y1:x1;
        edge_u[j]=x2<y2?x2:y2; edge_v[j]=x2<y2?y2:x2;
        rebuild_adj(); done++;
    }
}

static long long count_cycles_dfs(int length, long long cap) {
    if (length > n) return 0;
    cyc_len = length;
    cycle_total = 0;
    cycle_cap = cap;
    for (int s = 0; s + length <= n; s++) {
        cyc_root = s;
        dfs_count(s, (unsigned __int128)1 << s, 0, -1);
        if (cap > 0 && cycle_total >= cap) break;
    }
    return cycle_total;
}


/* Meet-in-the-middle counter: split each cycle at its antipode into two
 * internally disjoint paths of length L/2 from the smallest vertex.
 * Much faster than DFS for L=16, which is the annealing bottleneck. */
#define MAXPATHS 1048576
static int path_overflow;
static unsigned __int128 path_masks[MAXPATHS];
static unsigned char path_end[MAXPATHS];
static int path_count;
static int mitm_half, mitm_root;

static void dfs_paths(int u, unsigned __int128 mask, int depth) {
    if (depth == mitm_half) {
        if (u > mitm_root) {
            if (path_count < MAXPATHS) {
                path_masks[path_count] = mask;
                path_end[path_count] = (unsigned char)u;
                path_count++;
            } else {
                path_overflow = 1;
            }
        }
        return;
    }
    for (int i = 0; i < 3; i++) {
        int w = adj[u][i];
        if (w <= mitm_root) continue;
        if (mask & ((unsigned __int128)1 << w)) continue;
        dfs_paths(w, mask | ((unsigned __int128)1 << w), depth + 1);
    }
}

static long long count_cycles(int length, long long cap) {
    /* cap <= 0 means exact. With cap > 0, returns as soon as the count
     * reaches cap, so the result is min(true_count, cap). */
    if (length > n || length % 2) return 0;
    mitm_half = length / 2;
    long long total = 0;
    static unsigned __int128 grouped[MAXPATHS];
    for (int s = 0; s + length <= n; s++) {
        mitm_root = s;
        path_count = 0;
        path_overflow = 0;
        dfs_paths(s, (unsigned __int128)1 << s, 0);
        if (path_overflow) {
            fprintf(stderr, "path overflow length=%d root=%d\n", length, s);
            return cap > 0 ? cap : -1;
        }
        int bucket_start[MAXN + 1] = {0};
        for (int i = 0; i < path_count; i++) bucket_start[path_end[i] + 1]++;
        for (int v = 0; v < n; v++) bucket_start[v + 1] += bucket_start[v];
        int fill[MAXN];
        memcpy(fill, bucket_start, sizeof(int) * n);
        for (int i = 0; i < path_count; i++)
            grouped[fill[path_end[i]]++] = path_masks[i];
        for (int mvert = s + 1; mvert < n; mvert++) {
            unsigned __int128 common = ((unsigned __int128)1 << s) | ((unsigned __int128)1 << mvert);
            int lo = bucket_start[mvert], hi = bucket_start[mvert + 1];
            for (int i = lo; i < hi; i++) {
                for (int j = i + 1; j < hi; j++) {
                    if ((grouped[i] & grouped[j]) == common) {
                        total++;
                        if (cap > 0 && total >= cap) return total;
                    }
                }
            }
        }
    }
    return total;
}

typedef struct {
    int eu[MAXE], ev[MAXE];
    long long c4, c8, c16, c32, c32cap;
    double energy;
} ArchiveEntry;

static ArchiveEntry archive[ARCHIVE_MAX];
static int archive_size = 0;

static int same_edges(const ArchiveEntry *e) {
    /* Edge lists are compared as sets via a bitmap of encoded pairs. */
    unsigned char seen[MAXN][MAXN] = {{0}};
    for (int i = 0; i < m; i++) seen[edge_u[i]][edge_v[i]] = 1;
    for (int i = 0; i < m; i++) {
        int a = e->eu[i], b = e->ev[i];
        if (!seen[a][b]) return 0;
    }
    return 1;
}

static double energy(long long c4, long long c8, long long c16,
                     long long c32cap) {
    return 1000.0 * c4 + 200.0 * c8 + 5.0 * c16 +
           50.0 * log10(1.0 + (double)c32cap);
}

static void archive_add(long long c4, long long c8, long long c16,
                        long long c32cap, double en) {
    for (int i = 0; i < archive_size; i++)
        if (archive[i].c4 == c4 && archive[i].c8 == c8 &&
            archive[i].c16 == c16 && same_edges(&archive[i]))
            return;
    int slot;
    if (archive_size < ARCHIVE_MAX) {
        slot = archive_size++;
    } else {
        /* Replace the worst archived graph by energy if new is better. */
        slot = 0;
        for (int i = 1; i < archive_size; i++)
            if (archive[i].energy > archive[slot].energy) slot = i;
        if (en >= archive[slot].energy) return;
    }
    ArchiveEntry *e = &archive[slot];
    memcpy(e->eu, edge_u, sizeof(int) * m);
    memcpy(e->ev, edge_v, sizeof(int) * m);
    e->c4 = c4; e->c8 = c8; e->c16 = c16; e->c32 = -1;
    e->c32cap = c32cap; e->energy = en;
}

/* Checkpoint best-so-far graph as JSON, rewritten on every improvement. */
static const char *checkpoint_path = NULL;
static void checkpoint(long long c4, long long c8, long long c16,
                       long long c32cap, double en, long long evaluations) {
    if (!checkpoint_path) return;
    FILE *f = fopen(checkpoint_path, "w");
    if (!f) return;
    fprintf(f, "{\"n\": %d, \"evaluations\": %lld, \"energy\": %.4f, "
               "\"counts_capped\": {\"4\": %lld, \"8\": %lld, \"16\": %lld, "
               "\"32_capped\": %lld}, \"edges\": [",
            n, evaluations, en, c4, c8, c16, c32cap);
    for (int i = 0; i < m; i++)
        fprintf(f, "%s[%d, %d]", i ? ", " : "", edge_u[i], edge_v[i]);
    fprintf(f, "]}\n");
    fclose(f);
}


static int lex_less(long long a4,long long a8,long long a16,long long a32,
                    long long b4,long long b8,long long b16,long long b32){
    if(a4!=b4) return a4<b4;
    if(a8!=b8) return a8<b8;
    if(a16!=b16) return a16<b16;
    return a32<b32;
}

int main(int argc, char **argv) {
    if (argc >= 2 && strcmp(argv[1], "baseline") == 0) {
        if (argc != 5) { fprintf(stderr, "usage: %s baseline n seed trials\n", argv[0]); return 2; }
        n = atoi(argv[2]);
        long long seed = atoll(argv[3]);
        int trials = atoi(argv[4]);
        if (n % 2 || n < 4 || n > MAXN) { fprintf(stderr, "bad n\n"); return 2; }
        m = 3 * n / 2;
        rng_state = (uint64_t)(seed * 2654435761ULL + 88172645463325252ULL);
        if (!rng_state) rng_state = 1;
        printf("{\"n\": %d, \"trials\": %d, \"counts\": [", n, trials);
        for (int t = 0; t < trials; t++) {
            if (!random_cubic()) { fprintf(stderr, "generation failed\n"); return 1; }
            long long c4 = count_cycles(4,0), c8 = count_cycles(8,0);
            long long c16 = count_cycles(16,0), c32 = count_cycles(32,0);
            printf("%s{\"4\": %lld, \"8\": %lld, \"16\": %lld, \"32\": %lld}",
                   t ? ", " : "", c4, c8, c16, c32);
            fflush(stdout);
        }
        printf("]}\n");
        return 0;
    }
    if (argc != 7 && argc != 8) {
        fprintf(stderr, "usage: %s n seed restarts iterations c32cap checkpoint\n", argv[0]);
        return 2;
    }
    n = atoi(argv[1]);
    long long seed = atoll(argv[2]);
    int restarts = atoi(argv[3]);
    long long iterations = atoll(argv[4]);
    long long c32cap_limit = atoll(argv[5]);
    checkpoint_path = argv[6];
    if (n % 2 || n < 4 || n > MAXN) { fprintf(stderr, "bad n\n"); return 2; }
    m = 3 * n / 2;
    if (argc == 8 && !load_seed(argv[7])) { fprintf(stderr, "seed load failed\n"); return 2; }
    rng_state = (uint64_t)(seed * 2654435761ULL + 88172645463325252ULL);
    if (!rng_state) rng_state = 1;

    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    long long evaluations = 0;
    double best_energy = 1e100;
    long long best_c4 = 1LL<<60, best_c8 = 1LL<<60, best_c16 = 1LL<<60, best_c32cap = 1LL<<60;

    static const int perturb[8] = {0, 5, 15, 40, -1, 80, 25, -1};
    for (int r = 0; r < restarts; r++) {
        if (have_seed && perturb[r % 8] >= 0) use_seed(perturb[r % 8]);
        else if (!random_cubic()) { fprintf(stderr, "generation failed\n"); return 1; }
        long long c4 = count_cycles(4,0), c8 = count_cycles(8,0), c16 = count_cycles(16,0);
        long long c32c = count_cycles(32, c32cap_limit);
        evaluations++;
        double cur_e = energy(c4, c8, c16, c32c);
        if (c4==0 && c8==0) archive_add(c4,c8,c16,c32c,cur_e);
        if (cur_e < best_energy) { best_energy = cur_e; checkpoint(c4,c8,c16,c32c,cur_e,evaluations); }

        for (long long it = 0; it < iterations; it++) {
            double frac = (double)it / (double)iterations;
            double cyc = frac * 5.0 - (int)(frac * 5.0);
            /* Energy scale is ~5 per 16-cycle, so temperature in energy units. */
            double temp = 60.0 * pow(0.002, cyc);
            int i = rnd_int(m), j = rnd_int(m);
            if (i == j) continue;
            int a = edge_u[i], b = edge_v[i], c = edge_u[j], d = edge_v[j];
            if (a == c || a == d || b == c || b == d) continue;
            int x1,y1,x2,y2;
            if (rnd_int(2)) { x1=a; y1=c; x2=b; y2=d; }
            else            { x1=a; y1=d; x2=b; y2=c; }
            if (x1==y1 || x2==y2) continue;
            if (has_edge[x1][y1] || has_edge[x2][y2]) continue;
            if ((x1==x2 && y1==y2) || (x1==y2 && y1==x2)) continue;

            int old_iu=edge_u[i], old_iv=edge_v[i], old_ju=edge_u[j], old_jv=edge_v[j];
            edge_u[i]=x1<y1?x1:y1; edge_v[i]=x1<y1?y1:x1;
            edge_u[j]=x2<y2?x2:y2; edge_v[j]=x2<y2?y2:x2;
            rebuild_adj();

            long long nc4 = count_cycles(4,0), nc8 = count_cycles(8,0), nc16 = count_cycles(16,0);
            /* Only pay for capped c32 near the feasible region. Outside it,
             * assign the cap, the worst penalty, which still pushes search
             * toward c4=c8=0. */
            long long nc32c = (nc4==0 && nc8<=2) ? count_cycles(32, c32cap_limit)
                                                  : c32cap_limit;
            evaluations++;
            double new_e = energy(nc4, nc8, nc16, nc32c);
            double delta = new_e - cur_e;
            if (delta <= 0 || rnd_double() < exp(-delta/temp)) {
                c4=nc4; c8=nc8; c16=nc16; c32c=nc32c; cur_e=new_e;
                if (cur_e < best_energy) {
                    best_energy = cur_e;
                    checkpoint(c4,c8,c16,c32c,cur_e,evaluations);
                }
                if (lex_less(c4,c8,c16,c32c,best_c4,best_c8,best_c16,best_c32cap)) {
                    best_c4=c4; best_c8=c8; best_c16=c16; best_c32cap=c32c;
                }
                if (c4==0 && c8==0 && cur_e <= best_energy + 400.0)
                    archive_add(c4,c8,c16,c32c,cur_e);
                if (c4==0 && c8==0 && c16==0 && c32c==0) {
                    fprintf(stderr, "COUNTEREXAMPLE CANDIDATE n=%d eval=%lld\n", n, evaluations);
                    checkpoint(c4,c8,c16,c32c,cur_e,evaluations);
                }
            } else {
                edge_u[i]=old_iu; edge_v[i]=old_iv;
                edge_u[j]=old_ju; edge_v[j]=old_jv;
                rebuild_adj();
            }
        }
        fprintf(stderr, "n=%d restart %d done best_energy=%.2f best=(%lld,%lld,%lld,%lld) archive=%d eval=%lld\n",
                n, r, best_energy, best_c4, best_c8, best_c16, best_c32cap,
                archive_size, evaluations);
        fflush(stderr);
    }

    /* Exact uncapped c32 for archived graphs, dual winner selection. */
    int winner = -1, winner_e = -1;
    double winner_e_score = 1e100;
    for (int i = 0; i < archive_size; i++) {
        memcpy(edge_u, archive[i].eu, sizeof(int)*m);
        memcpy(edge_v, archive[i].ev, sizeof(int)*m);
        rebuild_adj();
        archive[i].c32 = count_cycles(32, 0);
        if (winner < 0 || lex_less(archive[i].c4,archive[i].c8,archive[i].c16,archive[i].c32,
                                   archive[winner].c4,archive[winner].c8,archive[winner].c16,archive[winner].c32))
            winner = i;
        double score = 5.0*archive[i].c16 + 50.0*log10(1.0+(double)archive[i].c32);
        if (archive[i].c4==0 && archive[i].c8==0 && score < winner_e_score) {
            winner_e_score = score; winner_e = i;
        }
    }
    if (winner < 0) { fprintf(stderr, "empty archive\n"); return 1; }

    clock_gettime(CLOCK_MONOTONIC, &t1);
    double elapsed = (t1.tv_sec-t0.tv_sec) + (t1.tv_nsec-t0.tv_nsec)/1e9;

    ArchiveEntry *w = &archive[winner];
    memcpy(edge_u, w->eu, sizeof(int)*m);
    memcpy(edge_v, w->ev, sizeof(int)*m);
    rebuild_adj();
    long long dfs4 = count_cycles_dfs(4,0), dfs8 = count_cycles_dfs(8,0);
    long long dfs16 = count_cycles_dfs(16,0), dfs32 = count_cycles_dfs(32,0);

    printf("{\n");
    printf("  \"n\": %d, \"seed\": %lld, \"restarts\": %d, \"iterations_per_restart\": %lld, \"c32_cap\": %lld,\n",
           n, seed, restarts, iterations, c32cap_limit);
    printf("  \"evaluations\": %lld, \"archive_size\": %d, \"elapsed_seconds\": %.3f,\n",
           evaluations, archive_size, elapsed);
    printf("  \"best_energy\": %.4f,\n", best_energy);
    printf("  \"best_lex_capped\": {\"4\": %lld, \"8\": %lld, \"16\": %lld, \"32_capped\": %lld},\n",
           best_c4, best_c8, best_c16, best_c32cap);
    printf("  \"counts\": {\"4\": %lld, \"8\": %lld, \"16\": %lld, \"32\": %lld},\n",
           w->c4, w->c8, w->c16, w->c32);
    printf("  \"counts_dfs_c\": {\"4\": %lld, \"8\": %lld, \"16\": %lld, \"32\": %lld},\n",
           dfs4, dfs8, dfs16, dfs32);
    printf("  \"edges\": [");
    for (int i=0;i<m;i++) printf("%s[%d, %d]", i?", ":"", w->eu[i], w->ev[i]);
    printf("]");
    if (winner_e >= 0 && winner_e != winner) {
        ArchiveEntry *we = &archive[winner_e];
        printf(",\n  \"energy_winner\": {\"score\": %.4f, \"counts\": {\"4\": %lld, \"8\": %lld, \"16\": %lld, \"32\": %lld}, \"edges\": [",
               winner_e_score, we->c4, we->c8, we->c16, we->c32);
        for (int i=0;i<m;i++) printf("%s[%d, %d]", i?", ":"", we->eu[i], we->ev[i]);
        printf("]}");
    }
    printf("\n}\n");
    return 0;
}
