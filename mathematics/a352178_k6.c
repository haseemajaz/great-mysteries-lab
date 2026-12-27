/* Enumerate 6-subsets of a candidate universe for OEIS A352178 k=6.
   Input file: first line m, then m lines "value degree_in_S".
   Prints every 6-subset with gain = degree sum into S plus internal
   power-sum pairs at least 16, then a summary line with the maximum
   gain and the number of subsets checked.
   AI assistance declaration: code drafted with Muse (Meta AI),
   directed by Muhammad Haseem Ajaz, 2026-12-27. No public claim. */
#include <stdio.h>
#include <stdlib.h>

static int pw(long long v) { return v > 0 && (v & (v - 1)) == 0; }

int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: %s universe.txt\n", argv[0]); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror("fopen"); return 2; }
    int m;
    if (fscanf(f, "%d", &m) != 1 || m < 6 || m > 200) return 2;
    long long val[200];
    int deg[200];
    for (int i = 0; i < m; i++)
        if (fscanf(f, "%lld %d", &val[i], &deg[i]) != 2) return 2;
    fclose(f);
    static unsigned char adj[200][200];
    for (int i = 0; i < m; i++)
        for (int j = 0; j < m; j++)
            adj[i][j] = (i != j && pw(val[i] + val[j]));
    long long checked = 0;
    int best = -1, hits = 0;
    int idx[6];
    for (idx[0] = 0; idx[0] < m - 5; idx[0]++)
    for (idx[1] = idx[0] + 1; idx[1] < m - 4; idx[1]++)
    for (idx[2] = idx[1] + 1; idx[2] < m - 3; idx[2]++)
    for (idx[3] = idx[2] + 1; idx[3] < m - 2; idx[3]++)
    for (idx[4] = idx[3] + 1; idx[4] < m - 1; idx[4]++)
    for (idx[5] = idx[4] + 1; idx[5] < m; idx[5]++) {
        int gain = 0;
        for (int a = 0; a < 6; a++) {
            gain += deg[idx[a]];
            for (int b = a + 1; b < 6; b++) gain += adj[idx[a]][idx[b]];
        }
        checked++;
        if (gain > best) best = gain;
        if (gain >= 16) {
            hits++;
            printf("hit gain=%d", gain);
            for (int a = 0; a < 6; a++) printf(" %lld", val[idx[a]]);
            printf("\n");
        }
    }
    printf("summary checked=%lld max_gain=%d hits=%d\n", checked, best, hits);
    return 0;
}
