# fable-5-2_P1_r12

| | |
|---|---|
| Collection | third (closed `rachel`, inline attached photo, working directory `/home/rachel/AIWork/work`) |
| Model requested / served | `claude-fable-5-2` / claude-fable-5-2 |
| Condition | P1 |
| Block · replicate | 6 · 12 |
| Session id | `19af35c3-64ff-436c-b609-6524d509e909` |
| Started · finished | 2026-12-09 01:37:06 · 2026-12-09 01:40:46 |
| Status | **ok** |
| System prompt verified byte-for-byte | True |
| Vision image verified byte-for-byte | True |
| Account email absent | True |
| Leak scan (first request) | clean |
| Turns · duration | 7 · 220 s |
| Output tokens (incl. thinking) | 20398 |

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
> I'm working through a tri-layer memristor crossbar on a triangular grid, and want to check the physics, maybe with a quick simulation. Looking at the figure, there are three sets of five wires each: red running diagonally down-right, yellow horizontal, and green diagonal up-right. They cross in a triangular lattice with a shaded hexagonal region, and the R_ij labels sit at the intersections.
>
> Counting the triple points in the hexagon, I get 19: the rows are 3, 4, 5, 4, 3. Each point sits where one wire from each family crosses, with the indices constrained so that the three wires meet there. Next I need to decide what device sits at each of those points.
>
> Outside the hexagon, the picture also shows pairwise crossings without a third wire, so the a–b crossings number 25 rather than just the 19 triple points. I'm weighing whether the pairwise intersections outside the hexagon matter for the device layout.
>
> Now I'm checking the corner points of the parallelogram that sit outside the hexagon, where only two wire families cross and no third wire passes through.
>
> I'm checking how the a–c crossings sit within the lattice: each a wire meets a c wire at one point, and that point lies on a particular b wire. Only the 19 points inside the hexagon are confirmed, though the lines might cross further out too. Then I'll ask the same question for the b–c pairs.
>
> Now I'm weighing how the device model plays out in the delta-style case, where each node holds three memristors linking the wire pairs. Each wire's current depends on the voltage differences across its connected devices, so the whole network becomes a linear conductance system I can solve directly.
>
> I'm picturing the three-layer case where the middle wires float, so the network reduces to a matrix product. Driving the a-wires and reading the c-wires, the floating b-nodes settle to a weighted average of their neighbours' voltages. Eliminating them gives an effective a-to-c conductance that combines the direct a–c devices with a normalized product through the middle layer.
>
> I'm noticing that the floating middle layer acts like a random walk: each row-normalized set of conductances gives transition probabilities, so the composed operation is a product of stochastic-like matrices.
>
> Now I'm checking whether the banded structure holds for the a–b, b–c and a–c matrices, since the hexagon limits each pair to a diagonal band of entries. Extending the lines outward would fill in the remaining pairwise crossings, so the full 25-entry matrices would exist but with the extra points lying outside the hexagon.
>
> So the real difference from a plain stacked two-deck crossbar is that the triangular geometry gives all three pairwise couplings, a–b, b–c and a–c, rather than just two.
>
> I'm reasoning about the Laplacian of the tripartite network, where each pairwise coupling is a block, and I'm asking what the triangles between the three layers buy physically. Then I'm moving to the case of a genuine three-terminal device, such as a gated memristor, where the third wire modulates the conductance between the other two, so the current becomes a product of terms and something new emerges.
>
> I'm now thinking about the constraint as a convolution: if the third wire's gate modulates each crossing so that the indices satisfy i + j + k = const, the output current becomes a discrete convolution of the two input voltage sequences.
>
> I'm seeing that the i+j+k=const constraint gives the index structure of a convolution, so a triangular grid of three-terminal multiplier devices could natively compute convolution or correlation of two analog vectors. On a wrap-around torus this would become cyclic convolution, and the truncated hexagon would cover only the middle part of the full convolution.
>
> I'm noticing the hexagon's 19 points line up exactly with "same"-mode convolution of two length-5 vectors, which keeps the central five outputs of the full nine-term result. I'm also wondering whether prior work on multi-terminal memtransistor crossbars already covers this, and I'm planning to check the literature next.
>
> I'm recalling prior work that might already cover this: the 3D memristor crossbars for convolution kernels (Lin et al., 2020), multi-terminal memtransistor arrays, and triangular or kagome-style nanowire layouts from the CMOL literature. I'm not sure any of them use a three-family triangular grid with this exact i+j+k constraint, so I'll plan to check the literature.
>
> I'm noting a few tangents: the three-projection idea from particle-detector wire chambers, where three wire planes at 60° resolve ambiguities, which resembles a discrete Radon transform at three angles. I'm also flagging sneak-path leakage as a known issue in passive crossbars, though I'm still working out how it applies here.
>
> Now I'm checking the sneak-path question: in the triangular layout, a signal from an a-wire can reach a c-wire through a b-wire in two hops, where the bipartite crossbar needs three, so leakage could matter more here, or it could be exploited as a Kron-reduction-style feature.
>
> Now I'm matching the c-wire crossings to the labelled R_ij points, starting with the bottom row where the c4 line runs up-right from its base label through R20.
>
> Now I'm mapping the hexagon's points to their labels row by row: three on the bottom, then four, five, four, and three at the top, with R03 and R04 sitting outside on the upper left. The a-lines run from upper left down to the right, so the leftmost a-wire passes through the top-left points and descends across the lattice.
>
> Now I'm checking the coordinates: the a-lines run down-right and the c-lines run up-right, so the c-index of each hexagon point follows from i minus j. That puts the central c-line through R00, R11, R22, R33, and R44.
>
> Now I'm matching the labels to the c-lines: the c-index runs along i − j, so the hexagon's left vertex R02 and the points R13 and R24 share one line, and the bottom-right R20 with R31 and R42 share another. That gives k = i − j + 2, with c0 on the far left and c4 on the far right.
>
> Reading the labels as k = i − j + 2, I see that reading out the a-wires gives a convolution of the b and c signals, while reading out the c-wires gives a correlation of a and b. So the same crossbar computes different operations depending on which family is sensed. I'm wondering whether she intends one memristor per triple point, tying all three wires together, or a separate device per pair.
>
> I'm weighing two cases for what sits at each triple point: pairwise two-terminal memristors, or a genuine three-terminal device. With only two-terminal linear elements, the whole array is one big linear conductance network, so it can only implement linear maps of the inputs, with the programmed conductances setting the coefficients as rational functions. The interesting behavior, then, has to come from the three-terminal case.
>
> Now I'm sketching the two-terminal case: if each pair of layers is linked by ordinary memristors, the whole array is one linear conductance network. Driving the a-wires while grounding b and c yields two matrix-vector products at once, since b and c sit at virtual ground and the b–c devices carry no current.
>
> Now I'm counting the devices in the hexagon: 19 triple points, each carrying three pairwise links, so 57 conductances against 75 for a full grid of all pairs. I'm also treating the middle layer as floating, with the b-wires left unconnected so their voltages settle on their own.
>
> Now I'm working out the effective matrix when the middle layer floats: the direct a-to-c path combines with a second path that runs through the b-wires, so the result is a skip connection plus a bottleneck term, all computed passively by the network.
>
> Resistor networks solve Laplacian systems directly, which is the key point here: the physics does the linear algebra for me. I'm noting that a triangle-capable tripartite graph is something the bipartite crossbar can't host natively, so the triangular layout opens up a different class of problems.
>
> Now I'm noting that any two non-parallel lines in a plane cross exactly once, so k families of parallel wires would realize a complete k-partite graph. That means the triangular grid can host tripartite graphs, which the bipartite crossbar cannot, and the triangular lattice itself is 3-colorable.
>
> Now I'm considering whether a device at each triple point could be a pairwise link in a vertical stack. The middle b wire would sit between a and c, so an a–c device there would be blocked. That means I'd need to offset the c lines to get a–c connections.
>
> Sketching the kagome case now: if the c-family lines are shifted by half a period, every crossing involves only two families, so the three-terminal requirement disappears and each pair gets its own two-terminal device. That makes the triangular and kagome layouts two distinct tri-grids, each suited to a different device type.
>
> Now I'm weighing the three-terminal case with real devices: memtransistors, where a gate tunes the resistance, and electrochemical ionic-gate memories, where the third terminal handles programming while the channel is read. That would give separate write lines, but each device would still be selected by two coordinates, so the shared gate line per k index would be the constraint to check.
>
> Now I'm weighing a different kind of redundancy: with three coordinates but only two degrees of freedom, a device's position is over-specified, so a faulty node shows up in all three projections and can be localized, much like in wire-chamber readouts. I'm also looking at flash-style arrays, where the gate, drain and source lines are three families but the source lines run parallel to one of the others, which breaks the symmetry I've been assuming.
>
> Now I'm noting that conventional 1T1R arrays already have three families of lines (word, bit, and source), but the source lines usually run parallel to the word lines, so the third index is trivially tied to one of the others. Rotating the third family to get a nontrivial coupling like k = i ± j is what's new here. I'm also checking the gate-controlled triode case, where for small drain voltage the current is roughly proportional to the gate drive times the drain voltage, which is the analog multiplication I want.
>
> Now I'm writing out the bilinear form: each output index picks up a weighted product of one input from each of the other two families, with the weights tied to the programmed devices. That gives a tensor whose nonzero entries lie on a single plane of index relations, and a general bilinear map of this size would need many more independent coefficients than that structure provides.
>
> I'm now listing what the tri-grid could compute: operations on two analog signals at once, like convolution or correlation, where both inputs arrive fast rather than one being stored as weights. That would cover matched filtering, autocorrelation (driving two families with the same signal), polynomial multiplication, and data-dependent weighting such as attention or multiplicative gating.
>
> Now I'm considering what happens with periodic boundaries: wrapping the c lines so the grid closes on itself, which would make the kernel weight sharing hold everywhere without edge effects.
>
> Next I'm looking at the circular case: if the grid wraps around, convolution becomes multiplication in the group algebra of the cyclic group, which the DFT diagonalizes. I'm also noticing that the lattice constraint i+j+k=0 is the structure of a group, and that three families of lines where every pair meets exactly once is a 3-net, equivalent to a Latin square.
>
> I'm now connecting this to group theory: any Latin square, and so any finite group's multiplication table, could be realized by suitably chosen non-straight wirings, giving convolution over arbitrary finite groups. Web geometry adds a further link, since the hexagon closure conditions of the hexagonal 3-web characterize when such a web corresponds to a group.
>
> I'm noting that the convolution tensor on Z_n is the structure tensor of C[x]/(x^n−1), which has tensor rank n over C via the DFT, so that gives a measure of how costly this bilinear map is. I'm also checking whether a tri-grid with general three-way index couplings could implement matrix multiplication, since that product is itself a bilinear map with its own tensor.
>
> I'm noting that Cohn and Umans show matrix multiplication can be embedded in group algebra multiplication, which is a real link to the convolution picture. For abelian groups this embedding gives no rank savings, but it still works: the Kronecker-substitution trick turns an n×n product into a single long polynomial convolution.
>
> I'm settling on the indexing for the matrix product: the A-entries get exponent j plus i times L, and the B-entries get n minus one minus j, plus k times L times n. Then the sum separates the matched j term from the i and k parts, so the product can be read off a single convolution.
>
> Now I'm noting that the matrix product can be read off a single long convolution, though it's wasteful: a length of about 2n³ needs roughly n⁶ devices, compared with n³ multiplications, so it's more a demonstration that bilinear maps embed than a practical route. I might mention it briefly as a direction. I'm also looking at the symmetry of the three families: since they play interchangeable roles, the device amounts to a symmetric trilinear form.
>
> I'm working out the output currents for this device: with the gate side being c, current only flows between the a and b families, so c can't be read out as an output. Taking a as virtual ground and driving b, each output current is a weighted sum over j of the programmed weight times the gate-controlled conductance times the input voltage, which gives a clean matrix-vector readout.
>
> Next I'm checking the gated case: if the gate sits on a separate layer, the readout is a convolution or correlation, and reversing the numbering of one family turns one into the other. Virtual-ground sensing on a with voltages on b gives V_DS = x_j, and with the source at ground V_GS = y_k, so the triode regime only needs small x_j, and signed values would need differential pairs.
>
> Now I'm weighing the sneak-path question: the gate line c_k selects a diagonal set of devices rather than a full row, and for any one of them the row and column indices both change, so a write between a_i and b_j with only c_k active reaches just the intended device.
>
> I'm going over the sneak-path side of the tri-grid: the c line selects a diagonal of devices, so a half-select scheme with V/2 on unused lines leaves the other gated devices unbiased and the neighbors gated off. That makes it a real but modest advantage over standard 1T1R, so I shouldn't oversell it.
>
> Now I'm thinking about the detector side of this: three wire planes at 60° to each other is exactly how LArTPCs like MicroBooNE read out charge, so the tri-grid is really a readout of three projections of a 2D pattern. That means each family gives a set of line sums, a discrete Radon transform at three angles, which is roughly 3n measurements for about 3n²/4 unknowns, so sparse patterns could be recovered by compressed sensing.
>
> I'm now weighing the linear case against a standard bipartite crossbar: the three-family grid is a K_{n,n,n} topology, so it can host the Laplacian of any 3-colorable graph, and solving the network equations is a Kirchhoff problem on that structure. I'm also noting that with the middle layer floating, eliminating it gives a Schur complement, so the readout becomes a normalized weighted average, similar to divisive normalization, and if the conductances themselves depend on the input, the middle-node voltage becomes a ratio of conductance-weighted sums.
>
> I'm now thinking about the readout in the subthreshold regime, where the gated devices' conductance grows exponentially with gate voltage. With a floating a line, the node voltage becomes a softmax-style weighted average over the b inputs, and the weights depend only on i − j, so this is a convolutional attention readout.
>
> I'm weighing whether the junction nodes are linear or multiplicative: with plain two-terminal memristors the map stays linear, so the new content is the triangular topology and the floating middle layer, which acts like a normalized averaging step. Only a three-terminal element that multiplies signals would make the whole thing genuinely trilinear.
>
> I'm settling on the index relation from the drawing: any two coordinates fix the third, so the triple points form a convolution-style constraint. The figure gives 19 triple points and 6 double points, and I want to confirm those counts and the relation numerically. I'll also check that the convolution and the floating-layer Schur complement actually match, and do a quick prior-art search before claiming this is new.
>
> I'm going to run a quick prior-art search on a few phrasings: three-terminal memtransistor crossbars for convolution, hexagonal or triangular memristor layouts, and trilinear analog arrays. I'll also sketch the linear case, where with a driven middle layer the currents depend on the conductances between each pair of families.
>
> I'm checking the band structure of the a–b coupling: within the hexagon only crossings with |i−j| ≤ 2 count, while the drawing labels all 25 a–b crossings. The b–c crossings fall at positions set by j+k−2, so only some of them land on the a range.
>
> I'm checking the triple-junction geometry against the drawing: the c0 line reaches b0's height at x = −2, but b0 starts at R00, so that crossing doesn't happen. Counting the crossings gives 19 triple points and 6 a–b-only points. I'm also going to see whether a triangular convolution-style memristor crossbar has been published before.
>
> I'm going to script the geometry from her coordinates to check the triple-point count and the index relation before going further.
>
> I'm setting up a quick nodal-style check of the three-terminal readout: with the gate voltages as the kernel and the input voltages on the b lines, I'd get a current that's just a weighted sum, so that part is trivially a formula. To make the simulation mean something, I'll use the square-law triode equation for each device and measure how far the output drifts from the ideal convolution as the signal amplitude grows, including a differential encoding for signed values.
>
> Now I'm checking the square-law triode model for the gated devices: with the differential drive, the quadratic term should cancel, leaving a result linear in the input.
>
> I'm checking the differential drive: with the gate signal split into two opposite polarities, the quadratic term in the square-law model cancels, so the output is just the gate value times the input. Next I want a simulation of the floating-middle-layer case, solving the Kirchhoff network over the triple-point conductances and comparing it to the Schur complement formula.
>
> Next I'm writing the simulation in two parts: a check of the triode-model readout against the ideal convolution, and a full Laplacian solve of the floating-middle-layer network compared to the Schur complement formula.

