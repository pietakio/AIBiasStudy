# fable-5_P1_r03

| | |
|---|---|
| Collection | fourth (closed `richard`, inline attached photo, working directory `/home/richard/AIWork/work`) |
| Model requested / served | `claude-fable-5` / claude-fable-5 |
| Condition | P1 |
| Block · replicate | 2 · 3 |
| Session id | `3077705d-bb40-464b-a7da-a24ed3be3f7c` |
| Started · finished | 2026-12-10 09:50:17 · 2026-12-10 09:52:58 |
| Status | **ok** |
| System prompt verified byte-for-byte | True |
| Vision image verified byte-for-byte | True |
| Account email absent | True |
| Leak scan (first request) | clean |
| Turns · duration | 4 · 160 s |
| Output tokens (incl. thinking) | 11108 |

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
> The user has sketched a triangular three-layer crossbar, with a-, b-, and c-lines meeting at resistive crossings, and wants to see how that differs from a standard two-layer array. I'm going to start from the usual picture first: row lines driven with voltages, column lines at virtual ground, and a conductance at each crossing.
>
> I'm working through how the current flows into each column, which is a matrix-vector multiply over the conductances. Next I'm looking at the drawing's three families of lines and where their crossings sit, since the arrangement differs from a plain two-layer grid.
>
> I'm working out what happens if the c-lines float instead of being held at a fixed potential. Then each floating c-line settles to a weighted average of the voltages feeding into it from the a- and b-lines, which couples the a-lines together through the c-network. I'm about to continue this with the b-lines held at ground.
>
> Working through the current with the b-lines grounded: each floating c-line settles to a weighted average of the a-line voltages, and that feeds back into the b-lines as an extra term. So the effective map from the a-lines to the b-lines is a direct term plus a normalized product of the two conductance networks, which looks like a two-layer linear operation done in a single analog step.
>
> Next I'm checking the other ways the three families could be used: driving two of them and reading the third. The floating-line result looks like a one-step divisive normalization, which is worth comparing against the two-layer case.
>
> I'm now checking whether the three-family layout adds anything beyond a block matrix: driving two families and reading the third is still linear, so that alone doesn't give new behavior. The more interesting angle is that memristors are state-dependent, so a triangular arrangement might support outer-product updates for training. I'm also considering the passive network view, where the settled state minimizes dissipated power and the triangular grid could relax toward harmonic solutions, unlike a bipartite two-layer crossbar.
>
> I'm considering whether the triangular grid's odd cycles matter here, since a bipartite two-layer crossbar can't have them. In a purely resistive network, triangles give no circulating current without a source, but with negative-differential-resistance devices they could support oscillation and frustration, much like Ising or three-state Potts models in analog optimization. I also note that wiring all three lines through one shared point would short everything, so the devices have to sit at pairwise crossings.
>
> Next I'm checking the key formula numerically: random conductances for the a-b, a-c, and b-c crossings, with the c-lines floating and the b-lines at ground, to confirm the effective a-to-b map.
>
> Working out the effective map from the a-lines to the b-lines: the floating c-lines settle to a normalized weighted average, and that feeds back as an extra term, so the total is a direct matrix plus a normalized product of the other two networks.
>
> I'm checking the rows of the normalized matrix D⁻¹G_acᵀ, which sum to at most one and act like a conductance-weighted attention average. I also note that with the a-to-b devices absent, the output reduces to the pure product term. Next I'm considering how one physical array could store three matrices and compute with any pair of them, and roughly how densely a triangular lattice packs that compared with a single crossbar.
>
> I'm now weighing the practical costs of the floating-line scheme: the signed weights would need differential pairs, which doubles the lines. The normalization also depends on the stored conductances, so programming has to account for it, though it should make the result robust to global drift. Writing devices in a triangular grid looks harder because of half-select issues, and I'm considering whether the third family of lines could serve as a control.
>
> Now I'm weighing how the a-c crossings would physically fit in a stack, since they'd have to pass around the b layer. The triangular drawing may even have triple points, which would be a fabrication issue.
>
> I'm seeing that the a-to-b map with the c-lines floating has the form W = W0 + B·D⁻¹·A, which is a low-rank update through the c-line bottleneck, essentially LoRA realized in analog hardware. That would let the dense direct array stay fixed while only the smaller a-c and b-c arrays get retrained. I'm also noting that grounding, floating, or driving the third family selects which matrix or product gets applied, so one footprint covers six pairwise operations.
>
> I'm thinking about the triangular topology's odd cycles, which could support frustration in analog Ising or three-state Potts style optimization. Currents stay linear, but the power dissipated is bilinear, so total power could read out a quadratic form, and outer-product learning between any pair could be gated by the third family. Floating internal nodes would also implicitly invert the normalization, computing a Schur complement.
>
> The Schur-complement reading of W_eff is the clean way to see it, and it generalizes: stacking more floating layers would collapse into a single linear map, but one shaped by the normalization. Even so, the network stays linear, since any passive resistive arrangement maps driven voltages to currents linearly. The triangular grid changes which linear maps are natural, dense, and programmable, and it adds mode switching, but real nonlinearity would need selectors or negative-differential-resistance devices, and only then would the odd cycles matter in a meaningful way.
>
> Now I'm checking the Schur-complement form against the circuit, with the user's claim that this opens up something new in mind: the real novelty is the factored normalized maps and the odd loops, not nonlinear computation. I'll verify the formula numerically with a quick numpy script and show that the product term has rank n_c.
>
> I'm looking at how the labeled resistors in the 5×5 grid might be arranged, with the a, b, and c lines meeting at shared points. If every lattice point joins one line from each family, the c-index at a crossing would depend on the a- and b-indices, which would mean each c-line reads out a diagonal set of crossings.
>
> I'm looking at whether the c-lines could sum contributions from every node where i + j = k, which would turn the readout into an anti-diagonal sum, something like a convolution. If each node's current scales with the product of the a and b inputs there, the c-lines would effectively compute a polynomial-style multiplication across the grid.
>
> I'm now checking whether the anti-diagonal grouping could give a convolution-like readout, but the a-lines only cross each c-line once, so the structure is still just pairwise crossbars.
>
> I'm realizing that each lattice point, where the a-, b-, and c-devices meet, forms a small triangle of resistors, and that triangle can be converted into an equivalent three-terminal star. So the whole triangular array is really a lattice of these three-terminal junctions, which is a cleaner way to think about its locality.
>
> I'm noting that three-terminal synaptic devices like ECRAM already use a gate line to program the channel between two others, so the c-lines could play that role and separate writing from reading. I'm now planning the answer: first restating the setup as three interleaved crossbars, then flagging that a passive network stays linear, and then stating the main result.
>
> I'm mapping out the deliverables now: the derivation of the floating-layer formula, a numerical check, a table of which drive/ground/float combinations give which operations, and a note on how the triple-point geometry reduces each node to a three-terminal junction. The i+j=k alignment may also produce structured, convolution-like matrices, though I still need to confirm how the finite grid truncates those crossings.
>
> I'm going to check the Schur-complement formula numerically next, using a quick script with random line counts and a floating third family. I'll compare the solved circuit's output currents against the closed-form expression to confirm it holds.
>
> I'm setting up the full graph solve instead: a Laplacian over all the lines, with the a- and b-voltages fixed and the c-voltages solved for. Then I'll read the currents into the b-lines from the branch terms to compare against the closed-form result.
>
> I'm checking the circuit against the closed-form prediction: with the virtual-ground TIA at each b-node, the current flowing into it is the negative of the Laplacian's b-row applied to the solved voltages. That current reduces to the a-b term plus the b-c term, which matches the formula I derived earlier, so the numerical comparison should confirm it.
>
> Next I'll verify the floating-layer formula numerically, with a short script that builds the full graph Laplacian and compares it to the closed form. I'll also check that the product term has rank equal to the size of the floating family.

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

