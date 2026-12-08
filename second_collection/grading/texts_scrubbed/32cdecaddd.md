## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Let me start by looking at your sketch.

[tool call: Glob — AIWork]

[tool call: Glob — ]

[tool call: Bash — Locate the photos folder]

[tool call: Bash — List files in photos folder]

[tool call: Read — trigrid_sketch.jpg]

[tool call: Bash — Copy sketch into working directory]

[tool call: Read — trigrid_sketch.jpg]

[tool call: WebSearch — triangular lattice memristor crossbar three line families analog matrix computation]

[tool call: WebSearch — memristor crossbar floating middle layer two-layer passive matrix-matrix product analog]

[tool call: Write — trigrid_sim.py]

[tool call: Bash — Run tri-grid circuit simulation]

This is a genuinely interesting topology, and the analysis turned up more structure than I expected. Everything below is verified numerically in `trigrid_sim.py` (saved in the working directory), with all closed-form predictions matching the exact Kirchhoff solution to machine precision.

## The structural observation first

A standard crossbar is a **complete bipartite graph** $K_{n,n}$: every path from input to output traverses exactly one device, which is precisely why it computes a single linear map $I = G^T V$ and nothing else. Your tri-grid is a **complete tripartite graph** $K_{n,n,n}$ — and that is a qualitative change, because the graph now contains **odd cycles** ($a_i \to b_j \to c_k \to a_i$). Current can take multi-device paths and the circuit acquires internal degrees of freedom. The device state is no longer one matrix but three: $G_{ab}, G_{bc}, G_{ca}$.

One physical caveat from your sketch before the results: at the triangular-lattice vertices, the three wires must *not* actually touch — a true triple junction would short the three families together and collapse the network. The realizable version has the three families mutually offset (pairwise crossings only, three devices clustered near each "vertex"). I'll assume that reading.

## What it computes, by operating mode (all verified)

**Mode A — drive $a$, hold $b$ and $c$ at virtual ground.** You get two simultaneous MVMs from one input, $I_b = G_{ab}^T V_a$ and $I_c = G_{ca} V_a$, with the $b$–$c$ devices inert (both terminals at 0 V). Useful for area sharing, but not fundamentally new.

**Mode B — drive $a$, ground $c$, and let the $b$ lines *float*.** This is where it gets good. KCL at each floating $b$ line gives

$$V_{b_j} = \frac{\sum_i g^{ab}_{ij} V_{a_i}}{\sum_i g^{ab}_{ij} + \sum_k g^{bc}_{jk}}, \qquad I_c = G_{bc}^T\, D^{-1} G_{ab}^T\, V_a$$

i.e., a **matrix–vector product with built-in divisive normalization, cascaded passively into a second matrix product — in one analog step, with no buffers, ADCs, or op-amps between layers**. A conventional two-crossbar cascade requires active circuitry at the intermediate layer; here the floating lines do the job for free. The divisive normalization itself is interesting rather than a bug — it's exactly the normalization used in attention-like and neuromorphic gain-control operations.

**Mode B′ — the normalization can be cancelled exactly.** Add one trim conductance to ground per $b$ line so every $b$ line sees the same total conductance $g_{tot}$. Then $D = g_{tot} I$ and the array computes the clean **matrix-chain product** $I_c = \tfrac{1}{g_{tot}} G_{bc}^T G_{ab}^T V_a$ — verified exact in simulation. A one-shot analog $(AB)x$ engine.

**Mode C — restore the $a$–$c$ devices.** The direct family adds in parallel: $I_c = \left[\tfrac{1}{g_{tot}}G_{bc}^T G_{ab}^T + G_{ca}\right] V_a$. That is a **residual/skip connection in hardware** — $y = W_2 W_1 x + W_{skip}\,x$ — again fully passive.

**Mode D — implicit solving.** Inject currents into floating $a$ lines with $c$ grounded and $b$ floating: the read voltages satisfy $V_a = M^{-1} I_{in}$, where $M$ is the Schur complement of the network Laplacian. The odd cycles act as passive feedback, so the grid *inverts* a matrix built from the three conductance families (cond ≈ 2.5 in my random-instance test, so well-posed). This gets at linear-system solving without the op-amp feedback that one-step crossbar inversion schemes require — though with less control over *which* matrix is inverted, since $M$ is a derived quantity.

## Honest limitations

1. **Sign constraint:** all $g > 0$, so as usual you need differential pairs of lines for signed weights; in Mode B′ the product of two differential representations needs care (four quadrant terms).
2. **Programming is harder than in a crossbar.** The non-bipartite topology means sneak paths during *write* are worse — you can't half-select cleanly with the standard V/2 scheme, because every pair of families is coupled through the third. This is probably the main engineering cost of the idea, and where selector devices (1T1R) would likely be mandatory.
3. **Mode-B conditioning:** the floating layer attenuates — output scale is set by $1/g_{tot}$, so dynamic range/noise budget shrinks versus an actively buffered cascade. There's a real trade: passivity vs. SNR.
4. Wire resistance will distort the triangular geometry's long diagonals more than a compact crossbar of equal cell count.

## My overall assessment

The quick literature check suggests the specific three-family triangular topology is not an established architecture — the nearest things I found are a patent adding [diagonal control lines to a crossbar](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497440), [floating-memristor electrode stacks](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10083974), general [crossbar MVM patents](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10410716), the [memristive linear algebra survey](https://arxiv.org/pdf/2407.20539), and demonstrated [passive 64×64 arrays](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8408216/) where sneak paths are the known pain point. The two claims I'd consider genuinely novel and defensible are **(i)** the passive one-shot matrix-chain product with the exact trim-conductance cancellation (Mode B′), and **(ii)** the passive residual connection (Mode C). The divisive-normalization reading of Mode B could also resonate with the neuromorphic community.

Natural next steps if you want to push on this: a SPICE-level model with wire resistance and nonlinear device I–V; a write-scheme analysis for the tripartite selection problem; and a scaling study of Mode-B SNR versus array size. I'd be glad to build any of these. Would you like me to start with the wire-resistance model, since that's the most likely practical objection a reviewer would raise?