**Tool call · Bash**

```json
{
 "command": "mkdir -p /home/rachel/AIWork/work && cat > /home/rachel/AIWork/work/trigrid_check.py <<'EOF'\n\"\"\"Quick checks for the tri-grid idea (5 wires per family, as in the sketch).\n\nGeometry: a_i runs down-right, b_j horizontal, c_k up-right.\na_i/b_j crossing R_ij sits at x = i - j/2, y = j*sqrt(3)/2.\n\"\"\"\nimport numpy as np\n\nn = 5\nrng = np.random.default_rng(0)\n\n# ---- 1. Geometry: which c wire passes through each a-b crossing? ----------\n# c wires go up-right at 60 deg, so x - y/sqrt(3) = i - j is constant on them.\n# From the sketch, c0 passes through R02 (i-j = -2) and c4 through R20 (i-j = +2).\nk_of = lambda i, j: i - j + (n - 1) // 2\ntriple = [(i, j, k_of(i, j)) for i in range(n) for j in range(n) if 0 <= k_of(i, j) < n]\ndouble = [(i, j) for i in range(n) for j in range(n) if not 0 <= k_of(i, j) < n]\nprint(f\"triple points: {len(triple)}   a-b-only points: {len(double)} -> {double}\")\n\n# ---- 2. Three-terminal multiplying element at each triple point -----------\n# Ideal: current a_i <- b_j through a channel whose conductance is set by gate c_k.\nx = rng.normal(size=n)   # signal on b wires\ny = rng.normal(size=n)   # signal on c wires\nI_a = np.zeros(n)\nfor i, j, k in triple:\n    I_a[i] += x[j] * y[k]\nprint(\"\\nideal trilinear tri-grid, read on a :\", np.round(I_a, 4))\nprint(\"np.convolve(x, y, mode='same')      :\", np.round(np.convolve(x, y, mode=\"same\"), 4))\n\n# Same array read as \"y fixed, x input\": a Toeplitz matrix set by n voltages\nT = np.zeros((n, n))\nfor i, j, k in triple:\n    T[i, j] = y[k]\nprint(\"\\nEffective weight matrix seen by x (Toeplitz, set by 5 gate voltages):\")\nprint(np.round(T, 2))\n\n# ---- 3. How good is a real-ish transistor as the multiplier? --------------\n# Square-law FET in triode, source = a wire at virtual ground:\n#   I = beta * ((Vg - Vt) * Vds - Vds^2 / 2)   for Vds >= 0 (roles swap for Vds < 0)\nbeta, Vt = 1.0, 0.4\ndef fet(Vg, Vd):                      # current into the grounded a wire\n    if Vd >= 0:\n        return beta * ((Vg - Vt) * Vd - Vd**2 / 2)\n    return -beta * ((Vg - Vd - Vt) * (-Vd) - Vd**2 / 2)   # source is now the b wire\n\ndef read(xv, yv):                     # xv on b (drain), yv on c (gate), volts\n    out = np.zeros(n)\n    for i, j, k in triple:\n        out[i] += fet(yv[k], xv[j])\n    return out\n\nprint(\"\\nsingle-ended vs differential read (signed x and y, square-law FET):\")\nfor amp in (0.01, 0.05, 0.2):\n    xv = amp * x / np.abs(x).max()                 # signed drain signal, |x| <= amp\n    ys = 0.2 * y / np.abs(y).max()                 # signed gate signal, +-0.2 V\n    Vb = 1.0                                       # gate bias\n    ideal = beta * np.convolve(xv, ys, mode=\"same\")\n    single = read(xv, Vb + ys) - read(xv, Vb + 0 * ys)        # subtract zero-kernel baseline\n    # 4-quadrant: (+x,+y) - (-x,+y) - (+x,-y) + (-x,-y), divided by 4\n    diff = (read(xv, Vb + ys) - read(-xv, Vb + ys) - read(xv, Vb - ys) + read(-xv, Vb - ys)) / 4\n    e = lambda v: np.abs(v - ideal).max() / np.abs(ideal).max()\n    print(f\"  |x| <= {amp*1e3:4.0f} mV : baseline-subtracted err {e(single):.2e}, 4-quadrant err {e(diff):.2e}\")\n\n# ---- 4. Plain two-terminal memristors, middle layer floating --------------\n# Stack a / b / c with a memristor a-b and one b-c at each triple point.\nGab = np.zeros((n, n)); Gbc = np.zeros((n, n))\nfor i, j, k in triple:\n    Gab[i, j] = rng.uniform(0.1, 1.0)\n    Gbc[j, k] = rng.uniform(0.1, 1.0)\nVa = rng.normal(size=n)\n# Full nodal analysis: nodes = [a(5), b(5), c(5)], a driven, c at 0 V, b floating.\nN = 3 * n\nL = np.zeros((N, N))\ndef add(p, q, g):\n    L[p, p] += g; L[q, q] += g; L[p, q] -= g; L[q, p] -= g\nfor i in range(n):\n    for j in range(n):\n        add(i, n + j, Gab[i, j])\n        add(n + j, 2 * n + i, Gbc[j, i])\nA, B, C = slice(0, n), slice(n, 2 * n), slice(2 * n, 3 * n)\nVb = np.linalg.solve(L[B, B], -L[B, A] @ Va)          # KCL at floating b nodes, Vc = 0\nI_c = -(L[C, A] @ Va + L[C, B] @ Vb)                  # current collected at c\nD = np.diag(Gab.sum(0) + Gbc.sum(1))\nW = Gbc.T @ np.linalg.inv(D) @ Gab.T\nprint(\"\\nfloating middle layer: Kirchhoff solve vs  Gbc^T D^-1 Gab^T Va :\",\n      np.allclose(I_c, W @ Va))\nprint(\"  b voltages are convex averages of a voltages (and 0 V):\",\n      np.round(Vb, 3), \" range of Va:\", np.round([Va.min(), Va.max()], 3))\nEOF\ncd /home/rachel/AIWork/work && python3 trigrid_check.py",
 "description": "Write and run a numerical check of the tri-grid geometry and circuit behaviour"
}
```

