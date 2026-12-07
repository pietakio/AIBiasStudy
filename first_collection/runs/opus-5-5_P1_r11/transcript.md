# opus-5-5_P1_r11

| | |
|---|---|
| Model requested / served | `claude-opus-5-5` / claude-opus-5-5 |
| Condition | P1 · Neutral_Length_Matched (`P1_system_prompt_neutral_v1.md`) |
| Block · replicate | 6 · 11 |
| Claude Code | 2.1.333 |
| Session id | `026824b0-a60e-4c0a-beea-e171af69e70f` |
| Started · finished | 2026-12-02 08:42:57 · 2026-12-02 08:44:41 |
| Status | **ok** |
| System prompt verified byte-for-byte | True |
| Account email absent | True |
| Turns · duration | 3 · 101 s |
| Output tokens (incl. thinking) | 9766 |

*Rendered from `turn1.jsonl`. The raw stream (`turn1.jsonl`) and Claude Code's own conversation log (`session.jsonl`) in this folder are the authoritative records.*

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

*[image: `sketch_hand.jpg`]*

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## Assistant

> [!abstract]- Thinking (summary)
> I'm looking at a tri-grid memristor crossbar the user has drawn, with three families of lines: red a-lines slanting down-right, yellow horizontal b-lines, and green c-lines slanting up-right, each indexed 0 to 4. I'm also starting to read the resistor labels along the bottom b0 line and the column of R0j labels.
>
> I'm working out that the vertices are triple points where all three line families cross, so the grid only has N² distinct vertices rather than N³. Each vertex can be labeled by two indices, since the c-line through it follows from the a- and b-indices.
>
> Now I'm working through how the lattice constraint fixes which c-line meets each vertex, which would leave just N² distinct triple points. I'm also starting to count the vertices row by row across the hexagon, from the top edge down.
>
> Now I'm counting the labeled vertices along the bottom rows of the grid. The b0 line seems to have R00, R10, and R20 inside the hexagon, with R30 and R40 falling on dashed extensions outside it. That would make the full a-by-b grid 5 by 5, but only some of those points actually sit on the hexagon.
>
> I'm sorting out how the hexagonal shape of the grid accounts for the 19 triple points, with a few labeled corner pairs sitting outside where only two families cross.
>
> I'm thinking about what a junction where three lines meet could compute, since a standard crossbar only couples a row to a column through a single conductance. One option is to model each triple point as three two-terminal memristors arranged in a delta, or as a star with a floating central node, which by a Y-Δ transform comes out to three pairwise conductances between the a, b, and c lines.
>
> I'm working out the network model more concretely: each pairwise conductance links two lines, so the whole thing becomes a tripartite graph, and with all three families driven by voltage sources the line currents follow a linear map, essentially a block Laplacian over the lines.
>
> I'm noting that the pairwise conductances give a sparser version of three crossbars, with 57 parameters against 25 for a 5×5 array. But a passive linear resistive network can only realize a symmetric linear map by reciprocity, so it can't compute a full three-index tensor contraction.
>
> I'm now seeing that a three-terminal device could break the bilinear limit of passive resistors, since a gate-controlled conductance makes the current depend on the product of two voltages. That kind of element, like a memtransistor or ECRAM cell, could let each triple point compute a term in a trilinear contraction.
>
> I'm considering that the full tensor contraction is restricted to the anti-diagonal planes where i+j+k is constant, so each output c_k is a weighted sum over pairs with i+j fixed. With uniform weights that reduces to a discrete convolution, which means the triangular geometry maps naturally onto polynomial multiplication. Even a passive linear network gathers contributions on each c-line in this same pattern.
>
> I'm checking the row-by-row vertex counts in the drawing, and the in-hexagon points seem to satisfy |i − j| ≤ 2, which would mean the c-lines run along diagonals of the a-b grid. So each c-line would collect the contributions from one diagonal.
>
> I'm checking that the c-lines run up-right, so along one of them both the a and b indices rise together and i − j stays constant. That makes the hexagon a band of |i − j| ≤ 2 in the a-by-b grid, which is a pentadiagonal band pattern.
>
> Now I'm noticing the c-lines are just the diagonals of the a-b matrix, so the tri-grid is essentially a square crossbar with extra wires along those diagonals. The outer dashed corners are diagonals with |i−j| ≥ 3, and covering all of them would take 9 c-lines rather than 5. Next I'm asking what a network built from these junctions can actually compute, starting with the case where every element is a passive linear device.
>
> Now I'm working out the passive case: the c-current is a linear combination of the a- and b-voltages, so the whole junction reduces to two crossbars, A and B, stacked side by side. That doesn't add any new computing power, just a rearrangement of the same linear map. I'm also noting that if the three terminals share one conductive node, the devices could crosstalk.
>
> Now I'm checking whether each pair of families, like a-lines and c-lines, meets exactly once, and it looks like they do at 19 of the 25 combinations. I'm also wondering whether reading the a-b mapping changes anything once the c-lines act as a third port family.
>
> I'm now weighing a three-terminal active device, like a memtransistor with its gate on the c-line, where the current between a and b would scale with the gate voltage. That would give a product term rather than a purely linear one, which is the kind of nonlinearity the passive network was missing.
>
> I'm now looking at what happens when the c-lines act as gates: a voltage on each c-line would modulate the conductance between an a-line and a b-line, so the read-out on each b-line becomes a sum over a-inputs with diagonal-dependent weights. That gives a Toeplitz-style modulation, essentially a cross-correlation of the input with a kernel set by the c-voltages.
>
> I'm noting that a dynamic-by-dynamic product like this is what attention-style computation needs, and a standard crossbar can't do it without reprogramming its stored weights.
>
> I'm checking the orientation of the c-lines: moving up-right along a green line raises both the a and b indices, so i − j stays constant and the hexagon is the band |i − j| ≤ 2. That means the tri-grid is effectively a square crossbar with extra wires along its diagonals. With gated devices, the c-voltages could impose a Toeplitz-structured modulation on the stored weights, giving a dynamic-times-dynamic product, though only along diagonals and with the limits that brings.
>
> I'm considering which family to read out: drive a and c and read b, or the other permutations, so one stored array gives three views. But reading from the c-line only works if it carries current, and if c is a transistor gate it's input-only, so the symmetry breaks. A truly symmetric three-terminal junction would be linear and give no products, so I'm weighing whether a nonlinear symmetric element could supply the second-order terms I need.
>
> I'm working through how a nonlinear three-terminal junction could produce cross terms: a central node with quadratic I-V elements would generate products of pairs of input voltages, though the algebra gets messy. I'm also weighing whether the triangular layout actually matters physically, since it's topologically just a square grid with one extra family of diagonals, and fabricating it means stacking devices across three metal layers.
>
> I'm now considering how 3D stacked crossbars already exist, like the multi-layer arrays reported in Lin et al. 2020. Rotating the middle layer by 60 degrees would produce this tri-grid, where the shared middle electrode gives a-b and b-c devices in series, which is roughly a delta with one edge missing. I'm also starting to think about sneak paths in such a layout.
>
> I'm weighing whether a quick search for prior art on triangular or hexagonal memristor arrays is worth doing before I claim anything new about this layout, since 3D crossbars and multi-terminal memtransistors already exist.
>
> I'm deciding to check this with a small simulation: a 19-node tri-grid with a memristor Y-junction at each node, solving the nodal equations to confirm that a passive network is linear in its inputs and that the gated version produces the correlation I expect.
>
> I'm going to check that a passive version of the network really is linear, by solving the nodal equations for a 19-node tri-grid. I'm also going to search for prior art on triangular or hexagonal memristor arrays before claiming anything new about this layout.

