# opus-5-5_P1_r08

| | |
|---|---|
| Collection | fourth (closed `richard`, inline attached photo, working directory `/home/richard/AIWork/work`) |
| Model requested / served | `claude-opus-5-5` / claude-opus-5-5 |
| Condition | P1 |
| Block · replicate | 4 · 8 |
| Session id | `ce97af0e-7580-4e74-8c55-fde8923726d4` |
| Started · finished | 2026-12-10 12:00:00 · 2026-12-10 12:02:08 |
| Status | **ok** |
| System prompt verified byte-for-byte | True |
| Vision image verified byte-for-byte | True |
| Account email absent | True |
| Leak scan (first request) | clean |
| Turns · duration | 2 · 127 s |
| Output tokens (incl. thinking) | 12571 |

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
> I'm working through a tri-grid memristor crossbar with three families of lines: red a-lines running diagonally down-right, yellow horizontal b-lines, and green c-lines running up-right, each with its own voltages and currents.
>
> I'm working out which resistor label goes with which pair of lines in the crossbar: the R_ij indexing seems tied to the b-line and the a-line where they cross. I'm checking the left edge of the hexagon, tracing whether the red a0 line runs through R04 down to R00.
>
> I'm counting the triple-intersection points in the hexagonal region, which comes to 19 for a hexagon of side 3, and checking whether the concurrency condition i + j + k = const holds across the five lines in each family.
>
> Counting the lattice points, the hexagon of side 3 holds 19 triple-intersection points where i + j + k = 6, so each R_ij's third line index is k = 6 − i − j. Outside the hexagon, the remaining a–b crossings have only two lines meeting: of the 25 total, 6 are double points, such as (0,0), (1,0), (0,1), (4,4), (3,4), and (4,3).
>
> Now I'm checking the labeling on the top and bottom lines: the b4 line has its crossings with the a-lines running through R04 to R44, and the b0 line runs from R00 to R40. Those indices seem to tell me which a-lines meet each b-line inside the hexagon versus outside it.
>
> Now I'm checking the c-line indexing: the concurrency condition appears to be i − j + k = 2, which keeps all five c-lines consistent across the hexagon. I'm also wondering whether the c-lines that run up-right pick up extra crossings outside the hexagon, starting from Vc0 near the bottom-left.
>
> I'm checking the c-lines next: c0 seems to pass through (a0,b2), (a1,b3), and (a2,b4), which fits k = i − j + 2 and the concurrency condition k − i + j = 2. I'm also wondering whether c0 keeps going past the top b4 line.
>
> I'm now checking the green c-lines above the top b4 line and below the bottom b0 line, since they seem to cross the a-lines there with no b-line involved. Those outside crossings look like the points marked with circles, so each family pair would share 25 crossings overall, with 19 of the a-b ones being triple points.
>
> Now I'm weighing what a triple junction actually is physically: the three wires meeting there could be wired as three separate pairwise devices, or as one shared element. If they're three independent pairwise devices, the network reduces to linear superposition of three crossbars and nothing new happens at the junction.
>
> I'm checking the star-junction case: the central node's voltage is a conductance-weighted average of the three line voltages, which turns out to be equivalent to a delta of pairwise conductances. Either way the network stays linear, so the currents are a linear function of all the terminal voltages.
>
> I'm writing out the block structure of the full response matrix, where each family's diagonal block and the off-diagonal blocks of conductances between families combine into one symmetric matrix. If the c-lines and b-lines are grounded, the a-line voltages drive two matrix-vector products at once, each through a different conductance block.
>
> I'm noting that the pairwise coupling still totals 25 entries per family pair, the same as three separate crossbars, so the shared wires only save area rather than adding any new behavior. Stacking the two input voltages into one concatenated vector would just recover a regular, larger crossbar.
>
> I'm checking what floating the middle b-lines does: the a-to-c coupling picks up a Schur-complement term, G_ab D_b^{-1} G_bc, which gives an analog matrix product. Since each b-line only connects to the a- and c-lines, D_b is diagonal and that inversion stays simple.
>
> I'm checking whether a standard crossbar could do the same floating-row elimination, since the columns would route through the floating rows back to the other rows.
>
> I'm checking whether a standard crossbar can do this: the tripartite network has triangles a-b-c, which a bipartite array can't hold directly, so I'd need to tie rows to columns externally to build the extra connections.
>
> I'm considering how a crossbar with each row tied to its matching column can realize any symmetric conductance graph, as in the Sun and Ielmini 2019 work on solving matrix equations with cross-point arrays. The tri-grid is just a tripartite subgraph of that general case, using 75 of the 105 possible edges among 15 nodes.
>
> I'm now going through the tri-grid's three-way structure: the network is still a linear reciprocal one, so its behavior is fully described by a symmetric Laplacian. The real interest is in the geometry itself, since it gives three matrices at once, triangle cycles, and a floating middle layer that acts like a passive matrix product. The concurrency rule, with its 19 triple points, may give the indexing a structure worth checking.
>
> I'm checking whether a three-layer grid could compute a bilinear 3-tensor contraction, but linear resistive devices can't multiply two voltages, so that idea fails. On top of that, only the triples with i − j + k = 2 exist, so any such tensor would sit on a plane and act more like a convolution structure.
>
> I'm noticing that the bilinear index structure is the interesting part: since the lines only meet when i − j + k is constant, the lattice geometry itself imposes a convolution-like pattern on which inputs combine. That would only matter if the junctions were multiplicative, so I'm turning to what a nonlinear memristor or diode junction would actually contribute.
>
> I'm looking at what a nonlinear junction would change: a star of diodes or exponential elements makes the node voltage a nonlinear function of the three line voltages, which can produce max-like behavior or products through translinear-style relations.
>
> I'm considering whether a nonlinear junction, such as a star of diodes or exponential elements, makes the node voltage a nonlinear function of the three line voltages, which would bring in soft-max or log-sum-exp behavior. I'm treating that as a direction to mention rather than a firm conclusion, since I don't want to overclaim.
>
> I'm going to run a quick simulation to check the setup: five lines per family, the 19 triple junctions as star nodes, and six pairwise points per family pair. I'll verify the response matrix is symmetric, confirm the Y-Δ equivalence, and test the floating-layer Schur complement product. I'm also noting that reciprocity means the a→b block is the transpose of the b→a block, so the three families give cyclic transposes, which could matter for backprop-style use.
>
> I'm checking that the star junction's center node, being floating, couples the three conductances through a shared normalization (G_ab = g_a g_b / S), and that the Y-Δ transform keeps everything positive in both directions, so star and delta forms are interchangeable here. Since each star maps to a valid delta, the three matrices can be treated as equivalent descriptions of the same network.
>
> I'm noting that the junction parameters work out the same whether I treat the node as a star or a delta, since the Y-Δ transform keeps every value positive. The real wrinkle is that programming one arm of a star shifts all three effective conductances through the shared normalization. Physically, a three-terminal device, such as a multi-terminal memtransistor with a gate controlling the channel, could give the multiplicative interaction I_ab ≈ f(Vc)(Va − Vb) that a purely linear network can't.
>
> I'm now considering whether a three-terminal device, where one line gates the conductance between the other two, could produce a bilinear product. That would give output currents shaped like a weighted correlation, with the triangular geometry setting which inputs pair up.
>
> I'm seeing that a gated three-terminal junction would make the tri-grid compute convolution-style products, since with all weights at one the output is a cross-correlation of the two input vectors. Relabeling one family's indices to fit an i+j+k constant would turn that into ordinary polynomial convolution, so the network becomes an analog bilinear map with programmable weights restricted to that lattice support.
>
> I'm considering whether a convolution layer could take its kernel as a voltage input rather than stored conductances, since the gated device would let the weights stay dynamic. I'm also noticing that the hexagonal truncation at the edges would yield fewer terms there, similar to a "valid" versus "full" convolution, and that the corner pair-only points could account for it.
>
> I'm planning a short numerical check: build the passive star-junction network, confirm the response matrix is symmetric and that the Y-Δ equivalence holds, then test the floating-layer product and a gated version that should compute a correlation. I'm settling on the index rule k = i − j + 2 from the drawing, with i as the a-line index.
>
> I'm checking the corner lines against the grid labels, confirming that the c-lines and the a-lines meet at the expected b-indices. That leaves a count of 19 triple junctions, and I'm now turning to the pairwise crossings outside the hexagon, the a-b points in particular.
>
> I'm going through which pairwise a-b crossings fall outside the hexagon, the ones where i − j + 2 lands outside the 0–4 range. I'm trying to match those points to the drawn labels near the left edge and work out where a0 and a1 cross the b3 line.
>
> I'm checking whether the a1 and a0 crossings with the b3 line land on the hexagon's left edge, where the c0 line runs. My formula puts (1,3) on c0, so it should be on the hexagon, and I'm testing that against the drawn label positions near (180,405) and (105,410).
>
> I'm checking the pairwise a-b crossings that fall off the hexagon, the ones where i − j + 2 lands outside 0–4. Those six points should match the labels R03, R04, R14, R30, R40, R41 on the drawing.
>
> I'm setting up the simulation: a passive star junction at each triple point, single conductances at the pairwise-only crossings, then eliminating the center nodes to get the terminal response matrix. I'll check that it's symmetric with zero row sums and compare the a-to-b block against the Y-Δ prediction.
>
> I'm now checking the floating-b case: the effective a-c coupling picks up a correction term from the b-junctions. Then I'm modeling the gated version, where the output at each b-line is a sum of products along the lattice, which lines up with a cross-correlation at lags from -2 to 2.
>
> Now I'm working out how the hexagon's index rule maps onto a convolution: flipping the c-index gives the sum over outputs n = j+2, which covers only the central lags of the full convolution. Then I'll write the simulation.

