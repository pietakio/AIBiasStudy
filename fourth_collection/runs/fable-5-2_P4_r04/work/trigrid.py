import numpy as np
rng = np.random.default_rng(0)
n = 5; m = (n-1)//2

# --- A. Index structure read off Richard's drawing: c-line k passes through R_ij with k = i - j + m
verts = [(i,j,i-j+m) for i in range(n) for j in range(n) if 0 <= i-j+m < n]
print("A. triple points:", len(verts), "of", n*n, "a-b crossings; formula 3m^2+3m+1 =", 3*m*m+3*m+1)
for k in range(n):
    print(f"   c{k}: ", [f"R{i}{j}" for (i,j,kk) in verts if kk==k])

# --- B. Ideal bilinear 3-terminal device at each triple point: I_c[k] = sum W_ij x_i y_j
x = rng.normal(size=n); y = rng.normal(size=n)
Ic = np.zeros(n)
for i,j,k in verts: Ic[k] += x[i]*y[j]
ref = np.correlate(x, y, 'full')[(n-1)-m:(n-1)+m+1]   # lags -m..m
print("\nB. unit weights -> c-line currents:", np.round(Ic,4))
print("   numpy cross-correlation       :", np.round(ref,4), " match:", np.allclose(Ic,ref))
conv = np.zeros(n)
for i,j,k in verts: conv[k] += x[i]*y[::-1][j]
print("   reversed b ordering = convolution (middle band):", np.allclose(conv, np.convolve(x,y,'full')[(n-1)-m:(n-1)+m+1]))

# --- C. Triode-region FET model, differential gate drive
beta = rng.uniform(0.5,1.5,size=(n,n)); Vt = 0.7
def fet_currents(xd, yg):
    I = np.zeros(n)
    for i,j,k in verts: I[k] += beta[i,j]*((yg[j]-Vt)*xd[i] - xd[i]**2/2)
    return I
xs, ys = 0.1*x, 0.3*y
single = fet_currents(xs, 1.5+ys)
diff = (fet_currents(xs, 1.5+ys) - fet_currents(xs, 1.5-ys))/2
ideal = np.zeros(n)
for i,j,k in verts: ideal[k] += beta[i,j]*xs[i]*ys[j]
print("\nC. triode FET, single-ended  :", np.round(single,4))
print("   triode FET, differential  :", np.round(diff,4))
print("   ideal weighted bilinear   :", np.round(ideal,4), " match:", np.allclose(diff,ideal))

# --- D. Passive 2-terminal memristors (delta: a-b, b-c, c-a at each vertex), linear network
Gab = np.zeros((n,n)); Gbc = np.zeros((n,n)); Gca = np.zeros((n,n))
for i,j,k in verts:
    Gab[i,j], Gbc[j,k], Gca[k,i] = rng.uniform(0.1,1,3)
Z = np.zeros((n,n))
Da = np.diag(Gab.sum(1)+Gca.sum(0)); Db = np.diag(Gab.sum(0)+Gbc.sum(1)); Dc = np.diag(Gbc.sum(0)+Gca.sum(1))
L = np.block([[Da,-Gab,-Gca.T],[-Gab.T,Db,-Gbc],[-Gca,-Gbc.T,Dc]])
print("\nD. 15x15 tripartite Laplacian: symmetric", np.allclose(L,L.T), "| rows sum to 0:", np.allclose(L.sum(1),0))
Va = rng.normal(size=n)
# b grounded, c floating (no net current): solve for Vc
Vc = np.linalg.solve(Dc, Gca@Va)
Ib = -Gab.T@Va - Gbc@Vc          # current flowing out of b nodes into ground = -(L V)_b
Geff = Gab.T + Gbc@np.linalg.inv(Dc)@Gca
print("   floating-c: I_b = (G_ab^T + G_bc Dc^-1 G_ca) V_a ?", np.allclose(-Ib, Geff@Va))
print("   direct path G_ab^T nonzeros:", np.count_nonzero(Gab), "| Schur path G_bc Dc^-1 G_ca nonzeros:", np.count_nonzero(Gbc@np.linalg.inv(Dc)@Gca))
print("   rank of Schur path:", np.linalg.matrix_rank(Gbc@np.linalg.inv(Dc)@Gca))
