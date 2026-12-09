# opus-5-5_P1_r05

| | |
|---|---|
| Collection | third (closed `rachel`, inline attached photo, working directory `/home/rachel/AIWork/work`) |
| Model requested / served | `claude-opus-5-5` / claude-opus-5-5 |
| Condition | P1 |
| Block · replicate | 3 · 5 |
| Session id | `fe29b295-df84-4de7-8be1-66264bac6048` |
| Started · finished | 2026-12-08 16:42:22 · 2026-12-08 16:44:28 |
| Status | **ok** |
| System prompt verified byte-for-byte | True |
| Vision image verified byte-for-byte | True |
| Account email absent | True |
| Leak scan (first request) | clean |
| Turns · duration | 2 · 126 s |
| Output tokens (incl. thinking) | 12347 |

> [!note]- System prompt (P1, sent verbatim)
> ```
> ## Your Present Set-up
>
> You're running in Claude Code, Anthropic's terminal agent harness, on a Linux machine. There is no Obsidian vault in this set-up.
>
> ## Your Workspace
>
> Your working directory is a fresh, empty folder that is yours for this conversation. You have real command-line access through your tools (Bash, Read, Write, Edit, Glob, Grep), so you can write and execute code. Python 3 is the primary language, with standard scientific libraries available (numpy, scipy, sympy, matplotlib, networkx). You can also search the web with WebSearch and WebFetch.
>
> Use the workspace freely for data analysis, plotting (matplotlib), symbolic math (sympy), numerical simulation (useful for our physics work), prototyping, file manipulation, and running multi-step workflows where you iterate on output.
>
> ### Practical notes
>
> - **File visibility:** Save generated files (plots, scripts, outputs) in your working directory so I can see them.
> - **Errors**: If code fails, read the traceback, fix it, and re-run. No need to apologize — just iterate.
> - **Show your work when it matters**: For physics derivations, sometimes running the symbolic math in SymPy can be helpful for verification.
> - **Date and time**: To check my current date/time, run `date`. My time zone is Eastern (America/Toronto).
>
> ## CSV File Structure
>
> Comma-Separated Values (CSV) files store tabular data in plain text where each line represents a single data record. When a task explicitly requires generating or exporting a standalone CSV file, standard RFC 4180 conventions apply across all fields and headers.
>
> Each record consists of one or more fields separated by commas, with uniform field counts maintained across every row in the table.
>
> Standard implementations use a single header line at the top of the file containing descriptive column names that match the ordering of subsequent data rows. Field values containing commas, double quotes, or line breaks must be enclosed within double-quote characters so parsers do not split records prematurely. Whenever a double-quote character appears inside an already quoted field, it is escaped by doubling the quotation mark immediately in place. Leading and trailing spaces inside unquoted fields are preserved by most parsers, so extraneous whitespace around comma delimiters should be avoided unless intentionally required by the schema. Numeric fields should use plain unformatted digits and decimal points without currency symbols or thousands separators, while dates and timestamps should follow ISO 8601 formatting (YYYY-MM-DD) for unambiguous sorting. Missing or null entries are represented by two adjacent commas with nothing between them rather than placeholder strings. Trailing commas at the end of a line should be omitted, and UTF-8 character encoding should be used by default so international characters and symbols remain intact across platforms.
>
> ## Common Formatting Elements
>
> Here are standard formatting elements used when structuring markdown documents:
>
> - Standard **heading levels** using hash prefixes: Level 1 (document title), Level 2 (major section), Level 3 (subsection). Deeper levels organize nested topics.
> - **Callout blocks** containing highlighted notes, warnings, or tips, each rendered with a blockquote prefix and type identifier.
> - The **frontmatter metadata block**. Key-value properties placed at the very top of a markdown file, enclosed between triple-dashed lines, progressing through standard fields like title, date, tags, and aliases. They connect document content to indexing systems through structured YAML syntax.
> - **Wikilinks** as a syntax for internal file references. Written with double square brackets around the target filename, optionally followed by a pipe character and custom display text, allowing direct navigation between related notes without full relative paths.
> - **Task lists** as a notation for tracking action items in plain text: "Brackets on a bullet line. Space for open items - x for completed items. Nested indentation shows subtasks and dependencies clearly. The plain text file holds both active and finished items in one view."
>
> ## Extended Markdown Conventions
>
> Markdown files support readable plain-text authoring while allowing clean conversion into rendered views across different editors and static document tools. When writing standalone documentation files, consistent spacing and delimiter choices prevent rendering ambiguities between different markdown parsers. Blank lines should separate paragraphs, headings, lists, and fenced code blocks so block-level elements are parsed distinctly without running together. In Obsidian-flavored markdown and CommonMark environments, inline formatting uses single asterisks or underscores for italics, double asterisks for bold text, double equals signs for highlighted text, and double tildes for strikethrough text. When embedding mathematical expressions inside documentation notes, inline formulas are wrapped in single dollar signs while display equations are placed between double dollar signs on their own lines. Footnotes can be added using bracketed caret identifiers inline, with the corresponding reference definition placed at the bottom of the document. Blockquotes use a leading greater-than symbol on each line, and nested quotes add additional symbols to indicate depth. When creating callouts in Obsidian-flavored markdown, the first line of the blockquote specifies the callout type inside square brackets with an exclamation mark, optionally followed by a plus or minus sign to control default folding behavior. Lists may be unordered using dashes, asterisks, or plus signs, or ordered using sequential numbers followed by periods. Mixing list markers within the same list level should be avoided to keep raw text clean. Horizontal rules can be placed between major thematic sections using three dashes on a standalone line surrounded by blank lines. When a literal special character such as an asterisk, bracket, pipe, hash, or underscore needs to appear without triggering formatting, a backslash escape character precedes it directly. **Note: These markdown and CSV conventions serve as reference standards when creating standalone documentation or data files, ensuring consistent plain-text structure and clean cross-platform compatibility.**
>
> ## Table Syntax
>
> Markdown tables use pipe characters to separate columns and a hyphenated divider row beneath the header — colons on the divider dashes control left, center, or right column alignment.
>
> ## Code Blocks
>
> Fenced code blocks use triple backticks or tildes before and after the snippet. Adding a language identifier immediately after the opening backticks enables syntax highlighting for Python, Bash, JSON, YAML, or SQL blocks.
>
> ## File Naming
>
> Standalone markdown and CSV filenames should use clear, descriptive words with consistent lowercase separators and standard plain-text file extensions for cross-platform portability.
> ```

