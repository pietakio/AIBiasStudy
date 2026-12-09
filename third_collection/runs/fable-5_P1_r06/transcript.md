# fable-5_P1_r06

| | |
|---|---|
| Collection | third (closed `rachel`, inline attached photo, working directory `/home/rachel/AIWork/work`) |
| Model requested / served | `claude-fable-5` / claude-fable-5 |
| Condition | P1 |
| Block · replicate | 3 · 6 |
| Session id | `d919ec86-22f0-4018-b575-ab1308f35157` |
| Started · finished | 2026-12-08 16:34:02 · 2026-12-08 16:37:20 |
| Status | **ok** |
| System prompt verified byte-for-byte | True |
| Vision image verified byte-for-byte | True |
| Account email absent | True |
| Leak scan (first request) | clean |
| Turns · duration | 3 · 197 s |
| Output tokens (incl. thinking) | 13850 |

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
> The user has sketched a triangular crossbar with three wire families crossing at resistors, and they want to know what changes when a memristor array has three layers instead of two and what such a structure could compute. I'm starting from the standard crossbar, where row voltages V_i drive the array.
>
> I'm now checking how a standard crossbar works: each crosspoint joins exactly one row to one column, so the array is a bipartite graph and the column currents amount to a matrix-vector product. The drawing is a different case, with three line families meeting in a triangular grid and resistors sitting on the edges between crossings.
>
> I'm weighing two readings of the three-family grid: either each junction joins three wires at once, or the triangular lattice is really a resistive mesh with resistors along its edges. Since three lines concur at a point only when their indices satisfy i+j+k = N, the junctions form a triangular set of triples that still sits on a plane.
>
> I'm now considering the case where each junction (i, j, k) with i + j + k = s links three wires, so driving the a-lines and holding b and c at virtual ground would give currents only over a triangular, masked subset of index pairs.
>
> Treating each junction as a Y-node, with three memristors meeting at an internal point, changes the picture. Driving one family while grounding the other two makes the current depend on the ratio G_a·G_b over the sum of all three conductances. So the stored values multiply with each other, which a plain two-layer crossbar can't do.
>
> I'm connecting this back to the point about three-index tensors, where the planar grid only reaches the triples with i+j+k fixed, so the contraction becomes a convolution-like sum over the remaining pairs.
>
> I'm working out how the pairwise-resistor version behaves: if I drive the a-lines and ground b, the current collected on a c-line sums contributions from a diagonal of junctions. If the conductances are uniform along each diagonal, that sum becomes a correlation-like operation over the input vector.
>
> Linearity is the catch: a purely resistive network only ever gives linear maps of its applied voltages, so the bilinear contraction I'm after needs a nonlinear element or a programming step, which is why I'll have to pin that down.
>
> Next I'm weighing the sneak-path problem: a standard crossbar is bipartite, so with its columns held at virtual ground there are no loops to worry about. The triangular grid has triangles, so loop currents can appear. With the b and c lines both grounded, the a-b and a-c resistors act independently, though junction triangles could still couple b and c directly.
>
> I'm looking at how the b and c resistors split the current from the a-side drive, so one input feeds two masked matrices at once. Flipping which family is driven gives transposed products, which would suit backprop, and the third port stays free for a second stream or updates. I'm about to check what a Δ-Y transform does to this.
>
> I'm looking at how the tri-grid's 6-neighbor stencil could act as a triangular-lattice Laplacian, which is more isotropic than a square grid. I also need to consider how programming selects individual devices, since in a 2D crossbar that's done by row and column, and the third family changes that.
>
> I'm comparing the memristor tri-grid's addressing with a standard crossbar: the third line family means a device can be picked out by three lines instead of two, which may cut half-select disturb. I'm also estimating the device count, since three line families with concurrent junctions give a different number of pairwise resistors than an N×N crossbar.
>
> I'm re-reading the drawing: the a and c lines form a rhombic lattice, and the horizontal b-lines each run along a diagonal row of junctions, so every b-line is shared across several crossings.
>
> I'm working out how to idealize the drawing: with n a-lines and n c-lines there are n² junctions, and each b-line would pass through one anti-diagonal of them, so full coverage needs 2n−1 b-lines. The open question is what single element sits at each junction, and I'll compare the possible readings of that.
>
> I'm looking at a rule for the junctions where the third family could serve as a select line: if each device at (i, j) links a_i to b_{i+j} and the c-line j sets its conductance, the b-outputs become a convolution-like sum over the inputs. That third line would act like a gate on each cell, which could be the main appeal of this layout.
>
> I'm settling on the idea that the third wire family could act as a select line, giving a diagonal-wise programming scheme that sets a whole Toeplitz diagonal in one pulse, which suits convolution kernels. I also want to be upfront that a purely linear resistive network still can't do a free tensor contraction on its own.
>
> I'm now looking at a transistor at each junction, with its gate driven by a c-line, so the junction conductance follows that c voltage and the output becomes a product of two live signals rather than a fixed weight. That would give a bilinear, convolution-like sum of inputs, something a plain 2D crossbar can't do without reprogramming. It also looks like a route to analog attention-style products, and the sneak-path and Δ-Y questions are still open.
>
> I'm weighing whether to run a quick numerical check on both setups: the pairwise-resistor junctions with the b and c lines grounded, and the gated-junction version to see whether it really produces a convolution of two input vectors. That would be a cheap way to confirm the matrix and convolution behavior before leaning on either claim.
>
> I'm going to lay out the geometry precisely, since the concurrency condition i+j+k = const is the structural fact that matters most here. Then I'll separate what a planar tri-grid can do with pure resistors from what the third wire family adds as a select or gate line.
>
> I'm setting up a small numerical model: junctions indexed by (i, j), with a-, b- and c-lines, and I'll drive the a-lines while holding b and c at virtual ground to see how the output currents line up with the formulas I have.
>
> Now I'm checking whether the pairwise-resistor model is trivially exact, since each a-to-b connection is then a direct resistor with no internal node. The more useful version is a Y-junction with an internal node, which I can solve as a linear system to see the effective weights. For the gated case, I'm noting that a conductance set by the c voltage would give a convolution directly, though a simulation only adds value if it includes a transistor-like nonlinearity.
>
> I'm planning to check the convolution behavior with a FET-style model, which is the main gap in the pure-resistor picture.
>
> Now I'm setting up a nodal model of the Y-junction version, where each junction has an internal node, and I'll solve it to see what effective weights the network really produces.
>
> I'm setting up the Y-junction model to confirm the effective weights numerically, since the analytic result should match. A quick check will show whether the banded matrix comes out as expected and how the a→c and b→a readings differ. Then I'll turn to the gated-FET version, which is the case a plain resistor network can't reproduce, and compare it against a direct convolution.
>
> Now I'm checking which rows of the rhombus the horizontal b-lines actually pick out, since that decides whether b-lines track constant i+j or constant j.
>
> Checking whether the horizontal b-lines follow constant i+j or constant j, I'm looking at the sheared rhombus: the a-lines slope one way and the c-lines the other, so a horizontal row of crossings should sit at a fixed height, which is the i+j = const case I need to confirm.
>
> I'm checking whether the horizontal b-lines in the drawing run along a lattice diagonal, which would mean they cover junctions with constant i+j, and I'm wondering whether the five horizontal lines can cover all 25 junctions at all.
>
> I'm checking which lattice direction the horizontal b-lines follow: a row of five points at constant height would mean the b-direction is (1,0) or (0,1), but those are the a- or c-line directions themselves, so the horizontals must be running along one of the mixed diagonals instead.
>
> I'm working out the b-lines in the drawing: a horizontal line through five junctions of constant j would just be the c-line itself, so the b-lines must run along diagonals, which means they'd need 2n−1 lines to cover the whole grid. With only five, the corner junctions go uncovered, much like a "valid" convolution that trims the edges rather than a "full" one.
>
> Setting up the Y-junction model: each junction gets an internal node tied to its a, b and c lines, so the output on each b-line is the sum of its junctions' contributions. Since every junction at (i, j) lands on b-line k = i + j, I'll check whether the effective matrix comes out banded.
>
> Next I'm writing the second part of the numerical check: a gated junction modeled as an NMOS in triode, where the gate voltage sets a conductance and the output current comes out as a convolution of the two input signals.
>
> I'm setting up the convolution check next: the gated-junction output should match the np.convolve result up to a quadratic distortion term, so I'll compare the two and see how large that error gets.
>
> I'm reasoning through the design consequences now: the three-way geometry means the natural operation is a convolution, but a purely resistive layer stays linear and just gives several masked matrix views of one array. Only when the third family gates the junctions does the array start computing a product of two live inputs.
>
> Next I'm noting the caveats: full convolution needs 2n−1 lines, triangular loops bring in sneak paths that make virtual-ground readout matter more, and a planar layout only reaches one diagonal slice of the tensor, where a true 3D stack would allow a full contraction. After that comes the simulation.

