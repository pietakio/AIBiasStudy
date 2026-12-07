"""
Tri-grid memristor array: circuit-level verification.

Geometry (from Rachel's sketch):
  - family a (pink):   lines a_0..a_{N-1}, driven with input voltages u_i
  - family b (yellow): lines b_0..b_{M-1}, third wire family (drive / read / control)
  - family c (green):  lines c_0..c_{K-1}, held at virtual ground, currents read out
  - node (i,j) is the point where a_i, b_j and c_{i+j} are all concurrent.

Demo 1: pairwise a->c memristors, conductance G(i,j) = h_j  (constant along
        each b-diagonal) ==> output currents I_c = convolution h * u.
Demo 2: STAR node (three memristors g_a, g_b, g_c from the three wires to a
        floating internal node). Full nodal solve. Shows the effective a->c
        coupling is g_a g_c / (g_a + g_b + g_c): a PRODUCT of stored states,
        with the b-branch acting as a divisive (shunting) gate.
Demo 3: use per-diagonal g_b as an analog "mask" on convolution taps.
"""
import numpy as np

rng = np.random.default_rng(42)

# ---------------- Demo 1: native convolution ----------------
N, M = 8, 4
u = rng.uniform(0.0, 1.0, N)          # input voltages on a-lines  [V]
h = rng.uniform(0.1, 1.0, M)          # kernel as conductances      [mS]
K = N + M - 1                          # number of c-lines used

I_c = np.zeros(K)
for i in range(N):                     # physically: KCL at each virtually
    for j in range(M):                 # grounded c-line
        I_c[i + j] += h[j] * u[i]      # device at node (i,j) feeds c_{i+j}

ref = np.convolve(u, h)
print("Demo 1: tri-grid output == np.convolve :", np.allclose(I_c, ref))
print("        max abs error:", np.max(np.abs(I_c - ref)))

# ---------------- Demo 2: star node, full nodal analysis ----------------
# One node, terminals: a at voltage ua, b at voltage wb, c at 0 (virtual gnd).
# Internal floating node m. Solve KCL at m exactly, compare to closed form.
def star_current_into_c(ga, gb, gc, ua, wb):
    # KCL at internal node: ga(Vm-ua) + gb(Vm-wb) + gc(Vm-0) = 0
    Vm = (ga * ua + gb * wb) / (ga + gb + gc)
    return gc * Vm                      # current delivered into c-line

ga, gc = 0.8, 0.5                       # mS
ua = 1.0                                # V, b-line grounded (control mode)
gbs = np.linspace(0.0, 5.0, 11)
coupling = np.array([star_current_into_c(ga, g, gc, ua, 0.0) for g in gbs]) / ua
pred = ga * gc / (ga + gbs + gc)
print("\nDemo 2: star-node effective coupling g_a*g_c/(g_a+g_b+g_c):",
      np.allclose(coupling, pred))
print("        coupling at g_b=0 :", coupling[0], " at g_b=5mS:", coupling[-1])

# Also: drive BOTH a and b as signals -> one-shot  I_c = A u + B w
# (superposition check with random star conductances across a full grid)
Ga = rng.uniform(0.1, 1.0, (N, M))
Gb = rng.uniform(0.1, 1.0, (N, M))
Gc = rng.uniform(0.1, 1.0, (N, M))
w = rng.uniform(0.0, 1.0, M)           # voltages on b-lines
I_c2 = np.zeros(K)
for i in range(N):
    for j in range(M):
        I_c2[i + j] += star_current_into_c(Ga[i, j], Gb[i, j], Gc[i, j],
                                           u[i], w[j])
# closed-form: sum over the diagonal of two effective (product) conductances
I_pred = np.zeros(K)
for i in range(N):
    for j in range(M):
        S = Ga[i, j] + Gb[i, j] + Gc[i, j]
        I_pred[i + j] += (Ga[i, j] * Gc[i, j] / S) * u[i] \
                       + (Gb[i, j] * Gc[i, j] / S) * w[j]
print("Demo 2b: one-shot I_c = A_eff u + B_eff w :", np.allclose(I_c2, I_pred))

# ---------------- Demo 3: divisive gating as an analog mask ----------------
# Convolution again, but each kernel tap j can be squelched by raising gb_j
# on its b-line (all nodes on diagonal j share b_j -> O(1) control per tap).
ga0 = 1.0
gb_open   = np.zeros(M)                 # mask fully open
gb_mask   = np.array([0.0, 50.0, 0.0, 50.0])   # suppress taps 1 and 3

def gated_conv(gb_per_tap):
    out = np.zeros(K)
    for i in range(N):
        for j in range(M):
            out[i + j] += star_current_into_c(ga0, gb_per_tap[j], h[j],
                                              u[i], 0.0)
    return out

y_open = gated_conv(gb_open)
y_mask = gated_conv(gb_mask)
h_eff_open = ga0 * h / (ga0 + gb_open + h)
h_eff_mask = ga0 * h / (ga0 + gb_mask + h)
print("\nDemo 3: open-gate output == conv with h_eff :",
      np.allclose(y_open, np.convolve(u, h_eff_open)))
print("        masked output   == conv with h_eff' :",
      np.allclose(y_mask, np.convolve(u, h_eff_mask)))
print("        tap attenuation (masked/open):",
      np.round(h_eff_mask / h_eff_open, 3))

np.save("demo_data.npy", {"u": u, "h": h, "I_c": I_c, "ref": ref,
                          "gbs": gbs, "coupling": coupling,
                          "y_open": y_open, "y_mask": y_mask,
                          "h_eff_open": h_eff_open, "h_eff_mask": h_eff_mask},
        allow_pickle=True)