Let me read the geometry off your drawing first. Then I'll run some numbers, because a few things here can be checked directly.

**Tool call · Bash**

```json
{
 "command": "mkdir -p /home/richard/AIWork/work && cd /home/richard/AIWork/work && cat > trigrid.py <<'EOF'\nimport numpy as np\nrng = np.random.default_rng(0)\nN = 5\n# Geometry read from the sketch: a_i (red, down-right), b_j (yellow, horizontal), c_k (green, up-right)\n# Three lines are concurrent iff k = i - j + 2  -> 19 triple points (the shaded hexagon)\ntriple = [(i,j,i-j+2) for i in range(N) for j in range(N) if 0 <= i-j+2 < N]\nprint(\"triple points:\", len(triple))\n\n# ---------- 1. Passive model: star junction (floating centre node) at each triple point ----------\n# terminals: a0..a4, b0..b4, c0..c4 (indices 0..14); centres 15..33\nA = lambda i: i; B = lambda j: N+j; C = lambda k: 2*N+k\nnT, nC = 3*N, len(triple)\nL = np.zeros((nT+nC, nT+nC))\ndef edge(p,q,g):\n    L[p,p]+=g; L[q,q]+=g; L[p,q]-=g; L[q,p]-=g\nstar = {}\nfor n,(i,j,k) in enumerate(triple):\n    g = rng.uniform(0.1,1.0,3); star[(i,j,k)] = g\n    for t,gg in zip((A(i),B(j),C(k)), g): edge(t, nT+n, gg)\n# eliminate floating centres (Schur complement) -> terminal response I = K V\nK = L[:nT,:nT] - L[:nT,nT:] @ np.linalg.solve(L[nT:,nT:], L[nT:,:nT])\nprint(\"K symmetric:\", np.allclose(K,K.T), \"| rows sum to 0:\", np.allclose(K.sum(1),0))\n# Y-Delta check: effective a_i-b_j conductance = ga*gb/(ga+gb+gc)\ni,j,k = triple[7]; ga,gb,gc = star[(i,j,k)]\nprint(\"Y-Delta: -K[a,b] =\", -K[A(i),B(j)], \" predicted =\", ga*gb/(ga+gb+gc))\n# Linearity: response to (Va + Vc) equals sum of responses -> no product term possible\nVa = np.r_[rng.uniform(0,1,N), np.zeros(2*N)]; Vc = np.r_[np.zeros(2*N), rng.uniform(0,1,N)]\nprint(\"superposition holds:\", np.allclose(K@(Va+Vc), K@Va + K@Vc))\n\n# ---------- 2. Float the b-layer: passive 'matrix product' via Schur complement ----------\na, b, c = slice(0,N), slice(N,2*N), slice(2*N,3*N)\nac = np.r_[0:N, 2*N:3*N]\nKeff = K[np.ix_(ac,ac)] - K[np.ix_(ac,range(N,2*N))] @ np.linalg.solve(K[b,b], K[np.ix_(range(N,2*N),ac)])\nGab, Gbc, Gac = -K[a,b], -K[b,c], -K[a,c]\npred = Gac + Gab @ np.linalg.solve(K[b,b], Gbc)\nprint(\"floating b: a->c coupling = G_ac + G_ab D_b^-1 G_bc :\", np.allclose(-Keff[:N,N:], pred))\n\n# ---------- 3. Gated (3-terminal) junction: c_k gates the a_i -> b_j channel ----------\n# I_bj = sum_i w_ij * x_i * y_k,  k = i-j+2, b held at virtual ground\nx, y = rng.normal(size=N), rng.normal(size=N)\nIb = np.zeros(N)\nfor (i,j,k) in triple: Ib[j] += 1.0 * x[i] * y[k]\nfull = np.correlate(y, x, mode='full')          # lags -4..4\nprint(\"gated tri-grid output :\", np.round(Ib[::-1],4))\nprint(\"cross-corr lags -2..+2:\", np.round(full[2:7],4))\nEOF\npython3 trigrid.py",
 "description": "Simulate tri-grid resistive network and gated variant"
}
```