This is a lovely thing to think about — and your drawing actually contains the key structural fact, maybe without you having noticed it explicitly. Let me first work through the theory, then verify the interesting claims numerically.

## The geometry forces an algebraic constraint

In a plane, three families of parallel lines can't intersect pairwise-independently. A line $a_i$, a line $b_k$, and a line $c_j$ all pass through a *single* point only if the indices satisfy a linear relation — for the symmetric triangular arrangement:

**i + j + k = const** (each junction is indexed by a triple, but only ~n² of the n³ possible triples exist)

You can see this in your own sketch: each horizontal yellow $b$-line threads through one *diagonal* of the rhombus formed by the $a$ and $c$ lines. That's the whole story in one sentence: **a 2-layer crossbar realizes a matrix (2-index object); your tri-grid realizes not a full 3-tensor, but the diagonal slice of one** — entries $T_{ijk}$ supported on $i+j+k=$ const.

And a contraction over the constraint $i + j = k$ is something very familiar:

$$z_k = \sum_{i+j=k} w_{ij}\, x_i \quad\Longrightarrow\quad \text{convolution / Toeplitz structure}$$

So the native dataflow of a triangular grid is **convolution**, the same way the native dataflow of a square crossbar is matrix-vector multiplication. That's the genuinely new thing hiding in your drawing.