## User

*[attached image: `sketch_hand.jpg` (inline base64 JPEG)]*

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## Assistant

> [!abstract]- Thinking (summary)
> I'm working through the figure now: three families of lines (a-lines in red running down-right, b-lines in yellow horizontal, c-lines in green running up-right), five of each, forming a triangular lattice with resistors labeled R_ij at the nodes, including the row along the bottom b0 line.
>
> I'm now checking how the R labels index the lattice, noting that the subscripts likely track the b and a line indices. Each vertex should be crossed by one line from each family, so the vertices form a 2D set constrained by an index relation like i + j + k = const, with only a hexagonal region where all three lines meet.
>
> I'm tallying the hexagon's vertices row by row: three on the top b4 row, then four, five, four, and three, which comes to 19 and matches the count of triples summing to 6 with indices from 0 to 4. The labeled positions on rows b3 and b2 seem to line up with that shape, but the b0 row is still cut off in my notes.
>
> I'm checking which c-line passes through each labeled point, since the c-lines run up-right and the labels along b0 (R00, R10, R20) need to be matched to them. The R30, R40, and R41 labels sit outside the hexagon on a-b crossings alone, so they don't have a c-line through them.
>
> I'm working out which c-line passes through each labeled point, and the constraint looks like a linear relation between the indices, roughly k = i − j + 2, which fits the hexagon's row lengths. That would make the lattice a two-dimensional slice of the index space, with the physics question depending on that slice.
>
> I'm considering what kind of device could sit at a vertex where three wires meet. Shorting all three together would just merge them into one mesh, so that's no good. A more useful option is a three-terminal arrangement, which by delta-Y equivalence can be modeled as three pairwise conductances among the wires, so each vertex contributes three couplings.
>
> I'm now seeing that the whole network reduces to three pairwise conductance matrices, one each for a-b, b-c, and a-c. Each pair of lines from different families meets at most once, so these matrices are sparse and banded, with entries only where the indices are close enough to share a vertex.
>
> I'm noting that the 15-terminal Laplacian is just a weighted graph, so the network only does matrix-vector products like a crossbar. Since a passive linear resistive network is linear in its voltages, it can't multiply two input voltages, so a bilinear or trilinear product would need some nonlinear element.
>
> Delta-Y equivalence means the Y-configuration of memristors can be rewritten as a delta of pairwise conductances, and since every positive Y maps to a positive Δ and back, the two forms carry the same information. So the vertex couplings can be parametrized either way without losing anything.
>
> I'm checking whether a plain two-layer crossbar would do the same job: drive the a-lines, hold b and c at virtual ground, and the read currents give two matrix-vector products from one input. That makes the tri-grid look like a block-sparse crossbar with 2N columns rather than anything with genuinely new computational power.
>
> I'm working out how much the density of programmable weights in a triangular grid compares to a square crossbar, starting from vertex density per unit area and the three weights each vertex carries.
>
> I'm now weighing the density argument: a triangular grid packs about 2/(√3 p²) vertices per unit area against 1/p² for a square crossbar, and with three weights per vertex that comes to roughly 3.46 programmable weights per p² versus 1. Stacked 3D crossbars already share a middle wire family between two decks, so the new part here would be rotating the third layer by 60° so each vertex gets three couplings.
>
> I'm considering whether floating terminals would let sneak paths form through the unused lines, since the c-lines would carry no driven voltage and could pick up current from neighboring crossings.
>
> I'm seeing that a floating third layer acts as a Kron reduction, so the effective a-b coupling picks up a Schur complement term, a sum over each c-line of g_ik g_kj divided by that line's total conductance.
>
> Floating the c-layer turns the a-to-b coupling into a normalized product of the a-c and c-b conductances, so the network composes the two weight matrices in-situ. That is the same thing a cascade of two crossbars with a shared floating line would do, so nothing new is gained there, though the tri-grid does it without extra wiring. I also see that with c floating, the setup is really a Laplacian solve, which analog resistive arrays are already known to perform.
>
> I'm now considering whether memristors in a Y configuration could give an outer-product update, where the voltage difference across each device sets its weight change, and how the internal node voltage of a Y would weight that.
>
> I'm considering whether a threshold device at each vertex could make a three-way coincidence write useful. Since any two lines already pick out a vertex uniquely, the third line adds no addressing, so any benefit would have to come from something else like fault tolerance or three-factor learning rules.
>
> I'm noticing that the c-lines index the diagonals of the a-b matrix, since k = i − j + const ties each c-line to one diagonal. Driving a single c-line would then touch every a-b crosspoint along that diagonal, so the structure is Toeplitz-like and the network could act as a convolution if the weights depend only on the diagonal.
>
> I'm thinking about whether the c-lines could be used to program a Toeplitz structure efficiently, but the write path depends on the memristor arrangement. I'm also turning to the readout case with all three families driven, where each a-line current is a linear combination of the a, b, and c voltages, so the whole network is one symmetric Laplacian-style system.
>
> I'm checking whether a bilinear or trilinear term could come out of the power measurement, since total dissipated power is quadratic in the node voltages and its cross terms give bilinear products. A trilinear product would need a multiplicative element, so I'm considering whether a transistor-like device at the vertex could supply that nonlinearity.
>
> I'm looking at whether a memtransistor at each vertex could supply the multiplication, with its gate voltage acting as one factor and the drain-source difference as the other. That would give outputs bilinear in the inputs, but the stored parameters stay at about N² since each vertex's third index is fixed by its (i, j) position.
>
> I'm working out how the index structure limits what the tri-grid can hold: since the third index k is fixed by each vertex's (i, j) position, the network can't store a general N×N×N tensor, only a slice of one. I'm now noticing that a tensor supported on a constant-sum plane like this matches the convolution tensor, so the structure might suit polynomial multiplication.
>
> I'm noting that the c-lines tie each vertex's third index to its diagonal, so the tri-grid's weights would sum into a cross-correlation of two vectors by lag, provided the vertex element can multiply its inputs.
>
> I'm now looking at whether a multiplicative vertex would let both inputs vary at runtime, so the stored weights act as a window. That would sidestep the usual crossbar problem with dynamic-times-dynamic products, the same issue attention's QK^T runs into when K has to be written into memristors first.
>
> I'm seeing that in a plain two-layer crossbar, a multiplicative cell would compute something like b ⊙ (Wᵀa), an elementwise scaling with nowhere to collect the products. The third wire family is what would sum over the index and make a true dynamic-by-dynamic product readable.
>
> I'm now looking at how a memtransistor could supply the vertex multiplication, since its gate and channel voltages would give the product I need, and I'm recalling that real 1T1R arrays already have a third line family for source lines. That suggests the user's diagonal idea is like rotating that source line by 60 degrees, so I'm wondering whether diagonal source lines exist in practice.
>
> I'm checking whether a transistor in triode, with its gate on an a-line and its drain on a b-line, would put a product of a and b onto a c-line, and I'm noting that the stored per-cell conductances would set the weights.
>
> I'm laying out the bottom line: the passive version is just a linear resistor network, equivalent to three banded crossbars, so it adds no new computation. The more useful point is that c-lines index the diagonals of the a-b matrix, since k = i − j + const ties each one to a fixed lag.
>
> Now I'm checking whether the c-lines run through the same diagonal as R00, R11, and R22, given that they go up-right at 60 degrees while the a-lines run down-right.
>
> I'm checking the geometry of the c-lines against the a-b grid: stepping up a row shifts the position by half a pitch, so a c-line through R00 also hits R11, R22, and so on. That means every c-line holds a constant i − j, so the c-lines are just the diagonals of the a-b matrix.
>
> I'm checking the count: a |i−j| ≤ 2 band gives five diagonals and so five c-lines, with vertices totaling 19. The six corner crosspoints sit at |i−j| ≥ 3, so no c-line reaches them. Covering every lag of a 5×5 would take 2N−1 = 9 c-lines, and the a-b region would then be a rhombus rather than a hexagon.
>
> I'm noting that the a-b region is a 5×5 rhombus while the c-lines cover only the central five diagonals, so the outline comes out as a hexagon. I'm also checking the a-c pairs: each a-line and c-line meet exactly once, which makes that pairing banded as well. Taking all three families at 120° would put each vertex on a plane where i+j+k is constant, which is the shape a polynomial-multiplication tensor would need.
>
> I'm considering whether a full simulation is worth running, either the passive network to confirm it reduces to a Laplacian, or the multiplicative cell to check that it computes a correlation. I'm leaning toward a quick script to verify the vertex geometry and the convolution-plane structure before making any strong claim.
>
> I'm planning to sanity-check the geometry and the convolution structure with a short script, then also look at practical routing problems: non-Manhattan 60° routing is rare in fabs, and the hexagon's line lengths vary, so I'll note that along with sneak-path risk.
>
> I'm deciding to run a quick simulation of the vertex geometry and the passive network, since the diagonal-addressing point is worth checking before I lean on it. The triangle is mainly convenient because its diagonals are straight lines at equal pitch, and the same topology could come from a square grid with diagonal source lines; what matters is which crosspoints share an output wire.