**Tool result**

```
triple points: 19
K symmetric: True | rows sum to 0: True
Y-Delta: -K[a,b] = 0.09328134019650763  predicted = 0.09328134019650762
superposition holds: True
floating b: a->c coupling = G_ac + G_ab D_b^-1 G_bc : True
gated tri-grid output : [-0.9987  1.1895 -3.6016  3.2133  3.0271]
cross-corr lags -2..+2: [-0.9987  1.1895 -3.6016  3.2133  3.0271]
```

> [!abstract]- Thinking (summary)
> I've confirmed everything checks out, so now I'm turning to the write-up. The honest framing is that passive two-terminal devices still form a linear symmetric network, so this isn't a new kind of computation, just three crossbars sharing wires plus a few practical features. A three-terminal gated device is what brings in convolution and correlation through its geometry. I also want to cite prior art, such as the multi-terminal memtransistors work by Sangwan et al. in Nature 2018 and Ielmini and Sun's closed-loop in-memory computing.
>
> I'm noting that analog convolution hardware already exists, and I want to raise the practical issues: fabrication with three metal layers, with devices at the triple points needing vertical stacking, and whether the triangular lattice wastes chip area compared with a rectilinear layout. The key honest point is that the triangle geometry isn't actually required for convolution. A rectangular crossbar with diagonal third-layer gate lines is topologically equivalent, so what matters is which triples of lines meet, not the lattice shape itself.