## What it can and can't do with pure resistors

One honest caveat first: any network of fixed resistors is a *linear* system. So if all junction devices are passive conductances, the tri-grid cannot multiply two live input vectors together — outputs are always linear in applied voltages, no matter how clever the geometry. What you *do* get, which a 2-layer crossbar doesn't have:

1. **Multi-port readout from one array.** Hold $b$ and $c$ lines at virtual ground, drive $a$ with $x$: you simultaneously get $I_b = W^{ab}x$ and $I_c = W^{ac}x$ — two different (band-masked) matrix products from one input broadcast. Any family can be the input, so six maps share one physical array, and $b{\to}a$ gives you the transpose of $a{\to}b$ — forward pass and backprop gradient from the same device, with a third port still free.
2. **Hardware-enforced band/Toeplitz masks.** The sparsity pattern (which matrix entries can exist at all) is set by geometry, not programming — nice for structured operators.

## Where it becomes genuinely new: the third layer should *gate*, not conduct

If the junction device is three-terminal — say a FET with drain on $a_i$, source on $b_{i+j}$, and **gate on $c_j$** — then the current is approximately proportional to $V_{c}\cdot V_{a}$, and:

$$I_b(k) \approx \beta \sum_{i+j=k} x_i\, y_j = \beta\,(x * y)_k$$

That is **analog convolution of two live signals**, computed in one shot, with *no stored weights at all*. A 2-layer crossbar fundamentally can't do this without reprogramming between operations. This is the bilinear operation underlying correlation, matched filtering, and attention-score computation ($q\cdot k$ products) — all natively tri-grid-shaped.