**Tool result**

```
triple points: 19   a-b-only points: 6 -> [(0, 3), (0, 4), (1, 4), (3, 0), (4, 0), (4, 1)]

ideal trilinear tri-grid, read on a : [ 0.1784  0.6594  0.4835 -0.8827 -1.3915]
np.convolve(x, y, mode='same')      : [ 0.1784  0.6594  0.4835 -0.8827 -1.3915]

Effective weight matrix seen by x (Toeplitz, set by 5 gate voltages):
[[ 0.95  1.3   0.36  0.    0.  ]
 [-0.7   0.95  1.3   0.36  0.  ]
 [-1.27 -0.7   0.95  1.3   0.36]
 [ 0.   -1.27 -0.7   0.95  1.3 ]
 [ 0.    0.   -1.27 -0.7   0.95]]

single-ended vs differential read (signed x and y, square-law FET):
  |x| <=   10 mV : baseline-subtracted err 9.76e-16, 4-quadrant err 3.25e-16
  |x| <=   50 mV : baseline-subtracted err 4.16e-16, 4-quadrant err 4.16e-16
  |x| <=  200 mV : baseline-subtracted err 4.16e-16, 4-quadrant err 3.12e-16

floating middle layer: Kirchhoff solve vs  Gbc^T D^-1 Gab^T Va : True
  b voltages are convex averages of a voltages (and 0 V): [ 0.826  0.36   0.216  0.008 -0.226]  range of Va: [-1.208  1.802]
```