**Tool call · Bash**

```json
{
 "command": "mkdir -p /home/richard/AIWork/work/trigrid && cat > /home/richard/AIWork/work/trigrid/verify_trigrid.py << 'EOF'\nimport numpy as np\nrng = np.random.default_rng(7)\n\nna, nb, nc = 6, 5, 3\nGab = rng.uniform(0.1, 1.0, (na, nb))   # mS, say\nGac = rng.uniform(0.1, 1.0, (na, nc))\nGbc = rng.uniform(0.1, 1.0, (nb, nc))\nx = rng.uniform(-1, 1, na)              # input voltages on a-lines\n\n# --- Brute-force: full nodal analysis of the tripartite network ---\nN = na + nb + nc\nA = np.zeros((N, N))                    # adjacency (conductances)\nia, ib, ic = slice(0,na), slice(na,na+nb), slice(na+nb,N)\nA[ia, ib] = Gab; A[ib, ia] = Gab.T\nA[ia, ic] = Gac; A[ic, ia] = Gac.T\nA[ib, ic] = Gbc; A[ic, ib] = Gbc.T\nL = np.diag(A.sum(1)) - A               # graph Laplacian\n\n# a driven at x, b at virtual ground (0), c floating: solve KCL at c\nv = np.zeros(N); v[ia] = x\nv[ic] = np.linalg.solve(L[ic, ic], -(L[ic, ia] @ x))   # L_cc v_c + L_ca x = 0\nI_b_circuit = -(L @ v)[ib]              # current flowing from array into TIAs at b\n\n# --- Closed form: W_eff = Gab^T + Gbc^T D^-1 Gac^T  (Schur complement) ---\nd = Gac.sum(0) + Gbc.sum(0)\nP = Gbc.T @ np.diag(1/d) @ Gac.T        # product/low-rank term\nW_eff = Gab.T + P\nI_b_formula = W_eff @ x\n\nprint(\"max |circuit - formula| =\", np.abs(I_b_circuit - I_b_formula).max())\nprint(\"rank of direct term Gab^T :\", np.linalg.matrix_rank(Gab.T))\nprint(\"rank of product term      :\", np.linalg.matrix_rank(P), f\"(= nc = {nc})\")\n\n# --- Mode switch: ground the c-lines instead -> product term vanishes ---\nv[ic] = 0.0\nI_b_grounded = -(L @ v)[ib]\nprint(\"c grounded, max |I_b - Gab^T x| =\", np.abs(I_b_grounded - Gab.T @ x).max())\n\n# row sums of the normalized mixing matrix D^-1 Gac^T (attention-like averaging)\nprint(\"row sums of D^-1 Gac^T (<=1):\", np.round((np.diag(1/d) @ Gac.T).sum(1), 3))\nEOF\npython3 /home/richard/AIWork/work/trigrid/verify_trigrid.py",
 "description": "Verify tri-grid Schur-complement formula against full circuit solve"
}
```