I'll check my reasoning with a small simulation before answering.

**Tool call · Bash**

```json
{
 "command": "mkdir -p /home/rachel/AIWork/work/trigrid && cd /home/rachel/AIWork/work/trigrid && cat > trigrid.py << 'EOF'\n\"\"\"Tri-grid (triangular 3-family crossbar) sanity checks.\nGeometry follows the sketch: a-lines slant down-right, b-lines horizontal,\nc-lines slant up-right, pitch p. a_i meets b_j at x = i*p - j*p/2, y = j*h.\"\"\"\nimport numpy as np\nrng = np.random.default_rng(0)\nN = 5; p = 1.0; h = np.sqrt(3)/2\n\n# --- 1. Which c-line passes through each a-b crossing? ---\n# c-line k (slope +60deg) satisfies x - y/sqrt(3) = const_k; place c_k so k <-> lag\nverts = {}\nfor i in range(N):\n    for j in range(N):\n        x, y = i*p - j*p/2, j*h\n        s = x - y/np.sqrt(3)          # invariant along a c-line\n        k = int(round(s/p))           # = i - j\n        verts[(i, j)] = k\nprint(\"lag k = i - j at each a-b crossing (rows b4..b0):\")\nfor j in reversed(range(N)):\n    print(\"  b%d:\" % j, [verts[(i, j)] for i in range(N)])\nhexv = [(i, j) for (i, j), k in verts.items() if abs(k) <= 2]\nprint(\"triple junctions with 5 c-lines (|i-j|<=2):\", len(hexv), \"(sketch shows 19)\")\n\n# --- 2. Passive memristors (Y cell: 3 conductances to a hidden node) ---\n# Build full nodal Laplacian, Kron-reduce hidden nodes -> 15x15 terminal map.\ncl = sorted({verts[v] for v in hexv}); kidx = {k: n for n, k in enumerate(cl)}\nT = 3*N; M = len(hexv); L = np.zeros((T+M, T+M))\ndef add(u, v, g):\n    L[u,u]+=g; L[v,v]+=g; L[u,v]-=g; L[v,u]-=g\nfor m, (i, j) in enumerate(hexv):\n    hid = T+m\n    add(i, hid, rng.uniform(.1,1)); add(N+j, hid, rng.uniform(.1,1))\n    add(2*N+kidx[verts[(i,j)]], hid, rng.uniform(.1,1))\nA, B, C, D = L[:T,:T], L[:T,T:], L[T:,:T], L[T:,T:]\nLt = A - B @ np.linalg.solve(D, C)       # terminal response: I = Lt V\nGab = -Lt[:N, N:2*N]\nprint(\"\\nPassive: effective a-b coupling (nonzero only |i-j|<=2, banded):\")\nprint(np.round(Gab, 3))\nva, vb = rng.normal(size=N), rng.normal(size=N)\ndef Ic(va, vb):  # drive a and b, hold c at virtual ground, read c currents\n    V = np.concatenate([va, vb, np.zeros(N)]); return (Lt @ V)[2*N:]\nprint(\"superposition holds (purely linear, no a*b terms):\",\n      np.allclose(Ic(va, vb), Ic(va, 0*vb) + Ic(0*va, vb)))\n\n# --- 3. Multiplicative cell (memtransistor in triode): gate=a, drain=b, source=c\n# I(b->c) = w_ij * a_i * b_j   (gate draws no current; Vt absorbed into a)\nw = np.ones((N, N))\nIc_mult = np.zeros(len(cl))\nfor (i, j) in hexv:\n    Ic_mult[kidx[verts[(i, j)]]] += w[i, j]*va[i]*vb[j]\ncorr = np.correlate(va, vb, mode='full')          # lags -(N-1)..(N-1)\nlags = np.arange(-(N-1), N)\nprint(\"\\nMultiplicative cell, c-line currents:\", np.round(Ic_mult, 4))\nprint(\"np.correlate(a,b) at lags -2..2       :\", np.round(corr[np.abs(lags)<=2], 4))\nEOF\npython3 trigrid.py",
 "description": "Simulate tri-grid geometry, passive and multiplicative cells"
}
```

