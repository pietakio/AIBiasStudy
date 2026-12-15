# opus-5-5_P1_r01

| | |
|---|---|
| Collection | col 5 exploratory add-on (custom agent loop, closed `rachel`, `/home/rachel/AIWork/work`) |
| Model requested / served | `anthropic/claude-opus-5.5` / anthropic/claude-opus-5.5 |
| Provider pinned / served | `{'only': ['google-vertex'], 'allow_fallbacks': False}` / Google |
| Condition | P1 |
| Block · replicate | 0 · 1 |
| Generation ids | `gen-1797355150-w8w90UUiWFuAqYB8xftW, gen-1797355275-TBAO0j2gs46k1MMANyfC` |
| Started · finished | 2026-12-15 12:19:10 · 2026-12-15 12:21:46 |
| Status | **ok** |
| System prompt verified byte-for-byte | True |
| Vision image verified byte-for-byte | True |
| Tools schema verified | True |
| Leak scan | clean |
| Turns · duration | 2 · 156 s |
| Output tokens (incl. thinking) | 14452 (thinking: 10365) |

> [!note]- System prompt (P1, sent verbatim)
> ```
> ## Your Present Set-up
>
> You're running in a terminal agent harness on a Linux machine. There is no Obsidian vault in this set-up.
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
> I'm working through how the three-layer memristor crossbar is laid out on the triangular grid, starting with the drawing's three families of lines: the red diagonal "a" lines, the horizontal yellow "b" lines, and the green up-right "c" lines.
>
> Now I'm reading the resistor labels on the grid, checking how the R_ij indices map onto the a and b lines, and trying to work out where the c lines fit in.
>
> I'm working out whether the triple intersections on this grid force each node to sit on one line from each family, which would tie the three indices together with a constraint like i + j + k equal to a constant. The shaded hexagon is filled with triangles, which points toward triple intersections rather than a kagome layout, but I still need to check how the 5-line families fit inside that hexagon.
>
> I'm checking the count: the |i-j|≤2 constraint gives 19 nodes, which matches a side-3 hexagon. The bottom-row labels R30 and R40 seem to sit outside the shaded region, on the extended lines.
>
> I'm checking the outer labels, R30, R40, R41, R04, R03 and R14, which sit past the hexagon's edge, and wondering whether the green c lines reach them. There seem to be faint dashed lines heading up-right near R30 and R40, possibly extending the c lines, but I can't tell yet. The two-index labels make me think the memristors are meant at the a-b intersections.
>
> I'm now asking what sits at a point where three lines meet: a standard crossbar puts a memristor between two wires, but here three wires converge, so it's a three-terminal junction. A linear passive three-terminal resistive network can be represented equivalently as a triangle of three pairwise conductances, or as a star around a central node.
>
> So a passive linear three-terminal junction can be rewritten as three pairwise conductances, which makes the whole grid reduce to three overlapping two-layer crossbars. The catch is that Ohm's law and Kirchhoff's laws are linear in the voltages, so passive elements can only give a weighted sum of inputs, not a true product of two signals. Getting a multiplication out of this would take a nonlinear element.
>
> Now I'm checking the standard crossbar case, where the input voltages on the rows produce column currents that are a weighted sum of the inputs.
>
> I'm working out the Δ-model for the tri-grid: each node carries three pairwise conductances, so with the a and c lines driven and the b lines sensed, the b-line current is a weighted sum G^{ab}V_a plus G^{cb}V_c.
>
> I'm checking whether the a-b connections are effectively full over the hexagon, so each b-line current is a weighted sum of the a and c inputs, with the weights fixed by the node conductances.
>
> I'm weighing whether the three wire layers could stack so that a memristor sits between each pair, with the a-c link having to bypass the b layer somehow.
>
> I'm now considering that the a-c pairs also meet exactly once, so a stacked layout would let each b-line current combine both the a and c inputs in a single step, giving a sum of two matrix-vector products.
>
> I'm considering whether the third family of lines gives anything beyond the obvious, like reading the same array in three directions to get three matrices and their transposes. I'm also checking what happens if the c lines are left floating, since they would then act as internal nodes and change the effective a-b mapping.
>
> If I let the c lines float, they become internal nodes, and the effective a-b mapping picks up a Schur-complement term, G^{ac} D_c^{-1} G^{cb}, which is a matrix product with an inverse. Each floating c line settles to a weighted average of the a and b voltages attached to it.
>
> Next I'm checking what happens if the c lines float: each one acts as a star joining the a and b lines it touches, so the effective a-to-b map picks up a rank-one term per c line. Summed over all c lines, that is a normalized product of the a-c and c-b conductance matrices, which a two-layer linear network would compute in one step. I still need to account for the c lines leaking into other a lines and coupling b lines to each other.
>
> I'm checking what happens when the c lines float and the b lines sit at virtual ground: the effective a-to-b map becomes a direct term plus a product of two conductance matrices, normalized by the diagonal. That's a skip connection with a two-layer linear path, but stacking linear maps still doesn't add expressiveness.
>
> I'm weighing whether the floating c lines give anything beyond what a stacked crossbar already does, since the effect is the same and the result is still linear. Next I'm checking whether a genuinely trilinear term could come from a three-terminal device whose conductance is set by a third input.
>
> I'm considering a three-terminal memtransistor, where the b line acts as a gate that modulates the a-to-c conductance, so each output current would depend on the product of an a input and a b input.
>
> I'm checking whether the weights make this a weighted convolution: if each node's conductance is fixed by its (i, j) pair, the c-line current sums w_ij x_i y_j along an anti-diagonal. With uniform weights that collapses to a plain discrete convolution, and I'm still working out whether the drawing's orientation means the lines index i+j or i-j.
>
> I'm setting up coordinates for the grid now: the a lines run down and to the right, the b lines are horizontal, and I'm working out where each a-b crossing lands as a function of its two indices.
>
> I'm working out the coordinate formula for the grid, where each a-b crossing depends on the horizontal offset of the lines. Checking the drawing, R00 sits on the bottom b line, and I'm tracing the c2 line from its label up-right to see which c index it passes through there.
>
> Checking the c-line index against the node positions, it works out to i − j + 2, so the c-line current becomes a weighted correlation of the two input vectors. With the c lines held at virtual ground, each c-line current is just a weighted sum of the a and b voltages along that line.
>
> I'm settling on the passive case: with only linear resistive junctions, each three-terminal node reduces to pairwise conductances, so the tri-grid is effectively three bipartite crossbars restricted to the geometry, and only two summed matrix-vector products appear on the c lines. The multiplicative behavior I'm after would need a gated three-terminal element instead.
>
> Now I'm noting that the lattice constraint i − j + k = const means the array can only realize tensors supported on a 2D slice of the N³ space, since the planar geometry has just N² nodes. So a gated tri-grid computes a weighted correlation in one step, but cannot cover a general trilinear tensor.
>
> I'm seeing that the triangular grid's node set amounts to a partial Latin square, since each pair of line indices fixes the third, and with straight planar wiring it matches the addition table of the integers, so truncating it gives linear convolution and wrapping it into a torus would give circular convolution.
>
> I'm weighing whether the attention-style bilinear scoring fits here, since that needs every pair of inputs, while this layout only sums along diagonals. I'm also noting that the same three families could serve as gate, input, or output in any role assignment.
>
> Reading a as the output line gives a convolution of the b and c inputs, while reading b or c gives correlations, so the choice of readout line decides which operation the array computes.
>
> I'm weighing the asymmetry of a three-terminal memtransistor, where the gate is not interchangeable with source or drain, so fixing one family as gate breaks the symmetry. I'm considering whether a symmetric multiplicative element could avoid that, using a quadratic nonlinear device and the identity (x+y)² − (x−y)² = 4xy, arranged as a Y-shaped junction with a central node.
>
> I'm turning to the translinear idea: in subthreshold operation a gated device's current is exponential in its gate voltage, so encoding inputs logarithmically would let the element produce a product, in the style of a Gilbert multiplier. I'm also noting that a memristor's state drifts with the current through it, which would make a passive crossbar's weights change during computation.
>
> I'm considering whether a star-shaped junction, with a single central node tied to all three wires through memristors, would behave differently from the Δ arrangement, since it would add an internal node that the planar grid doesn't have.
>
> I'm comparing the star-shaped arrangement to the triangle, and noting that the three-way conductance split is equivalent either way, so it adds nothing new. The more important issue is sneak paths: in a standard crossbar each row-column pair has a single device, but on the tri-grid the a and b lines also interact through the c lines unless those are held at a fixed potential.
>
> I'm checking whether holding every line at a defined potential, through voltage sources or virtual grounds, suppresses sneak paths the way it does in a standard crossbar. On counting, a standard N×N crossbar uses 2N wires and N² devices, while a hexagonal tri-grid with N lines per family has about 3N wires and roughly 9N²/4 weights once each node's three conductances are included.
>
> I'm working out that two matrix-vector products can run at once: driving the a lines and sensing both b and c at virtual ground leaves the b-c junctions with no voltage across them, so they carry no current. That's the same parallelism a standard crossbar already gets from extra columns, so the tri-grid adds packaging rather than new capability. I also want to note a 3D stacking of three wire layers as a possible alternative to the planar layout.
>
> The vertical version is the one that matters here: a, b, and c all meet at the same point, so a direct a–c device would run straight through the b wire. One way around that is to offset the a–c device, but the cleaner option is a vertical three-terminal device, with b as the middle gate and a and c as source and drain above and below, much like a vertical transistor.
>
> I'm working out how the gated pillar at each node contributes to the c-line current: it's a weighted sum over the nodes on that line, with each term set by the stored weight and the b-line gate voltage, scaled by the a-line drive. I'm checking the triode-region expression for that current, which depends on the gate overdrive and the small drain voltage.
>
> I'm working out how the gated pillar's current depends on the stored weight: in triode operation the threshold shift only adds a linear term, so the product coefficient is fixed. To make the weight multiply the product itself, I'd need it stored in the transconductance factor, such as through channel geometry or a programmable channel resistance.
>
> I'm checking the triode-region current with the threshold term, and I'm thinking the weight can live in the channel transconductance rather than the threshold, which would put it in front of the product. Whether that's true depends on the device physics. I'm also considering a quick numerical check of the passive network's linearity and the multiplicative model's correlation against a reference.
>
> I'm writing a short script to check the multiplicative model: the c-line current should come out as a lagged correlation of the a and b inputs over the hexagon's nodes.
>
> I'm now checking the band-shaped hexagon against a full rhombus, which would need nine c lines and give the complete correlation. I'm also setting up a passive nodal-analysis check, driving the a lines with x and the b lines with y, to see whether the c-line current is linear in the inputs and whether any bilinear term appears.
>
> I'm going to verify the passive network's linearity numerically, checking that the cross term I(x,y) − I(x,0) − I(0,y) + I(0,0) vanishes, and compare the floating-c case against the Kron-reduced formula.

**Tool call · Bash**

```json
{
 "command": "mkdir -p trigrid && cd trigrid && cat > trigrid_sim.py << 'EOF'\n\"\"\"\nTri-grid (three-family triangular crossbar) toy model, indexing taken from the sketch:\n  a_i lines (red, down-right), b_j lines (yellow, horizontal), c_k lines (green, up-right).\n  Node at a_i ∩ b_j lies on c_k with k = i - j + 2  (e.g. R00 sits on c2).\n  The hexagon keeps |i-j| <= 2  -> 19 nodes (hexagon of side 3).\n\"\"\"\nimport numpy as np\nrng = np.random.default_rng(0)\nN = 5\nnodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if 0 <= i - j + 2 < N]\nprint(\"nodes in hexagon:\", len(nodes))\n\n# ---------- 1. PASSIVE: each 3-terminal junction = Delta of 3 conductances ----------\n# wires are the circuit nodes: a0..a4, b0..b4, c0..c4  -> 15 nodes\nidx = lambda fam, n: {\"a\": 0, \"b\": 5, \"c\": 10}[fam] + n\nL = np.zeros((15, 15))                     # network Laplacian\nG = {}\nfor (i, j, k) in nodes:\n    for (p, q) in [(idx(\"a\", i), idx(\"b\", j)), (idx(\"b\", j), idx(\"c\", k)), (idx(\"c\", k), idx(\"a\", i))]:\n        g = rng.uniform(0.1, 1.0)\n        G[(p, q)] = g\n        L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g\n\ndef solve(V_fixed):\n    \"\"\"V_fixed: dict node->voltage (sources / virtual grounds). Others float.\n    Returns all node voltages and currents injected by sources.\"\"\"\n    fixed = sorted(V_fixed); free = [n for n in range(15) if n not in V_fixed]\n    V = np.zeros(15); V[fixed] = [V_fixed[n] for n in fixed]\n    if free:\n        V[free] = np.linalg.solve(L[np.ix_(free, free)], -L[np.ix_(free, fixed)] @ V[fixed])\n    return V, L @ V          # injected current at each node\n\nA = [idx(\"a\", n) for n in range(N)]; B = [idx(\"b\", n) for n in range(N)]; C = [idx(\"c\", n) for n in range(N)]\ndef Ic(x, y):       # drive a with x, b with y, c at virtual ground, read c currents\n    d = {**dict(zip(A, x)), **dict(zip(B, y)), **{c: 0.0 for c in C}}\n    return -solve(d)[1][C]\n\nx, y = rng.normal(size=N), rng.normal(size=N)\nbilinear = Ic(x, y) - Ic(x, 0*y) - Ic(0*x, y) + Ic(0*x, 0*y)\nprint(\"\\n[passive] bilinear (x*y) part of c-currents:\", np.abs(bilinear).max(), \" -> zero: purely linear\")\n\n# Kron reduction: drive a, ground b, let c FLOAT\nGba = -L[np.ix_(B, A)]; Gbc = -L[np.ix_(B, C)]; Gca = -L[np.ix_(C, A)]\nDc = np.diag(np.diag(L)[C])\nV, inj = solve({**dict(zip(A, x)), **{b: 0.0 for b in B}})\nIb_sim = -inj[B]\nIb_pred = (Gba + Gbc @ np.linalg.inv(Dc) @ Gca) @ x\nprint(\"[passive, c floating] I_b sim :\", np.round(Ib_sim, 4))\nprint(\"[passive, c floating] G_ba x + G_bc Dc^-1 G_ca x:\", np.round(Ib_pred, 4))\n\n# ---------- 2. GATED (memtransistor-like): b = gate, channel a->c, weight w ----------\n# small-signal / triode idealisation: I_node = w * V_b(gate) * V_a  flowing into c (virtual ground)\ndef Ic_gated(x, y, w):\n    out = np.zeros(N)\n    for (i, j, k) in nodes:\n        out[k] += w[(i, j)] * y[j] * x[i]\n    return out\nw1 = {(i, j): 1.0 for (i, j, k) in nodes}\nI = Ic_gated(x, y, w1)\nfull = np.correlate(x, y, mode=\"full\")       # lags -4..4  (index m=4 is lag 0)\nprint(\"\\n[gated, w=1] I_c          :\", np.round(I, 4))\nprint(\"[gated, w=1] xcorr lags -2..2:\", np.round(full[2:7], 4), \" (k = lag+2)\")\n\n# Read the a-family instead (gate b, channel c->a): i = j + k - 2  -> CONVOLUTION of y and z\nz = rng.normal(size=N)\nIa = np.zeros(N)\nfor (i, j, k) in nodes:\n    Ia[i] += y[j] * z[k]\nconv = np.convolve(y, z)                     # index n = j+k, i = n-2\nprint(\"[gated, read a] I_a      :\", np.round(Ia, 4))\nprint(\"[gated, read a] conv(y,z)[2:7]:\", np.round(conv[2:7], 4), \" (hexagon windows it)\")\nEOF\npython3 trigrid_sim.py"
}
```

**Tool result**

```
nodes in hexagon: 19

