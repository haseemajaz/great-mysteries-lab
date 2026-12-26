/* Exact MaxCut optimum by Gray-code enumeration.
   Great Mysteries Lab, directed by Muhammad Haseem Ajaz, AI assistance
   from Muse (Meta AI) declared.
   Input on stdin: n m then m lines i j. Output: optimum count.
   Gray code flips one vertex at a time, cut updated from neighbours. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    int n, m;
    if (scanf("%d %d", &n, &m) != 2) return 1;
    int *deg = calloc(n, sizeof(int));
    int *adj = calloc((size_t)n * 64, sizeof(int));
    for (int e = 0; e < m; e++) {
        int i, j;
        if (scanf("%d %d", &i, &j) != 2) return 1;
        adj[i * 64 + deg[i]++] = j;
        adj[j * 64 + deg[j]++] = i;
    }
    long long total = 1LL << n;
    int *x = calloc(n, sizeof(int));
    int cut = 0, best = 0;
    long long count = 1;
    for (long long a = 1; a < total; a++) {
        int v = __builtin_ctzll(a); /* bit flipped in Gray code */
        int same = 0;
        for (int k = 0; k < deg[v]; k++) if (x[adj[v * 64 + k]] == x[v]) same++;
        cut += 2 * same - deg[v];
        x[v] ^= 1;
        if (cut > best) { best = cut; count = 1; }
        else if (cut == best) count++;
    }
    printf("%d %lld\n", best, count);
    return 0;
}