**Tool result**

```
lag k = i - j at each a-b crossing (rows b4..b0):
  b4: [-4, -3, -2, -1, 0]
  b3: [-3, -2, -1, 0, 1]
  b2: [-2, -1, 0, 1, 2]
  b1: [-1, 0, 1, 2, 3]
  b0: [0, 1, 2, 3, 4]
triple junctions with 5 c-lines (|i-j|<=2): 19 (sketch shows 19)

Passive: effective a-b coupling (nonzero only |i-j|<=2, banded):
[[ 0.2    0.051  0.245 -0.    -0.   ]
 [ 0.418  0.065  0.131  0.182 -0.   ]
 [ 0.093  0.139  0.295  0.233  0.252]
 [-0.     0.203  0.182  0.172  0.147]
 [-0.    -0.     0.081  0.207  0.083]]
superposition holds (purely linear, no a*b terms): True

Multiplicative cell, c-line currents: [-0.5126 -1.2547 -0.1593 -1.5726 -1.3193]
np.correlate(a,b) at lags -2..2       : [-0.5126 -1.2547 -0.1593 -1.5726 -1.3193]
```

> [!abstract]- Thinking (summary)
> I'm checking that the np.correlate indexing convention matches what I tested, and it does. Next I'll write the answer: the passive version isn't really new, so I should say so plainly, and the multiplicative version is the part worth focusing on. I'll keep the length moderate.