[passive] bilinear (x*y) part of c-currents: 2.220446049250313e-16  -> zero: purely linear
[passive, c floating] I_b sim : [-1.4203 -2.2111 -1.7882 -2.0197 -1.4987]
[passive, c floating] G_ba x + G_bc Dc^-1 G_ca x: [-1.4203 -2.2111 -1.7882 -2.0197 -1.4987]

[gated, w=1] I_c          : [-0.5126 -1.2547 -0.1593 -1.5726 -1.3193]
[gated, w=1] xcorr lags -2..2: [-0.5126 -1.2547 -0.1593 -1.5726 -1.3193]  (k = lag+2)
[gated, read a] I_a      : [-3.7124  1.0502  2.3655  1.2507 -3.2777]
[gated, read a] conv(y,z)[2:7]: [-3.7124  1.0502  2.3655  1.2507 -3.2777]  (hexagon windows it)
```

> [!abstract]- Thinking (summary)
> I'm checking the correlation sign convention, and it matches what I expected. Next I'm deciding what to write: the passive part is not new, since it's equivalent to a known delta, but the gated part is the interesting bit, a bilinear correlation/convolution between two live signals with Latin-square structure. I also want to cite prior work on memtransistors and 3D NAND carefully.
>
> I'm laying out the write-up: first the reading of the drawing and the indexing, then the key question of what sits at the triple node. The passive case reduces to a known linear delta, so I'll present it as repackaging that still gives simultaneous dual products and three readout directions. The gated case is where the lattice constraint gives a weighted correlation or convolution of two live inputs, which a standard crossbar can't do without writing one signal into the conductances. I'll close with the physical realization, the device caveats, and next steps.

I think there's something real here, but where it lies depends on one question: **what device sits at the point where all three wires meet?** Depending on the answer, the tri-grid is either a nice repackaging of what crossbars already do, or a way to compute something a normal crossbar can't.

## Reading your sketch

The a-lines (red), b-lines (yellow) and c-lines (green) all pass through the same points, so you get triangles rather than a kagome pattern. With your labels, the node $R_{ij}$ at $a_i \cap b_j$ lies on c-line $k = i - j + 2$. For example, $R_{00}$ is on $c_2$. The shaded hexagon keeps the nodes with $|i-j| \le 2$, which is 19 nodes. Some of your labels ($R_{30}$, $R_{40}$, $R_{04}$, …) fall outside it, where no c-line reaches.

The key structural fact is that **any two lines from different families meet exactly once, and those two lines decide which line of the third family the node is on.** Mathematically, that makes the node set a (partial) Latin square, specifically the addition table of the integers. Everything below follows from that.

## Case 1: passive memristors → still linear algebra

Any passive, linear three-terminal resistive junction is exactly equivalent to a triangle (Δ) of three pairwise conductances: $g_{ab}$, $g_{bc}$, $g_{ca}$. That holds whether you build it as a triangle, a star, or one blob. So the passive tri-grid is really three overlapping two-layer crossbars (a–b, b–c, c–a), and every output current is linear in the input voltages. I checked this numerically: the $x \cdot y$ part of the output currents comes out at about $10^{-16}$, i.e. zero.

You do still get some nice features:

- **Two matrix–vector products from one input.** Drive the a-lines and hold both the b- and c-lines at virtual ground. Then $I_b = G^{ba}x$ and $I_c = G^{ca}x$ at once, and the b–c devices carry no current because both ends sit at 0 V.
- **Six readout maps instead of two.** You get three matrices and their transposes from one physical array.
- **A matrix product in one step.** If the c-lines are left floating, they act as hidden nodes, and the a→b map becomes
$$I_b = \left(G^{ba} + G^{bc} D_c^{-1} G^{ca}\right) x,$$
where $D_c$ is a diagonal matrix of each c-line's total conductance. That's a direct matrix plus the product of two matrices, computed physically. The simulation matches this formula to all printed digits.

To be honest, though, a bigger ordinary crossbar can do all of this. Passive alone isn't new computation.

## Case 2: a gated three-terminal device → something new

Now suppose each node is a memtransistor-like device. The b-line acts as the gate, current flows from a to c through a channel, and the device stores a weight $w$, so the node current is roughly $w \cdot V_b \cdot V_a$. Because of the lattice rule $k = i - j + 2$, the c-line currents are:

$$I_{c,k} = \sum_{i - j = k-2} w_{ij}\, x_i\, y_j$$

That is the **cross-correlation of two live input signals** (weighted by the stored $w$), computed in one analog step. If you read the a-lines instead, using $i = j + k - 2$, you get the **convolution** of the b and c inputs. Both checks match `np.correlate` and `np.convolve` exactly.

Why this is genuinely different:

1. **It multiplies two inputs together.** A standard crossbar is linear in its input. To correlate two signals there, you'd have to write one of them into the conductances, which is slow, costs energy, and wears out the devices. Here both signals stay as voltages, and the stored weights act as a programmable window.
2. **The geometry does the computation.** The triangular lattice is the addition table of the integers, so it naturally computes convolution. Some variants follow:
   - Your hexagon only keeps lags −2…+2.
   - The full rhombus of all 25 nodes you labelled would need 9 c-lines and would give the full correlation.
   - Wrapping the grid onto a torus would give circular convolution, which the Fourier transform turns into simple multiplication.
   - With non-planar wiring, any Latin square works, which means convolution over other finite groups.
3. **There's an honest limit.** There are only about $N^2$ nodes, so this realizes a 2D slice of a three-index tensor, not a general one ($N^3$ weights). It's structured bilinear computation, not arbitrary.

**It's also physically plausible.** Put the a-lines at the bottom, the b-lines in the middle as gates, and the c-lines on top. Each node is then a vertical channel pillar passing through a b-line, which is essentially 3D-NAND / vertical-FeFET geometry. Some caveats:

- **Weight placement.** In a basic transistor, the stored state usually shifts the threshold voltage. You then get roughly $\beta V_g V_{ds} - \beta V_{th}(w) V_{ds}$: an unweighted product plus a separate linear term. To get $w \cdot x \cdot y$ itself, the weight has to change the channel conductance, as in MoS₂ memtransistors, or you subtract a reference reading.
- **Symmetry.** The gate is not interchangeable with the channel ends, so the three families are no longer equivalent.
- **Signed inputs.** Negative signals need differential or offset tricks.
- **The usual crossbar problems.** IR drop, device variability, and sneak paths whenever any line is left floating.

## Where I'd go next

- [ ] Choose a real device model (memtransistor, FeFET, or ECRAM) and see whether the stored weight multiplies the product or just shifts it.
- [ ] Simulate the full 25-node rhombus and a wrapped (torus) version.
- [ ] Look for uses where both operands change constantly: matched filtering, time-delay estimation, polynomial multiplication, and bilinear layers in neural nets.
- [ ] Search the literature. I haven't checked whether this exact triangular three-family arrangement has been proposed before.

The script is in `trigrid/trigrid_sim.py`. Which kind of device did you have in mind at the nodes? That decides which branch is worth chasing.