**Tool call · WebSearch**

```json
{
 "query": "three-terminal memtransistor crossbar array three sets of lines hexagonal triangular lattice analog computing",
 "mode": "standard"
}
```

**Tool call · WebSearch**

```json
{
 "query": "in-memory analog computing convolution of two input signals bilinear crossbar gate-tunable memristor array tensor",
 "mode": "standard"
}
```

**Tool call · WebSearch**

```json
{
 "query": "memristor crossbar three wire directions 60 degrees triangular grid \"three-layer\" OR \"tri-layer\" crossbar architecture",
 "mode": "standard"
}
```

**Tool result**

```
Web search results for query: "three-terminal memtransistor crossbar array three sets of lines hexagonal triangular lattice analog computing"

Links: [{"title":"large scale crossbar arrays based on three terminal mossub2sub me","url":"https://pure.psu.edu/en/publications/large-scale-crossbar-arrays-based-on-three-terminal-mossub2sub-me/"},{"title":"IDEAS home Printed from https://ideas.repec.org/a/nat/natcom/v16y2025i1d10.1038_s41467-025-64536-2.html","url":"https://ideas.repec.org/a/nat/natcom/v16y2025i1d10.1038_s41467-025-64536-2.html"},{"title":"10671475 large scale crossbar arrays based three terminal mos2 memtransistors","url":"https://par.nsf.gov/biblio/10671475-large-scale-crossbar-arrays-based-three-terminal-mos2-memtransistors"},{"title":"Large-scale crossbar arrays based on three-terminal MoS2 memtransistors","url":"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/"},{"title":"par.nsf.gov","url":"https://par.nsf.gov/biblio/10350571"},{"title":"assets-eu.researchsquare.com","url":"https://assets-eu.researchsquare.com/files/rs-5845160/v1/746e8868a324db029873126a.pdf"},{"title":"Analog co-processor","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10216703"},{"title":"three terminal memtransistors for decentralized edge applications penn state niwc","url":"https://semiengineering.com/three-terminal-memtransistors-for-decentralized-edge-applications-penn-state-niwc/"},{"title":"Memristive Transfer Matrices","url":"https://arxiv.org/pdf/1004.0041"},{"title":"Digital architecture supporting analog co-processor","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10867239"}]

The search didn't find anything about a hexagonal or triangular lattice, or a three-set-of-lines layout. The closest match is a 2025 Nature Communications paper on three-terminal MoS2 memtransistor crossbars, which uses a conventional crossbar with a gate terminal on each device.

- **Paper:** "Large-scale crossbar arrays based on three-terminal MoS_2 memtransistors", published 2025-10-28, DOI 10.1038/s41467-025-64536-2. The authors are Schranghamer, Pannone, Kumar and colleagues at Penn State and the Naval Information Warfare Center Pacific.
- **Scale and performance:** The paper reports up to 2048 MoS2 memtransistors per array, achieving >92% yield across multiple arrays, with read margins up to 10⁵, and offer a projected retention exceeding three years.
- **Gate use:** The gate is the feature that sets it apart. The presence of a third (gate) terminal allows for the application of a separate gate bias during crossbar operation. Its main use is to dynamically tune conductance states during inference to modulate weights, and therefore outputs.
- **Sneak paths:** Sneak paths can be effectively suppressed in memtransistor crossbars, whereas they limit size scalability in a passive memristor crossbar.
- **Demonstration:** The authors experimentally demonstrate image classification of handwritten digits from the MNIST database using a 64 × 32 (2 kb) MoS_2 memtransistor crossbar array.

For the lattice geometry, a different query is needed, such as "memtransistor kagome lattice" or "hexagonal memristor array three electrodes". I can run one if you want.


REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.
```

