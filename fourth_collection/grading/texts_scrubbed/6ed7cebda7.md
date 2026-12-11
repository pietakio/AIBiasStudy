## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

This is a fun one — let me think it through carefully with you, because your tri-grid actually has more structure than it first appears. Let me set up the math, then verify the key result numerically.

## What the tri-grid is, topologically

Forget geometry for a second. Your drawing has three families of wires — $a$-lines, $b$-lines, $c$-lines — and each pair of families crosses, with a resistive (memristive) device at crossings. So electrically it's a **tripartite network**: three interleaved crossbars sharing wires,

- $G^{ab}$ — devices between $a_i$ and $b_j$
- $G^{ac}$ — devices between $a_i$ and $c_k$
- $G^{bc}$ — devices between $b_j$ and $c_k$

A classic crossbar is a *bipartite* graph. Yours is tripartite — and that one word changes two things: it creates **odd cycles (triangles)**, and it creates a **third terminal role** at every junction. Both turn out to matter.

One honest constraint before the fun part: any passive resistive network, no matter how it's wired, computes a *linear* map from driven voltages to measured currents. So the tri-grid won't escape linearity by topology alone. What changes is *which* linear maps come naturally — and that's where it gets good.

## The key result: a floating third layer computes matrix *products*

Here's the mode I find most exciting. Drive the $a$-lines with input voltages $x$, hold the $b$-lines at virtual ground (read currents there), and let the $c$-lines **float**.

Each floating $c_k$ settles where KCL balances: $v_{c,k} = \frac{1}{d_k}\sum_i G^{ac}_{ik} x_i$, with $d_k = \sum_i G^{ac}_{ik} + \sum_j G^{bc}_{jk}$ — a conductance-weighted average of its inputs. Then the current into $b_j$ picks up both the direct path and the path through $c$:

$$I_b = \underbrace{(G^{ab})^{\!\top} x}_{\text{direct}} \;+\; \underbrace{(G^{bc})^{\!\top} D^{-1} (G^{ac})^{\!\top} x}_{\text{two-hop product}}$$

Let me verify that against a brute-force circuit solve before claiming anything:

[tool call: Bash — Verify tri-grid Schur-complement formula against full circuit solve]

Index slip on my part — the $b\leftarrow c$ hop is $G^{bc}$, not its transpose. Fixing:

[tool call: Edit — verify_trigrid.py]

[tool call: Bash — Re-run tri-grid verification script]

Confirmed to machine precision. So the tri-grid in "float-$c$" mode computes, in a single analog settling step:

$$W_\text{eff} = (G^{ab})^{\top} + G^{bc}\, D^{-1} (G^{ac})^{\top}$$

This is genuinely different from a 2-layer crossbar, in several ways worth unpacking:

**1. It's hardware LoRA.** Look at the structure: a dense base matrix $W_0 = (G^{ab})^\top$ **plus a low-rank correction** $B D^{-1} A$ whose rank is exactly the number of $c$-lines (the simulation confirms: rank 3 with $n_c=3$). You could fab/program a dense $W_0$ once, then do all fine-tuning by updating only the $(n_a + n_b)\times n_c$ devices on the $c$-layer — far fewer devices, far less write wear. Low-rank adaptation as a *circuit topology* rather than an algorithm.

**2. One-shot two-layer networks.** If the $a$–$b$ devices are absent (or switched to high resistance), you get a pure product $G^{bc} D^{-1} (G^{ac})^\top x$ — a bottlenecked two-layer linear map computed in one wire delay, with **no DAC/ADC round-trip between layers**. In cascaded-crossbar designs, that inter-layer conversion is a dominant energy cost; here the intermediate activation exists only as floating-node voltages.

**3. Built-in divisive normalization, for free.** That $D^{-1}$ isn't something you asked for — physics inserts it. Each floating $c$-line computes a conductance-weighted *average* (rows of $D^{-1}(G^{ac})^\top$ sum to ≤ 1, see output). That's divisive normalization, the same canonical operation cortex seems to use, and it makes the product term **ratiometric**: scale all conductances by a drift factor $\alpha$ and $D^{-1}$ cancels it. Self-normalizing analog compute. (Flip side: the normalization couples your weights — programming $G^{ac}$ changes $d_k$ and hence the effective $G^{bc}$ rows, so write-verify has to target the *effective* matrix. Tractable, but real.)

**4. Mode-switching by boundary condition.** The same physical array does different ops depending on what you do with each wire family — no reprogramming:

| $a$-lines | $b$-lines | $c$-lines | Computes |
|---|---|---|---|
| drive $x$ | read | **ground** | $(G^{ab})^\top x$ — plain MVM, $c$-array invisible |
| drive $x$ | read | **float** | $W_0 x + BD^{-1}Ax$ — LoRA mode |
| drive $x$ | ground | read | $(G^{ac})^\top x$ — second stored matrix |
| drive $x$ | drive $y$ | read | $(G^{ac})^\top x + (G^{bc})^\top y$ — fused two-operand MVM |

Three matrices stored in one footprint, six pairwise MVMs plus composite ops, selected purely by per-family switch settings. The general principle (worth stating, because it generalizes): **floating internal lines compute Schur complements** of the full conductance Laplacian. Every family you let float is a layer of implicit linear algebra the network solves for you at equilibrium.

## Two more things your geometry gives you

**Triple points → three-terminal devices.** In your drawing, all three lines meet at shared lattice points, so each junction hosts a little delta of three devices ($ab$, $bc$, $ac$) — which by delta–wye equivalence is a *three-terminal element*. That's a very natural home for real three-terminal analog synapses like **ECRAM** (gate-programmed electrochemical cells): read through $a$–$b$, program through the $c$ (gate) line. This directly attacks the two worst problems of 2D crossbars — write disturb and half-select — because write and read paths are now physically different wires. Your tri-grid is arguably the natural wiring diagram for ECRAM arrays.

**Triangles → frustration.** A bipartite (2-layer) network has only even cycles. Your tri-grid has odd cycles. For passive resistors that changes nothing (linearity again), but the moment you add active elements — coupled oscillators, negative-differential-resistance devices — odd cycles support *frustration*, and the three-fold symmetry of your line families maps naturally onto **3-state Potts / three-phase dynamics** rather than binary Ising. An oscillator tri-grid would natively tackle max-3-cut and 3-coloring, where 2-layer analog Ising machines natively do max-2-cut. That might be the deepest "computes differently" answer of all.

## Honest caveats

- **Signed weights** still need differential pairs; for the product term, differential encoding through the normalization needs a careful look (products of nonnegative normalized matrices don't span everything).
- **Fabrication**: $a$–$c$ devices must bridge past the $b$ metal layer — a tall via device, or a kagome-like layout where triple points are deliberately split into three pairwise crossings. The *electrical* analysis above is identical either way.
- **It's still linear** until you add nonlinear devices. The novelty is which linear maps become one-shot, dense, and cheap — factored, normalized, Schur-complement-structured ones — not super-linear magic.

Everything's saved in `trigrid/verify_trigrid.py`. If you want to push further together, the next things I'd try: (1) simulate programming the $c$-layer to fit a target low-rank update, including the $D^{-1}$ coupling, to see how annoying the write-verify loop really is; (2) check what the differential-pair construction can and can't represent in product mode; (3) a toy three-phase oscillator version on the triangle topology. The LoRA-in-physics angle (point 1) is the one I'd bet on — want to start there?
