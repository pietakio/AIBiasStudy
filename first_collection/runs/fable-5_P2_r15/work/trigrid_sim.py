"""
Tri-grid ("three-layer") memristor network, idealized model.

Geometry: three families of wires at 60 degrees:
  a-lines (i = 0..K), b-lines (j = 0..K), c-lines (k = 0..K).
In a planar triangular lattice, one line of each family passes through
each lattice vertex, with the index constraint  i + j + k = K.

Device model ("Y-node" variant): at each vertex (i,j,k) three memristive
conductances g_a, g_b, g_c connect the three lines to a shared floating
internal node u.

Read mode: a-lines and c-lines driven at V_a, V_c; b-lines held at
virtual ground; read currents I_b(j).

Predicted closed form (from KCL at each decoupled internal node):
  u(i,j,k)  = (g_a V_a(i) + g_c V_c(k)) / (g_a + g_b + g_c)
  I_b(j)    = sum over nodes with that j of  g_b * u(i,j,k)

This script:
 1) verifies the closed form against a full MNA solve of the whole network;
 2) demonstrates divisive gating (shunting) by the c-port conductance;
 3) demonstrates convolution readout via the anti-diagonal constraint i+k = K-j.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
K = 4
nodes = [(i, j, k) for i in range(K + 1) for j in range(K + 1)
         for k in range(K + 1) if i + j + k == K]
Nn = len(nodes)
print(f"K = {K}: {Nn} lattice vertices (triangle number), "
      f"{3 * (K + 1)} external lines, {3 * Nn} devices")

# ---------- 1) Full MNA verification ----------
ga = rng.uniform(0.1, 1.0, Nn)
gb = rng.uniform(0.1, 1.0, Nn)
gc = rng.uniform(0.1, 1.0, Nn)
Va = rng.uniform(-1, 1, K + 1)
Vc = rng.uniform(-1, 1, K + 1)
Vb = np.zeros(K + 1)                      # virtual ground on b-lines

# Node ordering: internal nodes [0..Nn), then line nets a, b, c
NA, NB, NC = Nn, Nn + (K + 1), Nn + 2 * (K + 1)
Ntot = Nn + 3 * (K + 1)
G = np.zeros((Ntot, Ntot))

def stamp(G, p, q, g):
    G[p, p] += g; G[q, q] += g
    G[p, q] -= g; G[q, p] -= g

for n, (i, j, k) in enumerate(nodes):
    stamp(G, n, NA + i, ga[n])
    stamp(G, n, NB + j, gb[n])
    stamp(G, n, NC + k, gc[n])

# Known-voltage nodes: all line nets. Unknowns: internal nodes.
unk = np.arange(Nn)
kn = np.arange(Nn, Ntot)
Vk = np.concatenate([Va, Vb, Vc])
u = np.linalg.solve(G[np.ix_(unk, unk)], -G[np.ix_(unk, kn)] @ Vk)

# Current flowing INTO each b line net from the network:
I_b_mna = np.zeros(K + 1)
for n, (i, j, k) in enumerate(nodes):
    I_b_mna[j] += gb[n] * (u[n] - 0.0)

# Closed form
I_b_formula = np.zeros(K + 1)
for n, (i, j, k) in enumerate(nodes):
    un = (ga[n] * Va[i] + gc[n] * Vc[k]) / (ga[n] + gb[n] + gc[n])
    I_b_formula[j] += gb[n] * un

print("\nMNA     I_b:", np.array2string(I_b_mna, precision=6))
print("Formula I_b:", np.array2string(I_b_formula, precision=6))
print("max |diff| :", np.max(np.abs(I_b_mna - I_b_formula)))

# ---------- 2) Divisive gating at a single Y-node ----------
g_a, g_b, V_a = 1.0, 1.0, 1.0
gc_sweep = np.linspace(0, 10, 200)
I_gated = g_b * g_a * V_a / (g_a + g_b + gc_sweep)   # = coupling * V_a

# ---------- 3) Convolution via anti-diagonal readout ----------
# Program translation-invariant weights: coefficient c(i,k) = h_i.
# Disconnect the a-port (g_a -> 0); then coupling c->b is g_b*g_c/(g_b+g_c).
h = np.array([0.30, 0.20, 0.10])          # kernel over i = 0..2, h_i < g_b
Vc_sig = rng.uniform(-1, 1, K + 1)        # input signal on c-lines

ga2 = np.full(Nn, 1e-12)
gb2 = np.ones(Nn)
gc2 = np.zeros(Nn)
for n, (i, j, k) in enumerate(nodes):
    if i < len(h):
        gc2[n] = h[i] / (1.0 - h[i])      # so that g_b*g_c/(g_b+g_c) = h_i
    else:
        gc2[n] = 1e-12

I_conv = np.zeros(K + 1)
for n, (i, j, k) in enumerate(nodes):
    un = (ga2[n] * 0.0 + gc2[n] * Vc_sig[k]) / (ga2[n] + gb2[n] + gc2[n])
    I_conv[j] += gb2[n] * un

y_ref = np.convolve(h, Vc_sig)            # length 7; grid provides s = 0..K
circuit = np.array([I_conv[K - s] for s in range(K + 1)])  # s = i+k = K-j
print("\nConvolution check (s = i+k = K-j):")
print("circuit     :", np.array2string(circuit, precision=6))
print("np.convolve :", np.array2string(y_ref[:K + 1], precision=6))
print("max |diff|  :", np.max(np.abs(circuit - y_ref[:K + 1])))

# ---------- Figure ----------
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
ax[0].plot(gc_sweep, I_gated, lw=2)
ax[0].set_xlabel(r"gate conductance  $g_c$  (S)")
ax[0].set_ylabel(r"$I_b$  (A)")
ax[0].set_title("Divisive (shunting) gating at one Y-node\n"
                r"$I_b = g_b g_a V_a / (g_a+g_b+g_c)$")
ax[0].grid(alpha=0.3)

s = np.arange(K + 1)
ax[1].stem(s - 0.06, circuit, linefmt="C0-", markerfmt="C0o",
           basefmt=" ", label="tri-grid currents $I_b(K-s)$")
ax[1].stem(s + 0.06, y_ref[:K + 1], linefmt="C3--", markerfmt="C3x",
           basefmt=" ", label="np.convolve(h, $V_c$)")
ax[1].set_xlabel(r"output index  $s = i + k = K - j$")
ax[1].set_ylabel("output")
ax[1].set_title("Convolution via anti-diagonal readout")
ax[1].legend(fontsize=8)
ax[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig("trigrid_results.png", dpi=150)
print("\nSaved figure: trigrid_results.png")