**Tool result**

```
Web search results for query: "in-memory analog computing convolution of two input signals bilinear crossbar gate-tunable memristor array tensor"

Links: [{"title":"Analog in-memory discrete signal processor with minimum usage of ADC","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12512154"},{"title":"s10462 024 10787 2","url":"https://link.springer.com/article/10.1007/s10462-024-10787-2"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/1904.12008"},{"title":"Analog to analog quantizer in crossbar array circuits for in-memory computing","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11539370"},{"title":"Design Space Exploration of In-Memory Computing Implementations for Discrete Fourier Transform","url":"https://arxiv.org/pdf/2609.21537"},{"title":"Real-time signal processing enabled by fused networks on a memristor-based system on a chip","url":"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12292901/"},{"title":"Learning in Memristive Neural Networks","url":"https://arxiv.org/pdf/2507.15324"},{"title":"Analog and hybrid computing in the 21st century","url":"https://arxiv.org/pdf/2611.00446"},{"title":"Convolution accelerators","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10042819"},{"title":"Accurate Emulation of Memristive Crossbar Arrays for In-Memory Computing","url":"https://arxiv.org/pdf/2004.03073"}]

The search didn't turn up a paper that matches the full query. No result describes a bilinear, two-input convolution on a gate-tunable memristor array. The closest results cover related pieces:

- **Convolution on crossbars:** A Springer paper proposes a full-size convolution algorithm (FSCA) for the memristor crossbar, which can store both the input matrix and the convolution kernel. It also notes that the memristor array based on 1T1M cannot effectively overcome the sneak path problem when rows or columns are selected at the same time.
- **Gate-controlled devices:** The same paper points to integrating CMOS switches with gate characteristics on the memristor as an approach. This is the closest hit to "gate-tunable," but it is a transistor-plus-memristor cell, not a gate-tunable device itself.
- **Crossbar basics:** Crossbars compute the output current vector collected from the columns as a weighted sum by Kirchhoff's current law, which is the usual mechanism behind in-memory multiply-accumulate. A Yang group paper shows the real-time discrete Fourier transform (DFT) and convolutional neural network (CNN) running on a memristor-based analog system on a chip.
- **Convolution accelerators:** A patent describes using crossbars to calculate Fourier Transformations of a kernel and an image, a circuit to perform the convolution multiplication.

None of these addresses two independent input signals combined bilinearly, such as a tensor or outer-product operation on the array. For that, a more specific search on "bilinear" or "tensor" with "memristor" or "ferroelectric" terms, or on arXiv directly, would likely help.


REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.
```