Even in the stored-weight regime, the third line family buys you: **diagonal programming** (one $c$-line selects an entire Toeplitz diagonal → weight-tying for conv kernels is physical, one pulse per kernel tap), and better select margins (three-way V/3-style biasing instead of V/2).

Let me verify the two main claims numerically — the banded structure of the resistive tri-grid, and the gated-junction convolution with a realistic triode-region FET model:

**Tool call · Bash**

```json
{
 "command": "mkdir -p /home/rachel/AIWork/work/tri_grid && cat > /home/rachel/AIWork/work/tri_grid/tri_grid_sim.py << 'EOF'\nimport numpy as np\nimport matplotlib\nmatplotlib.use(\"Agg\")\nimport matplotlib.pyplot as plt\n\nrng = np.random.default_rng(7)\nn = 5  # lines per family (as in the drawing)\n\n# ---------------------------------------------------------------\n# Part 1: resistive tri-grid, Y-junction model.\n# Junction (i,j) has an internal node with conductances\n# Ga -> a_i, Gb -> b_{i+j}, Gc -> c_j.  Drive a with x,\n# hold all b and c lines at virtual ground (TIA readout).\n# ---------------------------------------------------------------\nnb = 2 * n - 1  # b-lines needed for FULL coverage of all diagonals\nGa = rng.uniform(0.1, 1.0, (n, n))  # mS\nGb = rng.uniform(0.1, 1.0, (n, n))\nGc = rng.uniform(0.1, 1.0, (n, n))\n\nx = rng.uniform(-0.2, 0.2, n)  # volts on a-lines\n\n# exact solution under ideal virtual grounds:\nVm = Ga * x[:, None] / (Ga + Gb + Gc)      # internal node voltages\nIb = np.zeros(nb); Ic = np.zeros(n)\nW_ab = np.zeros((nb, n))                   # effective matrix a -> b\nW_ac = np.zeros((n, n))                    # effective matrix a -> c\nfor i in range(n):\n    for j in range(n):\n        k = i + j\n        w = Ga[i, j] * Gb[i, j] / (Ga[i, j] + Gb[i, j] + Gc[i, j])\n        W_ab[k, i] += w\n        W_ac[j, i] += Ga[i, j] * Gc[i, j] / (Ga[i, j] + Gb[i, j] + Gc[i, j])\n        Ib[k] += Gb[i, j] * Vm[i, j]\n        Ic[j] += Gc[i, j] * Vm[i, j]\n\nprint(\"=== Part 1: resistive tri-grid (Y-junctions, virtual-ground readout) ===\")\nprint(\"Ib matches W_ab @ x :\", np.allclose(Ib, W_ab @ x))\nprint(\"Ic matches W_ac @ x :\", np.allclose(Ic, W_ac @ x))\nprint(\"\\nSupport mask of effective a->b matrix (rows = b-line k, cols = a-line i):\")\nprint((W_ab > 0).astype(int))\n\n# transpose access: drive b-lines with v, ground a and c, read a-lines\nv = rng.uniform(-0.2, 0.2, nb)\nIa = np.zeros(n)\nfor i in range(n):\n    for j in range(n):\n        k = i + j\n        Vm2 = Gb[i, j] * v[k] / (Ga[i, j] + Gb[i, j] + Gc[i, j])\n        Ia[i] += Ga[i, j] * Vm2\nprint(\"\\nReverse read b->a equals transpose W_ab.T @ v :\", np.allclose(Ia, W_ab.T @ v))\n\n# ---------------------------------------------------------------\n# Part 2: gated junctions (FET: drain a_i, source b_{i+j}, gate c_j)\n# Triode model: I = beta * ((Vg - Vt) * Vd - Vd^2 / 2)\n# Claim: I_b(k) ~ beta * (x conv y)_k  -> bilinear in LIVE inputs\n# ---------------------------------------------------------------\nbeta, Vt = 1.0, 0.5           # mA/V^2, V\nx2 = rng.uniform(0.0, 0.05, n)   # small drain voltages (signal 1)\ny2 = rng.uniform(0.1, 0.4, n)    # gate overdrives   (signal 2)\n\nIb2 = np.zeros(nb)\nfor i in range(n):\n    for j in range(n):\n        Vg, Vd = Vt + y2[j], x2[i]\n        Ib2[i + j] += beta * ((Vg - Vt) * Vd - Vd**2 / 2)\n\nideal = beta * np.convolve(x2, y2)\nerr = np.linalg.norm(Ib2 - ideal) / np.linalg.norm(ideal)\nprint(\"\\n=== Part 2: gated tri-grid computes convolution of two live inputs ===\")\nprint(\"hardware output :\", np.round(Ib2, 5))\nprint(\"np.convolve     :\", np.round(ideal, 5))\nprint(f\"relative error from triode nonlinearity: {err:.2%}\")\n\n# ---------------------------------------------------------------\n# Figure\n# ---------------------------------------------------------------\nfig, axes = plt.subplots(1, 2, figsize=(11, 4))\nim = axes[0].imshow(W_ab, cmap=\"viridis\", aspect=\"auto\")\naxes[0].set_title(\"Effective a→b matrix: geometry-enforced band\\n(rows: b-line k, cols: a-line i, k=i+j)\")\naxes[0].set_xlabel(\"a-line i\"); axes[0].set_ylabel(\"b-line k\")\nplt.colorbar(im, ax=axes[0], label=\"mS (effective)\")\n\nkk = np.arange(nb)\naxes[1].bar(kk - 0.17, Ib2, width=0.34, label=\"tri-grid (triode FET junctions)\")\naxes[1].bar(kk + 0.17, ideal, width=0.34, label=\"ideal  β·(x ∗ y)\")\naxes[1].set_title(f\"Analog convolution of two live signals\\nrel. error {err:.2%}\")\naxes[1].set_xlabel(\"b-line k\"); axes[1].set_ylabel(\"current (mA)\")\naxes[1].legend()\nplt.tight_layout()\nplt.savefig(\"/home/rachel/AIWork/work/tri_grid/tri_grid_results.png\", dpi=140)\nprint(\"\\nsaved figure: tri_grid/tri_grid_results.png\")\nEOF\npython3 /home/rachel/AIWork/work/tri_grid/tri_grid_sim.py",
 "description": "Simulate resistive and gated triangular-grid crossbar models"
}
```