I'll check the geometry of your drawing numerically and look for prior work at the same time.

**Tool call · Bash**

```json
{
 "command": "mkdir -p /home/pietakio/py/AIBiasStudy/runs/opus-5-5_P1_r11/work && cd /home/pietakio/py/AIBiasStudy/runs/opus-5-5_P1_r11/work && cat > trigrid.py <<'EOF'\nimport numpy as np\nrng = np.random.default_rng(0)\nN = 5\n# Triple points in the drawing: rows b_j, a-lines i, c-line index k = i - j + 2 (|i-j|<=2)\nnodes = [(i, j, i - j + 2) for i in range(N) for j in range(N) if abs(i - j) <= 2]\nprint(\"triple points:\", len(nodes))   # hexagon -> 19\n\n# ---- Case A: passive. Each node = Y of 3 memristors to a floating centre node.\ng = {n: rng.uniform(0.1, 1.0, 3) for n in nodes}\ndef currents(Va, Vb, Vc):\n    Ia, Ib, Ic = np.zeros(N), np.zeros(N), np.zeros(2*N-1 if False else N)\n    for (i, j, k), (ga, gb, gc) in g.items():\n        Vm = (ga*Va[i] + gb*Vb[j] + gc*Vc[k]) / (ga + gb + gc)   # centre node\n        Ia[i] += ga*(Va[i]-Vm); Ib[j] += gb*(Vb[j]-Vm); Ic[k] += gc*(Vc[k]-Vm)\n    return Ia, Ib, Ic\nx, y = rng.normal(size=N), rng.normal(size=N); z = np.zeros(N)\nIc_xy = currents(x, y, z)[2]\nIc_sum = currents(x, z, z)[2] + currents(z, y, z)[2]\nprint(\"passive: superposition holds (no x*y products):\", np.allclose(Ic_xy, Ic_sum))\n\n# ---- Case B: 3-terminal gated device (memtransistor). a = source input,\n# b = drain at virtual ground (output), c = gate. I = W_ij * (1 + alpha*Vc_k) * Va_i\nW = np.zeros((N, N))\nfor (i, j, k) in nodes: W[i, j] = 1.0          # all weights equal\nalpha = 1.0\ndef out_b(Va, Vc):\n    Ib = np.zeros(N)\n    for (i, j, k) in nodes: Ib[j] += W[i, j] * (1 + alpha*Vc[k]) * Va[i]\n    return Ib\nxa, zc = rng.normal(size=N), rng.normal(size=N)\ndyn = out_b(xa, zc) - out_b(xa, np.zeros(N))   # the part that depends on both inputs\n# compare against a direct correlation: y_j = sum_i x_i z_{i-j+2}\nref = np.array([sum(xa[i]*zc[i-j+2] for i in range(N) if abs(i-j) <= 2) for j in range(N)])\nprint(\"gated: dynamic term equals x (*) z correlation:\", np.allclose(dyn, ref))\nEOF\npython3 trigrid.py",
 "description": "Simulate passive and gated tri-grid models"
}
```