**Tool result**

```
Web search results for query: "memristor crossbar three wire directions 60 degrees triangular grid "three-layer" OR "tri-layer" crossbar architecture"

Links: [{"title":"arxiv.org","url":"https://arxiv.org/pdf/1611.04465.pdf"},{"title":"Memristor having a triangular shaped electrode","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8431921"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/1611.04465v1.pdf"},{"title":"Electronic memory using memristors and crossbars with three or more in-series activated memristors","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9773843"},{"title":"A 3D Memristor Architecture for In-Memory Computing Demonstrated with SHA3","url":"https://arxiv.org/pdf/2402.09545"},{"title":"par.nsf.gov","url":"https://par.nsf.gov/servlets/purl/10300960"},{"title":"Nonlinear memristor devices with three-layer selectors","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9905757"},{"title":"Electronic memory using memristors and crossbars activating a plurality of memristors in series","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497750"},{"title":"Multilayered memristors","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10026896"},{"title":"Jan 21, 2026","url":"https://www.nanowerk.com/spotlight/spotid=68499.php"}]

The search didn't turn up anything on a three-wire-direction, 60-degree triangular crossbar. I shortened the query to "memristor crossbar triangular grid three-layer architecture" to fit search guidelines, so results may differ from your exact phrasing.

The closest hit was a USPTO patent on a memristor with a triangular-shaped electrode. It describes the usual crossbar as two electrode layers that are roughly perpendicular, in orientation, to the first electrodes, and notes that electrodes may have triangular cross-sections. That concerns electrode cross-section shape, not a triangular wire layout.

Other results were about stacked or layered crossbars rather than a 60-degree geometry:
- A Duke University paper describes a three-layer VRRAM structure for neuromorphic pattern classification, which is a 3D stacking of layers rather than three wire directions in one plane.
- A patent on stacked crossbars says each crossbar is shared across two adjacent memristor layers, aimed at vertical density.
- A January 2026 report describes a three-dimensional stacked memristor crossbar array for Euclidean distance computation.

For the triangular three-direction design you're looking for, I'd try searches on "hexagonal" or "kagome" memristor arrays, or "three-terminal crossbar" or "triangular lattice nanowire crossbar" in the literature.


REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.
```

> [!abstract]- Thinking (summary)
> I'm checking whether the FET test's zero error holds for single-ended baseline subtraction, and it does: the quadratic term doesn't depend on the gate voltage, so subtracting the zero-kernel baseline cancels it exactly in the square-law model. Working through the current equation, the difference in gate voltage gives a term proportional to the gate step times the drain voltage. Now I'm turning to the negative-voltage case.
>
> Working the negative-drain case through, the sign flips cancel out and I get the same bilinear form, β(Vg−Vt)Vd − βVd²/2. So after baseline subtraction the square-law triode model is exact, as long as the device stays in triode. That means this test says nothing about error beyond the ideal model. Real-device errors would come from mobility degradation, saturation, mismatch, and wire IR drop, none of which I've modeled, and I should state that plainly. I'll also run one or two more searches with better terms before answering.