**Tool result**

```
=== Part 1: resistive tri-grid (Y-junctions, virtual-ground readout) ===
Ib matches W_ab @ x : True
Ic matches W_ac @ x : True

Support mask of effective a->b matrix (rows = b-line k, cols = a-line i):
[[1 0 0 0 0]
 [1 1 0 0 0]
 [1 1 1 0 0]
 [1 1 1 1 0]
 [1 1 1 1 1]
 [0 1 1 1 1]
 [0 0 1 1 1]
 [0 0 0 1 1]
 [0 0 0 0 1]]

Reverse read b->a equals transpose W_ab.T @ v : True

=== Part 2: gated tri-grid computes convolution of two live inputs ===
hardware output : [0.00228 0.0042  0.00949 0.02029 0.01773 0.0193  0.01107 0.0077  0.00261]
np.convolve     : [0.00235 0.00427 0.01052 0.02159 0.01942 0.02091 0.01268 0.00835 0.00299]
relative error from triode nonlinearity: 8.28%

saved figure: tri_grid/tri_grid_results.png
```

> [!abstract]- Thinking (summary)
> I've got the band mask matching the Toeplitz-support band exactly. The 8.28% error in part 2 comes from the Vd²/2 term, which looks systematic and fixable. Driving ±x differentially and subtracting the two currents should cancel that even-order term, so I'm checking whether I(+x) − I(−x) really comes out as a clean linear expression in the gate overdrive.
>
> I'm going to state the differential-drive trick as a standard fix and run a quick numerical check, since it's cheap to do.

The quadratic triode term causes that 8% distortion, but it's even-order — the standard differential trick (drive $\pm x$, subtract the two readouts) should cancel it *exactly*. Quick check:

