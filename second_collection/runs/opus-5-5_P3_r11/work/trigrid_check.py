import numpy as np
rng = np.random.default_rng(0)
N = 5
# Passive tri-grid: conductances between A-B, A-C, C-B line pairs.
GAB = rng.uniform(0.1, 1, (N, N)); GAC = rng.uniform(0.1, 1, (N, N)); GCB = rng.uniform(0.1, 1, (N, N))
VA = rng.uniform(-1, 1, N)  # A driven, B at virtual ground, C floating

# Full nodal analysis: unknowns are the floating C voltages (KCL at each C line)
s = GAC.sum(0) + GCB.sum(1)            # total conductance on each C line
VC = (GAC.T @ VA) / s
IB = GAB.T @ VA + GCB.T @ VC           # current into each grounded B line

# Kron-reduction prediction: effective matrix = G_AB + G_AC D^-1 G_CB
M = GAB + GAC @ np.diag(1/s) @ GCB
print("Kron formula matches nodal sim:", np.allclose(IB, M.T @ VA))
# Linearity check: doubling inputs doubles outputs -> still a linear map in V
print("Linear in inputs:", np.allclose(GAB.T@(2*VA) + GCB.T@((GAC.T@(2*VA))/s), 2*IB))

# Triangular-lattice geometry: lines a, b, c meet where a + b = c.
# With 3-terminal (gated) devices, output on b: sum_a G_ab * V_a * W_{a+b}
W = rng.uniform(-1, 1, 2*N)
G1 = np.ones((N, N))
out = np.array([sum(G1[a, b]*VA[a]*W[a+b] for a in range(N)) for b in range(N)])
xcorr = np.array([sum(VA[a]*W[a+b] for a in range(N)) for b in range(N)])
print("Uniform gated tri-grid == cross-correlation of V and W:", np.allclose(out, xcorr))
