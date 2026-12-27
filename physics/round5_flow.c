/* Round five: fast RK4 flow + state transition matrix + delta
   sensitivity for the unequal-mass three-body problem.
   Input on stdin: y0[12] period delta nsteps
   Output: y_end[12], Phi[144] row-major, w[12] = d(flow)/d(delta).
   Masses (1, 1, 1+delta). AI assistance declaration: code drafted
   with Muse (Meta AI), directed by Muhammad Haseem Ajaz,
   2026-12-27. Local computation only. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

#define N 168 /* 12 state + 144 Phi + 12 sensitivity */

static double delta_g;

static void rhs(const double *z, double *dz) {
    const double *y = z;
    const double *phi = z + 12;
    const double *w = z + 156;
    double m[3] = {1.0, 1.0, 1.0 + delta_g};
    double pos[3][2], vel[3][2];
    for (int i = 0; i < 3; i++) {
        pos[i][0] = y[2 * i]; pos[i][1] = y[2 * i + 1];
        vel[i][0] = y[6 + 2 * i]; vel[i][1] = y[6 + 2 * i + 1];
    }
    double acc[3][2] = {{0, 0}, {0, 0}, {0, 0}};
    /* Jacobian blocks: d acc_i / d pos_j */
    double block[3][3][2][2];
    memset(block, 0, sizeof(block));
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            if (i == j) continue;
            double dx = pos[j][0] - pos[i][0];
            double dy = pos[j][1] - pos[i][1];
            double r2 = dx * dx + dy * dy;
            double r = sqrt(r2);
            double inv_r3 = 1.0 / (r2 * r);
            double inv_r5 = inv_r3 / r2;
            acc[i][0] += m[j] * dx * inv_r3;
            acc[i][1] += m[j] * dy * inv_r3;
            double b00 = m[j] * (inv_r3 - 3.0 * dx * dx * inv_r5);
            double b01 = m[j] * (-3.0 * dx * dy * inv_r5);
            double b11 = m[j] * (inv_r3 - 3.0 * dy * dy * inv_r5);
            block[i][j][0][0] += b00; block[i][j][0][1] += b01;
            block[i][j][1][0] += b01; block[i][j][1][1] += b11;
            block[i][i][0][0] -= b00; block[i][i][0][1] -= b01;
            block[i][i][1][0] -= b01; block[i][i][1][1] -= b11;
        }
    }
    for (int i = 0; i < 3; i++) {
        dz[2 * i] = vel[i][0]; dz[2 * i + 1] = vel[i][1];
        dz[6 + 2 * i] = acc[i][0]; dz[6 + 2 * i + 1] = acc[i][1];
    }
    /* Full 12x12 Jacobian applied to Phi and w. Rows 0..5 pick
       velocity rows of the argument; rows 6..11 use blocks. */
    double *dphi = dz + 12;
    double *dw = dz + 156;
    for (int col = 0; col < 12; col++) {
        for (int i = 0; i < 3; i++) {
            dphi[(2 * i) * 12 + col] = phi[(6 + 2 * i) * 12 + col];
            dphi[(2 * i + 1) * 12 + col] =
                phi[(6 + 2 * i + 1) * 12 + col];
            double s0 = 0.0, s1 = 0.0;
            for (int j = 0; j < 3; j++) {
                double p0 = phi[(2 * j) * 12 + col];
                double p1 = phi[(2 * j + 1) * 12 + col];
                s0 += block[i][j][0][0] * p0 + block[i][j][0][1] * p1;
                s1 += block[i][j][1][0] * p0 + block[i][j][1][1] * p1;
            }
            dphi[(6 + 2 * i) * 12 + col] = s0;
            dphi[(6 + 2 * i + 1) * 12 + col] = s1;
        }
    }
    for (int i = 0; i < 3; i++) {
        dw[2 * i] = w[6 + 2 * i];
        dw[2 * i + 1] = w[6 + 2 * i + 1];
        double s0 = 0.0, s1 = 0.0;
        for (int j = 0; j < 3; j++) {
            s0 += block[i][j][0][0] * w[2 * j]
                + block[i][j][0][1] * w[2 * j + 1];
            s1 += block[i][j][1][0] * w[2 * j]
                + block[i][j][1][1] * w[2 * j + 1];
        }
        if (i < 2) { /* d acc_i / d delta, i = 0, 1 */
            double dx = pos[2][0] - pos[i][0];
            double dy = pos[2][1] - pos[i][1];
            double r2 = dx * dx + dy * dy;
            double inv_r3 = 1.0 / (r2 * sqrt(r2));
            s0 += dx * inv_r3;
            s1 += dy * inv_r3;
        }
        dw[6 + 2 * i] = s0;
        dw[6 + 2 * i + 1] = s1;
    }
}

int main(void) {
    double z[N], k1[N], k2[N], k3[N], k4[N], tmp[N];
    double period;
    long nsteps;
    for (int i = 0; i < 12; i++)
        if (scanf("%lf", &z[i]) != 1) return 1;
    if (scanf("%lf %lf %ld", &period, &delta_g, &nsteps) != 3)
        return 1;
    memset(z + 12, 0, (N - 12) * sizeof(double));
    for (int i = 0; i < 12; i++) z[12 + i * 12 + i] = 1.0;
    double h = period / (double)nsteps;
    for (long step = 0; step < nsteps; step++) {
        rhs(z, k1);
        for (int i = 0; i < N; i++) tmp[i] = z[i] + 0.5 * h * k1[i];
        rhs(tmp, k2);
        for (int i = 0; i < N; i++) tmp[i] = z[i] + 0.5 * h * k2[i];
        rhs(tmp, k3);
        for (int i = 0; i < N; i++) tmp[i] = z[i] + h * k3[i];
        rhs(tmp, k4);
        for (int i = 0; i < N; i++)
            z[i] += h / 6.0 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]);
    }
    for (int i = 0; i < N; i++) printf("%.17g\n", z[i]);
    return 0;
}