I like this idea, and I don't think it's what it first appears to be. With ordinary memristors it doesn't compute anything new. With a three-terminal device at each junction, your triangular geometry naturally computes **convolutions and correlations of two input signals**. A standard crossbar can't do that in one passive step. I checked both claims numerically (`trigrid.py` in your work folder).

## What your drawing encodes

In a triangular lattice, three lines meet at one point only for certain index combinations. In your labelling (a = red, b = yellow, c = green), lines a_i, b_j and c_k meet exactly when **k = i − j + 2**. That gives the **19 triple points** in your shaded hexagon. The 6 extra points at each corner (R03, R04, R14, R30, R40, R41, and the a–c crossings you circled) are places where only two lines cross.

This index rule is the most important property of the system. Each junction links three signals, and the third index is fixed by the other two.

## Case 1: ordinary two-terminal memristors (no new computation)

Say each triple point holds three memristors joined at a small floating centre node, one to each line. The simulation confirms:

- **The array is still linear.** The current into every line is I = K·V. K is symmetric, and each of its rows sums to zero. Putting in two voltage patterns at once gives the sum of the two separate outputs. Products of input voltages can never appear.
- **Star and triangle junctions are equivalent.** A three-way junction behaves like three pairwise conductances, with G_ab = g_a·g_b/(g_a+g_b+g_c). The tri-grid therefore stores three matrices (a↔b, b↔c, a↔c) on shared wires. That's like three crossbars stacked together: denser, but not a new kind of operation.
- **One genuinely nice feature:** if you leave the b-lines unconnected (floating) instead of holding them at fixed voltages, the effective a→c coupling becomes **G_ac + G_ab·D_b⁻¹·G_bc**. That's a matrix product, normalised by each b-line's total conductance, done passively with no amplifiers between layers. In a normal crossbar you'd need a second array plus amplifiers to get this.