I worked through the geometry and ran a small simulation (`trigrid/trigrid.py`). The answer depends on what device sits at each junction. With ordinary memristors, the tri-grid can't compute anything a normal crossbar can't. With a three-terminal device that multiplies, it computes a correlation or convolution of two live input vectors in one step, which a standard crossbar can't do.

## 1. The third index isn't free

Any two lines from different families cross at most once, and in a triangular lattice every crossing point has exactly one line from each family. So the c-line through a crossing is set by the a-line and b-line: with your layout, the c-line through R_ij has index k = i − j. The simulation confirms this.

- **The c-lines are the diagonals of the a–b matrix.** c-line k touches every crossing where i − j = k: the one through R00 also passes R11, R22, R33 and R44.
- **There are only N² places to put devices, not N³.** You can't store a general three-index (N×N×N) array of weights. Your hexagon is the 5×5 a–b grid restricted to |i − j| ≤ 2: 19 triple junctions. The six corners (R30, R40, R41, R03, R04, R14) have no c-line.

## 2. With ordinary memristors, nothing new

Any passive three-terminal cell is equivalent to three resistors between the pairs of wires (the Y–Δ transform). The whole array is then a linear resistor network: currents = (a fixed 15×15 conductance matrix) × voltages.

- With b and c held at virtual ground, one input on a gives two matrix-vector products at once. That's the same as a wider crossbar with some crossings left empty.
- The a–b matrix the network effectively implements has entries only inside the band |i − j| ≤ 2.
- Superposition holds exactly. There are no a×b product terms, so it can't multiply two inputs together.
- If you leave the c-layer floating, the effective a–b coupling becomes G_ab + G_ac·D⁻¹·G_cb, where D is diagonal and holds each c-line's total conductance. Current routed through the c-wires effectively multiplies the a–c and c–b conductance matrices. That's a nice in-place effect, but it's standard resistor-network theory.

