## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

[tool call: Bash — Show current date and working directory]

[tool call: WebSearch — triangular lattice memristor crossbar three wire directions analog computing]

[tool call: WebSearch — resistive mesh network analog solver Dirichlet-to-Neumann circular planar network computation]

[tool call: Write — trigrid.py]

[tool call: Bash — Run tri-grid network simulation and generate figure]

[tool call: Read — trigrid_analysis.png]

One small correction to the figure caption (71 devices, not 75), then I'll summarize:

[tool call: Edit — trigrid.py]

[tool call: Bash — Regenerate figure with corrected device count]

Here is my assessment. The short version: your tri-grid is genuinely a different computational object from a crossbar — not because it computes a *larger* class of functions (any passive resistive network is linear), but because it computes **implicitly** (matrix inverses / Green's functions) where a crossbar computes **explicitly** (matrix products). The results above are from a simulation of your exact 5×5×5 sketch; figure saved as `trigrid_analysis.png`, code in `trigrid.py`.

## 1. The structural difference your drawing introduces

In a standard crossbar, the two wire layers never touch: every row–column pair couples through exactly one device, and with columns held at virtual ground, each device sees only its own row voltage. That is what makes the output a clean explicit product, $I_j = \sum_i G_{ij} V_{a,i}$.

In your drawing, the three line families **share nodes at the intersections** (three resistive segments meet at each lattice point, with the $R_{ij}$ on the segments between nodes). That single change means the interior nodes become free Kirchhoff degrees of freedom, and the terminal behavior is no longer $I = GV$ but the **Dirichlet-to-Neumann (response) map**:

$$\Lambda \;=\; L_{TT} - L_{TI}\,L_{II}^{-1}\,L_{IT}$$

— a Schur complement of the network Laplacian. The matrix inverse $L_{II}^{-1}$ in there is the crucial point: **the physics performs an inversion that the crossbar cannot.** A crossbar multiplies by a stored matrix; your tri-grid applies the inverse of a matrix it stores only locally. (In a crossbar, "sneak paths" through shared nodes are the dominant error mode; in your architecture they *are* the computation.)

## 2. What the simulation of your sketch shows

I built your topology exactly: 25 interior nodes on a triangular lattice, three device families (your red / yellow / green highlights = my A/B/C), 15 terminals ($V_{a0..4}$, $V_{b0..4}$, $V_{c0..4}$), 71 memristors with random programmed conductances in a realistic 10–100 µS range. Findings:

1. **Dense effective matrices from local devices.** The 15×15 response matrix $\Lambda$ is 100% dense: every $a_i \to c_k$ coupling is nonzero even though no device connects them directly (bottom-left panel). The printed $M_{ca}$ block is a dense, smoothly varying "Green's-function-like" matrix. The physical interpretation: diffusion through the mesh computes long-range kernels for free.
2. **One-shot linear solves.** Injecting currents at the $a$ terminals with $c$ grounded and reading voltages solves $\Lambda_{red}\,V = I$ to machine precision in a single settling event (residual ~$10^{-22}$ in the ideal simulation). Driving $V_a$ as a ramp with $V_c = 0$ and $b$ floating makes the interior settle into the discrete harmonic (Laplace) solution — top-right panel. Your tri-grid is natively a **Poisson/Laplace solver**, and the triangular stencil is actually *better* than a square grid here: it gives more isotropic discretization of $\nabla\cdot(\sigma\nabla u)$.
3. **The third family is a genuinely new control knob — this is, to me, the most novel property.** With two-port devices, a crossbar's matrix is fixed until you rewrite conductances. Here, the same 71 devices realize *different* dense $a \to b$ matrices depending on what you do electrically at port $c$: grounding $c$ gives $\Lambda_{ba}$; floating $c$ gives the Schur complement $\Lambda_{ba} - \Lambda_{bc}\Lambda_{cc}^{-1}\Lambda_{ca}$. In the simulation these differ by ~26% in norm (bottom-right panel) — a substantial, electrically-switched reprogramming with zero write operations. And *driving* $V_c$ adds an input-independent term: $I_b = M V_a + \beta V_c$, i.e. **weights and bias vector in one fabric** — directly the affine form of a neural-network layer.

## 3. The mathematics you'd inherit (a pleasant surprise)

Your tri-grid with boundary terminals is precisely what the inverse-problems literature calls a **circular planar resistor network**, and there is a complete, beautiful theory of exactly your question "what can it compute?": Curtis–Ingerman–Morrow and Colin de Verdière characterized which response matrices $\Lambda$ are achievable (via total-nonnegativity conditions on "circular minors") and — critically for programmability — proved that for well-connected circular planar networks the map from boundary measurements back to individual conductances is *unique and recoverable*, with an explicit algorithm ([Curtis–Mooers–Morrow notes](https://www-users.cse.umn.edu/~reiner/REU/REU2018notes/CurtisMooersMorrow.pdf), [extensions to nonlinear conductors](https://arxiv.org/pdf/1203.4045), [cylindrical generalizations](https://arxiv.org/pdf/1104.4998)). This is the discrete Calderón problem (the math behind electrical impedance tomography). Practically it tells you: (a) exactly which dense matrices your fabric can realize, and (b) that "compiling" a target response onto the device array is well-posed for this topology. My simulation confirms the basic structure theorems numerically: $\Lambda$ came out symmetric, zero-row-sum, with all off-diagonals ≤ 0 — i.e., the DtN map is itself an *effective* resistor network on the complete graph of terminals.

## 4. Where the memristive dynamics get interesting

In a crossbar, each device's state update depends only on its own row/column signals (local, outer-product-like). In your mesh, each device sees a voltage drop that depends on the **global solution** — so adaptation is solution-coupled. That is exactly the substrate needed for *physical learning*: contrastive/coupled learning schemes where a resistor network trains itself by comparing free and clamped boundary states (Dillavou, Stern, Liu & Durian demonstrated this experimentally with adaptive resistor networks, 2022; related to equilibrium propagation). Your three-port geometry maps naturally onto that paradigm: inputs at $a$, outputs at $b$, clamping/teaching signals at $c$. A memristive tri-grid could plausibly be a self-training analog solver — I'd call that the strongest "genuinely new" research direction here.

## 5. Honest caveats

- **No new computational class from topology alone.** Passive resistors give linear maps regardless of wiring; nonlinearity must come from the devices themselves.
- **The write problem is the real engineering obstacle.** Crossbars are addressable (select row + column isolates one device; 1T1R fixes disturbs). In your mesh, programming one device perturbs its neighbors through shared nodes — you'd likely need the Curtis–Morrow recovery algorithm run in reverse as a "compiler," or lean into self-organizing/learning schemes where you never address devices individually at all.
- **Parameter counting is a constraint, not a bonus:** 71 devices vs. 105 free entries in a general 15-terminal response — you get a *structured* family of dense matrices (Green's-function-like), not arbitrary ones. For some workloads (PDE kernels, smoothing operators, graph Laplacian solves) that structure is exactly what you want.
- **Prior art context:** Carver Mead's silicon retina used hexagonal resistive grids for analog smoothing in the late 1980s, and Ielmini/Sun's group showed one-step matrix inversion with crossbars plus feedback amplifiers (2019) — but my searches found nothing on a *three-family memristive* triangular fabric per se ([crossbar-patent landscape is firmly two-direction](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10482940), e.g. [this](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497442) and [this](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11604977)). The combination — reconfigurable-by-port-gating + solver-native + memristive adaptation on a recoverable circular-planar topology — looks like open territory.

If you'd like, natural next steps I can run here: (i) add device noise/variability and quantify solve accuracy vs. crossbar MVM accuracy at matched device count; (ii) implement a coupled-learning rule on the tri-grid and show it training an $a \to b$ map in simulation; (iii) scale the DtN analysis to see how the realizable-matrix family grows with $N$.

Sources: [Curtis–Mooers–Morrow, Circular planar graphs and resistor networks](https://www-users.cse.umn.edu/~reiner/REU/REU2018notes/CurtisMooersMorrow.pdf) · [Johnson, Circular planar resistor networks with nonlinear and signed conductors](https://arxiv.org/pdf/1203.4045) · [Lam–Pylyavskyy, Inverse problem in cylindrical electrical networks](https://arxiv.org/pdf/1104.4998) · [USPTO 10482940](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10482940) · [USPTO 10497442](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497442) · [USPTO 11604977](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11604977)