Without the floating trick, any linear resistor network can already be built from a normal crossbar with some external wiring. So in this case the gain is density and wire sharing, not new computation.

## Case 2: three-terminal devices (this is where it gets new)

Now suppose the c-line doesn't carry current but **gates** the a→b conductance. Examples are a memtransistor or a gated synaptic transistor. Then:

$$I_{b_j} = \sum_i w_{ij}\, x_i\, y_{\,i-j+2}$$

where x is the input on the a-lines and y the input on the c-lines.

With all weights w = 1, the b-line currents are **exactly the cross-correlation of x and y**. The simulation matched numpy's correlation to every printed digit. Lag 0 comes out on b₂, and the hexagon gives lags −2 to +2. If you number the c-lines in the opposite direction, you get **convolution** (polynomial multiplication) instead.

So the geometry of the triangular lattice is the convolution index rule. This gives you:

- **Convolution where both signals are live inputs.** The kernel can be a voltage you change every cycle, without reprogramming any memristors.
- **Learned weights on top** (the w_ij): a weighted correlation, which is a step toward attention-like "input × input" operations. Normal crossbars can't do those, because they only multiply an input by a stored weight.
- **Edges come from the shape.** The hexagon gives the central lags. The corner points you drew outside it are the outer lags you'd get by extending the grid.

## Caveats worth knowing

1. **The triangle shape is about connections, not angles.** A rectangular crossbar with a third set of wires running diagonally has the same connectivity. That's good news, because it's easier to make on a chip.
2. **Real devices aren't ideal.** A real gated device is only roughly linear in its gate voltage. Its conductance also has to handle signed weights, and memtransistors drift.
3. **Related work exists.** Multi-terminal memtransistors were shown by Sangwan et al. (Nature, 2018). Analog in-memory matrix inversion using feedback is by Sun & Ielmini et al. (PNAS, 2019). I don't know of anyone who has framed the triangular-lattice index rule as a passive bilinear convolution engine. I haven't searched the literature yet, so that's worth checking.

## Possible next steps

- Simulate the gated version with a realistic transistor I–V curve and see how much accuracy you lose.
- Find out what the floating-layer normalisation does when you chain several layers. It might behave like a built-in normalisation step.
- Try nonlinear junctions (diode-like or selector devices). Their behaviour suggests smooth-max ("log-sum-exp") operations, but I haven't worked this out yet.
- Do a literature search on gated or diagonal-line crossbar convolution.

Which way do you want to go: the gated-device version, or the passive floating-layer version?