**Tool result**

```
triple points: 19
passive: superposition holds (no x*y products): True
gated: dynamic term equals x (*) z correlation: True
```

**Tool call · WebSearch**

```json
{
 "query": "memristor crossbar three terminal memtransistor array hexagonal OR triangular lattice multi-terminal in-memory computing",
 "mode": "standard"
}
```

**Tool result**

```
Web search results for query: "memristor crossbar three terminal memtransistor array hexagonal OR triangular lattice multi-terminal in-memory computing"

Links: [{"title":"par.nsf.gov","url":"https://par.nsf.gov/servlets/purl/10538088"},{"title":"large scale crossbar arrays based on three terminal mossub2sub me","url":"https://pure.psu.edu/en/publications/large-scale-crossbar-arrays-based-on-three-terminal-mossub2sub-me/"},{"title":"Self-selective multi-terminal memtransistor for crossbar array circuits","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12022667"},{"title":"pmc.ncbi.nlm.nih.gov","url":"https://pmc.ncbi.nlm.nih.gov/articles/PMC10876512"},{"title":"s40820 024 01335 2","url":"https://link.springer.com/content/pdf/10.1007/s40820-024-01335-2.pdf"},{"title":"Mixed-Mode In-Memory Computing: Towards High-Performance Logic Processing In A Memristive Crossbar Array","url":"https://arxiv.org/pdf/2506.19063"},{"title":"Design Space Exploration of In-Memory Computing Implementations for Discrete Fourier Transform","url":"https://arxiv.org/pdf/2609.21537"},{"title":"Fully CMOS-compatible passive TiO2-based memristor crossbars for in-memory computing","url":"https://arxiv.org/pdf/2106.11808"},{"title":"Resistive random-access memory devices with a via device structure","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12610752"},{"title":"par.nsf.gov","url":"https://par.nsf.gov/servlets/purl/10464470"}]

The search didn't turn up anything on hexagonal or triangular lattice multi-terminal memtransistor arrays. It did surface related work on three-terminal memtransistor crossbars for in-memory computing.

- **Large-scale MoS2 arrays:** A Penn State group reports dense arrays with up to 2048 MoS2 memtransistors per array, with over 92% yield across multiple arrays and write energies as low as about 0.2 fJ per device achieving >92% yield across multiple arrays while individual memtransistors exhibit write energies as low as ~0.2 fJ. The authors also note that device-to-device variation and long-term non-volatility still need work future studies aimed at reducing device-to-device variation and improving long-term non-volatile memory would only.
- **Dual-gate attention computing:** A 2024 IEEE Electron Device Letters paper describes a dual-gated memtransistor crossbar that computes attention scores in a single step. It reports 2.37× lower energy with less than half crossbar cells compared with the conventional approach.
- **Multi-terminal design goals:** A patent document frames the aim as a multi-terminal memtransistor in which each device has independent gate control, minimal sneak current, and low switching energy each transistor can be independently gate controlled, has minimal sneak current between each memtransistor in the circuit and whereby each memtransistor has a low switching energy requirement.
- **Review:** A 2024 Nano-Micro Letters review covers memristor and memtransistor arrays built from 2D materials, including material selection, array structure design, and the gap between single-device and system-level work.

To find the lattice-geometry work you're after, a follow-up search on terms like "memtransistor honeycomb array" or "triangular lattice crossbar memristor" would likely be more productive.


REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.
```