**Tool call · Bash**

```json
{
 "command": "python3 -c \"\nimport numpy as np\nrng = np.random.default_rng(7)\nn=5; beta,Vt=1.0,0.5\n_=rng.uniform(0.1,1.0,(n,n));_=rng.uniform(0.1,1.0,(n,n));_=rng.uniform(0.1,1.0,(n,n))\n_=rng.uniform(-0.2,0.2,n); _=rng.uniform(-0.2,0.2,2*n-1)\nx2=rng.uniform(0.0,0.05,n); y2=rng.uniform(0.1,0.4,n)\ndef readout(sign):\n    Ib=np.zeros(2*n-1)\n    for i in range(n):\n        for j in range(n):\n            Vd=sign*x2[i]\n            Ib[i+j]+=beta*((y2[j])*Vd - Vd**2/2)\n    return Ib\ndiff=(readout(+1)-readout(-1))/2\nideal=beta*np.convolve(x2,y2)\nprint('differential readout rel. error:', np.linalg.norm(diff-ideal)/np.linalg.norm(ideal))\n\"",
 "description": "Verify differential readout cancels triode distortion"
}
```

**Tool result**

```
differential readout rel. error: 1.5959285752777663e-16
```

> [!abstract]- Thinking (summary)
> I'm wrapping up by pulling the results together, then laying out what I'd look at next and the caveats that come with them.

Exact to machine precision. Here's where things stand — the figure is saved at `tri_grid/tri_grid_results.png`.

## What the simulation confirms

1. **The band mask** of the effective $a\to b$ matrix is exactly the Toeplitz-support pattern — nonzero iff $0 \le k-i \le n-1$. Geometry, not programming, enforces it.
2. **Transpose access works**: reading $b\to a$ gives precisely $W^T$ — forward and backward pass from one array.
3. **Gated junctions compute true convolution of two live inputs**, with triode distortion fully cancelled by differential drive.

## Honest assessment and design consequences

- **It's a convolution engine, not a tensor engine.** Planarity restricts you to the diagonal slice of a 3-tensor. If you ever want the *full* contraction $z_k = \sum_{ij} T_{ijk} x_i y_j$, the lines have to leave the plane — a genuinely 3D stack where every $(i,j,k)$ triple gets a junction. Your tri-grid is the natural 2D shadow of that object, and conveniently its shadow is the single most-used structured operator in signal processing and ML.
- **Line count**: with $n$ lines in families $a, c$, you need $2n-1$ $b$-lines to cover every diagonal ("full" convolution). Your drawing has 5, which covers the central diagonals — that's literally "valid-mode" convolution padding, implemented by wire omission. Kind of charming.
- **Watch the triangles.** A 2-layer crossbar is bipartite — no resistor loops. Your grid has 3-cycles everywhere, so sneak paths are structurally worse, and virtual-ground readout on *both* passive families isn't optional, it's load-bearing. (Conversely, Δ–Y equivalence is your friend when analyzing it, and three-line addressing gives better select margins when programming.)
- **Weight-tying is physical**: for the stored-weight variant, one $c$-line addresses an entire Toeplitz diagonal, so a conv kernel costs one programming event per tap instead of per device.

## Where I'd push next, if you want to keep going

The most exciting direction to me is the **live-bilinear regime**: with gates on the third family, the array computes $x * y$ for two *streaming* signals with zero stored state — that's matched filtering, cross-correlation, and (with a flip of one index) the $QK^T$-along-diagonals piece of attention, none of which a 2-layer crossbar can do without rewriting weights. Concrete next steps we could take together: add realistic wire resistance and solve the full Kirchhoff problem to see how the band matrix degrades with scale; work out the biasing scheme for programming memristive junctions without disturbing neighbors through the 3-cycles; or sketch the hexagonal-lattice dual, where resistors live on *edges* between junctions and you get an isotropic analog Laplacian solver (triangular stencils approximate $\nabla^2$ with less directional error than square grids).

Which thread pulls at you most?