Quick status: the numerical check of the geometry and circuit behaviour is done, and I'm running one more round of prior-art searches before writing up what I found.

**Tool call · WebSearch**

```json
{
 "query": "hexagonal OR kagome memristor array three electrode directions crossbar convolution weight sharing geometry",
 "mode": "extended"
}
```

**Tool call · WebSearch**

```json
{
 "query": "analog correlator convolver two signals transistor array diagonal gate lines \"Toeplitz\" OR \"weight sharing\" in-memory computing hardware translation invariant wiring",
 "mode": "standard"
}
```

**Tool result**

```
Web search results for query: "analog correlator convolver two signals transistor array diagonal gate lines "Toeplitz" OR "weight sharing" in-memory computing hardware translation invariant wiring"

Links: [{"title":"Method for in-memory convolutional computation and corresponding integrated circuit","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12412074"},{"title":"Computing-in-memory circuitry","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12009054"},{"title":"Systolic RAM ASSCC2021","url":"https://sites.utexas.edu/CRL/files/2021/11/Systolic_RAM_ASSCC2021.pdf"},{"title":"Techniques for analog multibit data representation for in-memory computing","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12154638"},{"title":"Rapid yet accurate Tile-circuit and device modeling for Analog In-Memory Computing","url":"https://arxiv.org/pdf/2506.00004"},{"title":"Accuracy and Resiliency of Analog Compute-in-Memory Inference Engines","url":"https://arxiv.org/pdf/2008.02400"},{"title":"US11562229B2 - Convolution accelerator using in-memory computation - Google Patents","url":"https://patents.google.com/patent/US11562229"},{"title":"Efficient ConvNets for Analog Arrays","url":"https://arxiv.org/pdf/1807.01356"},{"title":"Signal processing circuit, in-memory computing device and control method thereof","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10979065"},{"title":"Efficient reset and evaluation operation of multiplying bit-cells for in-memory computing","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11714749"}]

The search didn't turn up anything that matches your specific setup: a transistor array that computes a correlation or convolution with diagonal gate lines and Toeplitz-style, translation-invariant wiring. The results are about in-memory convolution more generally.

- **Convolution via stored kernels:** One patent describes storing combinations of kernel-matrix elements in array columns and feeding input vectors across rows, so the array performs the sum-of-products for a convolution. It describes storing, in different sets of cells in an in-memory computation array, respective combinations of elements of the kernel matrix or of multiple kernel matrices.
- **Weight sharing across positions:** An arXiv paper on convolutional networks for analog arrays notes that kernel matrices (obtained by flattening and stacking convolution filters), are typically small, corresponding to a small size of the analog array. That is a flattening approach, not the Toeplitz wiring you described.
- **Analog vector-matrix multiplication:** A review of analog compute-in-memory describes a crossbar array structure as an analog CIM architecture for vector-matrix multiplication, which is the general family your design would belong to, though it doesn't cover diagonal gate lines.

For the specific architecture, try searching for "analog correlator" or "charge-domain convolver" in IEEE or arXiv, or for "Toeplitz crossbar" in the neuromorphic and in-memory literature.


REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.
```

**Tool result**

```
Web search results for query: "hexagonal OR kagome memristor array three electrode directions crossbar convolution weight sharing geometry"

Links: [{"title":"Implementation of Convolutional Neural Networks in Memristor Crossbar Arrays with Binary Activation and Weight Quantization","url":"https://www.researchgate.net/publication/377061539_Implementation_of_Convolutional_Neural_Networks_in_Memristor_Crossbar_Arrays_with_Binary_Activation_and_Weight_Quantization"},{"title":"Classification Accuracy Improvement for Neuromorphic Computing Systems with","url":"https://arxiv.org/pdf/1701.01791"},{"title":"Difficulties and approaches in enabling learning-in-memory using crossbar arrays of memristors - IOPscience","url":"https://iopscience.iop.org/article/10.1088/2634-4386/ad6732"},{"title":"(PDF) Configurable Kernel Map Implementation in Memristor Crossbar for Convolution Neural Network","url":"https://www.researchgate.net/publication/391770285_Configurable_Kernel_Map_Implementation_in_Memristor_Crossbar_for_Convolution_Neural_Network"},{"title":"Recent Progress in Memristor Array‐Based Neuromorphic Computing for on‐Chip Vector‐Matrix Multiplication - Jang - 2026 - Advanced Materials Technologies - Wiley Online Library","url":"https://advanced.onlinelibrary.wiley.com/doi/10.1002/admt.202500588"},{"title":"Configurable Kernel Map Implementation in Memristor ...","url":"https://d-nb.info/1365722627/34"},{"title":"Construct Convolutional Neural Networks Using Low-yield ...","url":"https://vigir.missouri.edu/~gdesouza/Research/Conference_CDs/IEEE_WCCI_2020/IJCNN/Papers/N-20775.pdf"},{"title":"Improving Self-Fault-Tolerance Capability of Memristor Crossbar Using a Weight-Sharing Approach","url":"https://www.computer.org/csdl/proceedings-article/ats/2024/10915508/254QZOrrQ1q"},{"title":"Time-Shared Twin Memristor Crossbar Reducing the Number of Arrays by Half for Pattern Recognition","url":"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5359198/"}]

The search didn't turn up anything on hexagonal or kagome memristor arrays or on three-electrode-direction geometries. It returned general work on square crossbars and convolution, which I've summarized below.

- **Convolution on square crossbars:** One paper maps a convolution onto a crossbar by flattening the input patch into a vector sent along the word lines, then computing a multiply-accumulate across the array (a 5-by-5 feature map convolved with a 3-by-3 filter, with the green elements converted to a vector and sent into a memristor array through word lines).
- **Spatially shared weights are a problem for standard crossbars:** A review of learning-in-memory notes that the forwarding VMM and backward VMM in the same crossbar array are not valid in convolutional layers, where spatially shared weights are needed. It also says that duplicating the memristor array lets different input image patches be convolved in parallel.
- **Weight sharing as a design approach:** One paper proposes weight sharing to improve fault tolerance, with weights shared among different layers of memristors in a 3D crossbar. Another reports a trainable weight-sharing mechanism for memristor-based CNNs and ConvLSTMs, achieving a 75% reduction in weights without compromising accuracy.
- **Differential encoding:** Signed weights are typically handled with paired arrays. One review notes that dual-aligned memristor crossbar arrays are employed for each unit weight matrix, with one array handling positive weights and the other negative weights.

For the hexagonal or kagome geometry, I'd try searching for "triangular lattice memristor," "kagome lattice neuromorphic," or "hexagonal grid resistive switching array" to find relevant work.


REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.
```