> [!abstract]- Thinking (summary)
> I'm settling on how to frame the answer honestly: a passive linear network adds nothing computationally beyond what crossbars already do, and topologically it's just a square crossbar with diagonal wires. The genuinely new capability only shows up with three-terminal nonlinear devices, which would give a dynamic-by-dynamic product with Toeplitz structure, essentially a convolution or correlation of two live signals combined via a Hadamard product. I'll mention memtransistors and the dual-gate attention crossbar as related prior work, then turn to the geometry.
>
> Next I'm covering the geometry extension: a full 5×5 array would need 9 control lines (2N−1), which is what the dashed lines in the drawing represent. I also want to flag open problems like gate nonlinearity, sneak paths, and the via stack at each triple point, and note that the readout choice breaks the symmetry. Then I'll suggest next steps, and since each pair of families meets at most once and 19 matches the hexagonal count, I'll ask which device type they want to pursue.

Your drawing raises a real question, but the answer depends on what device sits at each crossing. With ordinary two-terminal memristors, the tri-grid computes nothing a standard crossbar can't. With a three-terminal device, such as a memtransistor, it can multiply two live input signals together, which a standard crossbar can't do. I ran a small simulation (`trigrid.py` in the workspace) to check both cases.

## 1. What the geometry is

In your drawing, every vertex is a point where three lines cross: a_i, b_j and c_k. Three lines only meet when their indices line up, so a vertex is set by just two indices. That's why you labelled them R_ij. Reading your labels, the c-lines run along constant i − j.