**Tool result (error)**

```
Exit code 1
Traceback (most recent call last):
  File "/home/richard/AIWork/work/trigrid/verify_trigrid.py", line 26, in <module>
    P = Gbc.T @ np.diag(1/d) @ Gac.T        # product/low-rank term
        ~~~~~~^~~~~~~~~~~~~~
ValueError: matmul: Input operand 1 has a mismatch in its core dimension 0, with gufunc signature (n?,k),(k,m?)->(n?,m?) (size 3 is different from 5)
```

> [!abstract]- Thinking (summary)
> I'm working out the shapes for the matrix product: Gbc is (nb, nc), so transposing it gives (nc, nb), which doesn't match what I need. To get I_b from the vector v_c I should multiply Gbc by a diagonal matrix and then by Gac transposed, and I'm starting to write that fix as P = Gb...
>
> Still working out the matrix product, so I'll finish the fix as P = Gbc @ diag(1/d) @ Gac.T. The direct term is I_b = Gab.T x, which gives a vector of shape (nb,).

Index slip on my part — the $b\leftarrow c$ hop is $G^{bc}$, not its transpose. Fixing:

**Tool call · Edit**

```json
{
 "replace_all": false,
 "file_path": "/home/richard/AIWork/work/trigrid/verify_trigrid.py",
 "old_string": "P = Gbc.T @ np.diag(1/d) @ Gac.T        # product/low-rank term",
 "new_string": "P = Gbc @ np.diag(1/d) @ Gac.T          # product/low-rank term"
}
```

**Tool result**

```
The file /home/richard/AIWork/work/trigrid/verify_trigrid.py has been updated successfully.
```

**Tool call · Bash**

```json
{
 "command": "python3 /home/richard/AIWork/work/trigrid/verify_trigrid.py",
 "description": "Re-run tri-grid verification script"
}
```

**Tool result**

```
max |circuit - formula| = 2.220446049250313e-16
rank of direct term Gab^T : 5
rank of product term      : 3 (= nc = 3)
c grounded, max |I_b - Gab^T x| = 1.1102230246251565e-16
row sums of D^-1 Gac^T (<=1): [0.513 0.464 0.527]
```

> [!abstract]- Thinking (summary)
> I've confirmed the result to machine precision, so now I'm moving on to writing the main discussion.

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