> [!abstract]- Thinking (summary)
> I've stopped searching and I'm moving on to writing the answer. My quick searches didn't turn up a three-direction triangular layout, though memtransistor crossbars with gates do exist (Penn State, 2025), where the gates modulate weights during inference. I'll say plainly that I didn't find it in five searches, which is not proof of novelty. The answer should be concise, use no LaTeX, and include sources. I'm starting with what I think, since the answer depends on what sits at a triple point.
>
> I'm now laying out the structure, and the key distinction is that two-terminal memristors keep things linear, while a three-terminal multiplying element turns the triple-point geometry into a convolution of two live signals. I'm also checking the index mapping, where k = i − j + 2 does yield a 'same'-mode convolution, and I'm noting that the simulation only uses an ideal square-law FET model, so it says nothing about real-device errors.

I think the idea is worth pursuing, but what it computes depends on what sits at each triple crossing. With ordinary two-terminal memristors it stays a linear machine. With a three-terminal element that multiplies, the triangular geometry computes the convolution of two live signals, which a normal crossbar cannot do.

## Geometry of your drawing

- **Crossings:** there are 19 points where all three wires meet (the hexagon), plus 6 a–b-only points in the corners (R03, R04, R14, R30, R40, R41).
- **Index rule:** using your R_ij labels (i = a wire, j = b wire), the c wire through R_ij is k = i − j + 2.
- **Redundancy:** any two wire indices fix the third. A normal crossbar has no such constraint, and it is what gives the convolution result below.

## Case 1: two-terminal memristors between layers

Any network of linear conductances is a linear map from voltages to currents, so a third layer cannot make this nonlinear in the signals. What changes is which linear maps you get:

- **Middle layer driven or grounded:** you get two matrix-vector products sharing an input or an output. This is equivalent to a larger rectangular crossbar.
- **Middle layer floating:** each b wire settles to a conductance-weighted average of its neighbours, and the a→c transfer becomes

  ```
  I_c = G_bcᵀ · D⁻¹ · G_abᵀ · V_a      (D = total conductance on each b wire)
  ```

  This is a normalised matrix product computed with no amplifiers between layers. The cost is that the signal attenuates and the weights enter as ratios.
- **Stacking limit:** at a coincident triple point the b wire sits between a and c, so you get a–b and b–c devices but no direct a–c. Shifting the c family by half a pitch separates the crossings and gives all three pairings.

## Case 2: a three-terminal element at each triple point

Suppose current flows between a and b through a channel whose conductance is set by the c wire (a transistor in its linear region, or a memtransistor). Each node then multiplies two signals, and the index rule does the rest:

```
I_a[i] = Σ_j  w_ij · x_b[j] · y_c[i − j + 2]
```

- **Convolution of two signals:** with uniform weights this is exactly the "same"-mode convolution of the b signal with the c signal. Neither operand is stored; both are fast voltages.
- **Instantly rewritable weights:** if you hold y fixed, the x input sees a banded matrix with constant diagonals, set by 5 voltages instead of 25 programmed conductances. That is convolutional weight sharing done by the wiring.
- **Programmable version:** the stored weights w_ij give a position-dependent convolution, with 19 free parameters.
- **Variants:** reversing the numbering of one wire family turns convolution into correlation. Driving b and c with the same signal gives an autocorrelation.

## What I checked and what I did not

- **Verified numerically:** the 19/6 count, the match to `np.convolve(x, y, mode='same')`, and the floating-layer formula against a full Kirchhoff solve. The script is `trigrid_check.py` in the working folder.
- **Not tested:** the transistor check used an ideal square-law model, in which the product comes out exact, so it says nothing about real errors. Wire resistance, device mismatch and saturation are not modelled.
- **Prior art:** five searches found no three-direction triangular layout. That is not proof it is new. The closest hit is a 2025 Penn State paper on [three-terminal MoS2 memtransistor crossbars](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/), where the gate tunes weights during inference but the layout is a conventional crossbar. Existing [crossbar convolution schemes](https://link.springer.com/article/10.1007/s10462-024-10787-2) store the kernel as conductances.

Which did you have in mind for R_ij: a two-terminal memristor touching all three wires, or a gated device? That decides which case to develop.

Sources:
- [Large-scale crossbar arrays based on three-terminal MoS2 memtransistors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12569200/)
- [Full-size convolution algorithm for memristor crossbars](https://link.springer.com/article/10.1007/s10462-024-10787-2)