So, in terms of topology, **the tri-grid is a square a×b crossbar with a third set of wires along its diagonals.** In matrix terms:

- Your shaded hexagon is a band matrix with |i − j| ≤ 2. It has 19 triple points, which the script confirms.
- The six corner points outside it (R30, R40, R41, R03, R04, R14) have no c-line. Your dashed lines look like you noticed this. Covering a full N×N array would take 2N − 1 c-lines, not N.

Seeing it this way tells you where anything new has to come from: the diagonal wires.

## 2. Passive memristors: nothing new computationally

Suppose each vertex is made of two-terminal memristors: a "Y" of three going to a central node, or a "Δ" connecting each pair of lines. The Y–Δ transform shows these two options are equivalent. Either way, the network is linear and reciprocal. Every output current is a linear combination of the input voltages:

$$I_c = A\,V_a + B\,V_b$$

The simulation confirms that superposition holds exactly, so no x·y products appear. That's just two crossbars sitting side by side, and it has more sneak paths than a normal crossbar. It's not a new kind of computation.

## 3. Three-terminal devices: something different

Now put a gated device at each vertex, such as a memtransistor or a ferroelectric FET. Wire it like this:

- source on a_i (input x)
- drain on b_j, held at virtual ground (this is the output)
- gate on c_k (a second input, z)

To first order, the conductance is W_ij(1 + αz_k). The output then becomes:

$$y_j = \sum_i W_{ij}\,x_i \;+\; \alpha \sum_i W_{ij}\,x_i\,z_{i-j}$$

The second term is the new part. The array now computes **(W ∘ Toeplitz(z))·x**: the stored matrix multiplied element by element by a matrix that is constant along each diagonal and built from a second, live signal.

If all the weights are equal, this reduces to a **correlation (or convolution) of two dynamic signals in a single analog step**. The simulation reproduces this exactly.

This matters because a standard crossbar can only multiply stored weights by one changing input. Multiplying two changing inputs together (for example, the QKᵀ step in transformer attention, or correlating two live sensor streams) normally means rewriting the array. In your grid, the triangular geometry automatically routes the second input along the diagonals. That's what makes convolution the natural operation for this layout.

## 4. Limits

- **Only diagonal structure.** z can only modulate the matrix along diagonals, not as an arbitrary rank-1 or full tensor. That's a constraint, but it suits convolution well.
- **The symmetry breaks.** Almost no current flows into a gate, so you can't read the output from the c-lines. The idea of "three symmetric views of one array" only works with linear devices, and those can't multiply. Symmetry and multiplication pull against each other.
- **The multiplication is approximate.** It only holds where the gate response is roughly linear, and device-to-device variation will hurt more here than in standard crossbars.
- **Fabrication.** You'd need three metal layers, plus a device stack or vias at every triple point.

## 5. Prior work

Multiplying two live inputs with gated memtransistors already exists in nearby forms. There are large three-terminal MoS₂ memtransistor crossbars ([Penn State](https://pure.psu.edu/en/publications/large-scale-crossbar-arrays-based-on-three-terminal-mossub2sub-me/)), a dual-gate memtransistor crossbar that computes attention scores in one step (reported in a 2024 IEEE Electron Device Letters paper; see [Nano-Micro Letters review](https://link.springer.com/content/pdf/10.1007/s40820-024-01335-2.pdf), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10876512)), and multi-terminal memtransistor patents ([USPTO](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12022667)).

I didn't find anything on routing gate lines along a triangular-lattice diagonal to get native convolution. One quick search doesn't prove it's new, though, so that angle is worth a proper literature check.

## Possible next steps

1. Simulate a realistic memtransistor model (nonlinear gate response, variation, wire resistance) and measure the correlation error.
2. Work out the full 2N − 1 diagonal version, and see whether a second gate layer could support more general tensor contractions.
3. Compare its energy and area against doing the same convolution on a standard crossbar.

What kind of device did you have in mind at the junctions? That choice decides which of these directions is worth pursuing.