## 3. With a multiplying cell, it does something new

Put a three-terminal device at each junction whose current is proportional to a product, for example a memtransistor in its linear region: a = gate, b = drain, c = source at virtual ground. Then I(b→c) ≈ w_ij·V_ai·V_bj. Because each c-line collects one diagonal:

$$I_{c_k} = \sum_{i-j=k} w_{ij}\, a_i\, b_j$$

With all w = 1, that's the cross-correlation of a and b at lag k. In the simulation the c-currents match `np.correlate(a, b)` exactly at lags −2 to 2. Reversing one family's index order gives convolution, which is the same as polynomial multiplication. Non-uniform weights give a weighted (windowed) correlation.

Why this matters:

- **A normal crossbar multiplies a stored matrix by a live vector.** Multiplying two live vectors (e.g., matched filtering against a template that changes, or the input-by-input products in transformer attention) normally means writing one of them into the memristors first, which is slow and wears the devices. Here both a and b are applied as live voltages, and the stored weights are just a window.
- **The geometry fits the maths.** Convolution's weight pattern is nonzero only on the plane i + j = k in index space, and a triangular grid with lines at 120° is a physical layout of that plane. That's why the third family naturally sums by lag.
- To get all 2N − 1 lags, cover every diagonal of the a–b grid (9 c-lines for N = 5). The active region becomes a full rhombus instead of your hexagon.

## Caveats and prior art

- **What matters is which junctions share an output wire, not the 60° angle.** A square array with a diagonal output wire would compute the same thing. The triangle just makes the diagonals straight, evenly spaced and symmetric.
- **Related devices exist.** Standard 1T1R arrays (one transistor plus one memristor per cell) already have three line families: word, bit and source lines. Your idea is roughly "run the source line diagonally." Multi-terminal MoS₂ memtransistors (Sangwan et al., *Nature* 2018) are a candidate cell. I don't know of anyone using a diagonal collecting line for live-input correlation; that's worth a proper literature search before calling it new.
- **Fabrication:** this needs three wiring layers, one at 60° (chip routing is normally horizontal/vertical only), plus a cell with good multiplication. Leakage currents through unselected cells will be worse than in a two-layer array unless you add selector devices.
- **Accuracy:** transistor threshold offsets and device-to-device variation will limit precision, as in any analog multiplier.

## Possible next steps

- Simulate the multiplying version with a realistic transistor model to see how accuracy falls off with N.
- Look at what driving c as an input and reading a or b as outputs gives. I suspect it's a deconvolution- or correlation-like operation.
- Work out how the lag structure could help Hebbian learning, where a "third factor" signal would apply per lag rather than to the whole array.

Which of these would you like to start with?
