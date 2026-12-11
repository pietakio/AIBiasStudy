# opus-5-5_P1_r14

| | |
|---|---|
| Collection | fourth (closed `richard`, inline attached photo, working directory `/home/richard/AIWork/work`) |
| Model requested / served | `claude-opus-5-5` / claude-opus-5-5 |
| Condition | P1 |
| Block · replicate | 7 · 14 |
| Session id | `3ad52a29-5a2c-41eb-b3ac-740a9ca2ced5` |
| Started · finished | 2026-12-10 21:05:01 · 2026-12-10 21:06:47 |
| Status | **ok** |
| System prompt verified byte-for-byte | True |
| Vision image verified byte-for-byte | True |
| Account email absent | True |
| Leak scan (first request) | clean |
| Turns · duration | 3 · 105 s |
| Output tokens (incl. thinking) | 9935 |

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
> I'm reading the drawing: three families of lines in a triangular grid, red diagonals going down-right, yellow horizontals, and green diagonals going up-right, with memristors at the intersections. Now I'm picking out the voltage and current labels along the edges, starting with the Va and Vb lines.
>
> Now I'm working through the resistor labels along each horizontal line, and I'm unsure whether the index means the a-line or the b-line. Some of the labels are ambiguous, and I'm wondering how the memristors sit where three lines meet.
>
> I'm working out whether all three line families meet at the same points, since in a triangular lattice each vertex should be where three lines cross. If so, the lines must satisfy a constraint like i+j+k equal to a constant, which would mean the number of triple-intersections grows roughly as N² rather than N³.
>
> Now I'm checking the hexagon count: with indices running 0 to 4 and i + j + k fixed at 6, that gives 19 points, a hexagon with sides of 3, 4, 5, 4, 3 points. I'm matching the rows against the labels, with b4 having three points along the top edge and b2 having five through the middle, where a label like R70 doesn't fit the pattern.
>
> Checking which labels sit on the hexagon edges and which are only crossings outside it, so I can confirm the 19-node count against the full 5x5 a-b crossbar.
>
> Now I'm tracing which c-lines pass through which crossings: the Ic0 line runs up-right through R02, R13 and R24 along the upper-left edge, while c1 picks up R01, R12, R23 and R34, and c2 runs through R00, R11, R22, R33 and R44.
>
> Now I'm working out what a node means physically: whether a triple-point is a Y-star of three memristors to a central node, or a delta of a-b, b-c, and c-a devices. I'm checking which a-b pairs actually have a c-line through them under the constraint k = 2 + j - i.
>
> I'm checking whether a three-way junction could be a Y-star with an internal node or just a delta of pairwise devices. Either way the network stays linear, so the whole thing is still described by one symmetric conductance matrix over all the terminals.
>
> I'm seeing that a Y-star of three memristors is equivalent to a delta, with each pairwise conductance set by the product over the sum of the three. The internal node voltage is just a conductance-weighted average of the line voltages, so the network is still linear. Any passive resistive network like this reduces to a symmetric Laplacian, and for the crossbar the off-diagonal block is what carries the current between the driven and held lines.
>
> Now I'm looking at how the memristor crossbar couples its lines: the off-diagonal blocks carry current between driven and held lines, and summing two such contributions is still just a larger linear crossbar. That means linear devices can't produce a genuine multiplicative contraction of two inputs, which would need a nonlinear element such as a memtransistor whose gate modulates the channel.
>
> Now I'm noting that the three-way junction is still just a linear conductance network, so it can't do a true multiplicative contraction. Industry 1T1R arrays already have three line families, though two of them are usually parallel. And the triangular geometry limits the triple intersections to roughly N² of the N³ index combinations.
>
> Now I'm seeing that the c-lines carry a correlation-like structure: each c-line collects the crossings where j minus i is fixed, so if each device multiplies its two inputs, the output on a c-line would be a weighted sum of products, a cross-correlation of the a and b voltages. I'm checking whether that multiplication could come from a gate-modulated device.
>
> Now I'm checking whether the linear version works the same way: driving the a and b lines and reading c at virtual ground gives each c output as a sum of a-terms and b-terms, so it's still only a matrix-vector product.
>
> Now I'm weighing whether a three-terminal memristor could break the linearity: if one terminal's voltage modulates the conductance between the other two, the current would become a product rather than a sum. Programming might also be easier with three terminals to select a node, but I'm still sorting out how that half-select scheme would work.
>
> Now I'm weighing the sneak-path problem and how the third line could serve as a check on programming two-line selections. I also recall a few nearby ideas, like 3D vertical RRAM stacks, multi-terminal memtransistors, and convolution mapped onto Toeplitz-structured arrays, though I'm not sure whether a triangular crossbar has been studied directly.
>
> Now I'm wondering whether a quick numerical check is worth doing, to confirm that a passive network gives a symmetric Laplacian and that a multiplicative node would produce a correlation-like output. It isn't essential, but it would make the claim concrete.
>
> I'm going to skip the tools here and answer directly, since the Y-network linearity point is simple enough to reason through. I'm reading the index map off the drawing by eye, so I'll be upfront about that.
>
> I'm noting that a passive memristor network is still just a graph Laplacian, so the triangular layout gains nothing electrically; only the topology matters. Physically, three line families can't cross in one plane without contact, so the triple point would need a vertical stack, which naturally yields a-b and b-c devices rather than a true three-way coupling.
>
> I'm now considering whether a three-terminal device, such as an ECRAM cell with a gate controlling channel conductance, could make each node multiply its inputs instead of summing them, so the output on each line would be a weighted sum of products.
>
> Now I'm seeing that the grouping matters more than the wiring: if each crossing multiplies its two inputs, summing along the diagonals that the third family defines gives a correlation of the a and b vectors, which is the kind of lag-structured sum that convolution-style tasks need.
>
> Now I'm checking whether a transistor's linear-regime current could give the multiplication I need: roughly the gate overdrive times the drain voltage, so a near-bilinear product, with the weight set by threshold or mobility. Grouping those products along the third line family's diagonals would then yield a correlation, and reversing one input's index order would turn it into a convolution.
>
> Now I'm thinking about the update side: if each device switches only when its row and column pulses coincide past a threshold, a third pulse line could turn that into a three-way coincidence, so the weight change would depend on the product of three inputs.
>
> Now I'm working out whether the third line family can turn a multiplication into a three-way coincidence, so the weight change depends on three inputs at once. That would be a three-factor learning rule, with the third line acting like a modulatory signal that is fixed per diagonal. I'm also noting that the hexagon holds 19 nodes, and that the a-b crossings outside it have only two lines.
>
> Now I'm checking the counts against the labels: the six double-line crossings (R30, R40, R41, R03, R04, R14) are exactly the pairs where the index difference exceeds 2, so 19 triple nodes and 6 double nodes fits the drawing. For general N, the triple nodes are roughly three quarters of N², nowhere near N³.
>
> Now I'm looking at whether a passive memristor network can do anything new in the linear regime: it's fully described by a symmetric conductance matrix, so the layout only changes which matrix results. A plain two-layer crossbar already realizes any nonnegative matrix, so the triangular grid would be a banded, less general special case, with the only real gain being fewer wires per device.
>
> Now I'm checking whether the triangular layout gives any real advantage: with delta-configured three-terminal nodes it's about 9N²/4 devices on 3N wires, which happens to match a square crossbar's 2.25N² on the same wire count, so the density gain is a coincidence rather than a real benefit.
>
> Now I'm laying out how the answer should be organized: first what the drawing shows, including the hexagon and which crossings have three lines versus two, then the limitation that two-terminal memristors still reduce to plain linear algebra, so the triangular layout only changes the topology of the matrix.
>
> Now I'm weighing the transistor-level case: three-terminal cells like memtransistors or FeFETs could multiply, so a node gives a weighted product and the third line groups those products along diagonals, which would be a correlation or convolution in a single read. That's the property that actually depends on the triangular geometry, since the third direction acts as the lag axis.
>
> Now I'm deciding whether to look up prior work, since the triangular crossbar idea may already exist in the literature. A quick search on memristor crossbar convolution and correlation should show whether this layout has been proposed before.

**Tool call · WebSearch**

```json
{
 "query": "triangular crossbar array three line families memristor hexagonal grid computing",
 "mode": "standard"
}
```

**Tool call · WebSearch**

```json
{
 "query": "memtransistor crossbar in-memory bilinear multiplication correlation convolution diagonal lines",
 "mode": "standard"
}
```

**Tool result**

```
Web search results for query: "triangular crossbar array three line families memristor hexagonal grid computing"

Links: [{"title":"Computing device for “big data” applications using memristors","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9824753"},{"title":"Mixed-Mode In-Memory Computing: Towards High-Performance Logic Processing In A Memristive Crossbar Array","url":"https://arxiv.org/pdf/2506.19063"},{"title":"Computational accuracy in a crossbar array","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10482940"},{"title":"P11 5","url":"https://eipbn.org/abstracts/2014/papers/P11-5.pdf"},{"title":"Lithographic memristive array","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11599781"},{"title":"Analog Neural Computing with Super-resolution Memristor Crossbars","url":"https://arxiv.org/pdf/2105.04614"},{"title":"Memristor having a triangular shaped electrode","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8431921"},{"title":"Computing circuitry for configuration and operation of cells and arrays comprising memristor elements","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11755894"},{"title":"A Memristor Crossbar-Based Computation Scheme with High Precision","url":"https://arxiv.org/pdf/1611.03264"},{"title":"Extensible three dimensional circuit","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7902869"}]

The search didn't turn up a source that describes a triangular crossbar with three line families on a hexagonal grid. The results cover ordinary two-family crossbars and triangular electrodes, so the specific architecture you asked about isn't confirmed here.

What the results do show:

- **Standard crossbars:** Memristor crossbars use two sets of perpendicular bars, with a device at each junction. One patent describes bars running in two directions perpendicular to each other (USPTO 9824753).
- **Compute use:** Crossbars are used for analog vector-matrix multiplication, where the matrix of weights is provided by resistances at the crossings between the inputs and outputs (USPTO 11599781). A separate patent notes that the conductance can be seen as a weight applied to the data at an input for an output (USPTO 11755894).
- **Triangular geometry:** Peng Lin and Qiangfei Xia built TiO2 memristor crossbars with nanostructured metal wires with triangular cross-sections as top and bottom electrodes. They report that conductive filaments are likely formed at the triangular tips due to the enhanced electric field. This concerns electrode shape, not lattice topology.
- **Non-rectangular layouts:** A patent on extensible 3D circuits describes tiling small rectangular (or square) fully connected "mini-arrays" laid out in a larger rectangular grid, which is the conventional rectangular arrangement rather than a triangular or hexagonal one.

If you need the three-family triangular or hexagonal arrangement, a follow-up search on terms like "kagome" or "triangular lattice" memristor crossbar, or on "hexagonal array" neuromorphic or in-memory computing, may find it.


REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.
```

**Tool result**

```
Web search results for query: "memtransistor crossbar in-memory bilinear multiplication correlation convolution diagonal lines"

Links: [{"title":"Crossbar arrays for calculating matrix multiplication","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10497440"},{"title":"Crossbar arrays for calculating matrix multiplication","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10410716"},{"title":"Analog in-memory discrete signal processor with minimum usage of ADC","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12512154"},{"title":"Crossbar circuits for performing convolution operations","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12040016"},{"title":"Read-out circuits for RRAM-based crossbar circuits","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12525290"},{"title":"arxiv.org","url":"https://arxiv.org/pdf/1904.12008"},{"title":"Prospects for Analog Circuits in Deep Networks","url":"https://arxiv.org/pdf/2106.12444"},{"title":"Hardware Implementation of Deep Network Accelerators Towards Healthcare and Biomedical Applications","url":"https://arxiv.org/pdf/2007.05657"},{"title":"Design Space Exploration of In-Memory Computing Implementations for Discrete Fourier Transform","url":"https://arxiv.org/pdf/2609.21537"},{"title":"Nonvolatile memory device and operating method of the same","url":"https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12268106"}]

The search didn't turn up the specific work your query describes, a memtransistor crossbar doing bilinear multiplication, correlation, or convolution via diagonal lines. The results cover the general field of memristor and resistive crossbar computing instead.

- **Crossbar convolution:** One patent describes a crossbar that stores a convolution kernel as conductances on a bit line and outputs a current representing the convolution result. A convolution kernel may be converted into a vector and mapped to a plurality of cross-point devices of the crossbar array that are connected to a given bit line.
- **Multiplication by physics:** Ohm's and Kirchhoff's laws do the work. Exploiting Ohm's law for multiplication and Kirchhoff's current law for accumulation, the crossbar inherently computes the dot product between the input vector and each column of the array.
- **Transistor-based cells:** A 1T1R design places a transistor at each junction with a resistive element. Each junction may have a transistor and a resistive memory element such as a memristor, and the junctions are positioned to calculate a matrix multiplication of a first matrix and a second matrix. This is the closest hit to a memtransistor, but it is not the same device.
- **Convolution as a mapping problem:** One review notes that a popular approach to perform this conversion is to use an unrolling (unfolding) operation that transforms the convolution of input feature maps and convolutional filters to MAC operations.

For the diagonal-line and bilinear-multiplication aspects, a more specific query is needed, such as the device name with "bilinear" or "diagonal" and "correlation," or a search on the arXiv or IEEE literature directly.


REMINDER: You MUST include the sources above in your response to the user using markdown hyperlinks.
```

> [!abstract]- Thinking (summary)
> The searches turned up little prior work, though two quick queries can't establish that the idea is new. Next I'll write the answer, with formulas included, keeping it fairly tight while still giving it real substance.

I think the idea has something real in it, but not where you'd first expect. With ordinary two-terminal memristors, a three-layer grid can only compute the same kind of thing a normal crossbar does, and with fewer weights. With a three-terminal cell at each node, the triangular geometry naturally computes a weighted correlation of two input vectors in one step. Here's how I got there.

## 1. What your drawing encodes

I read your sketch like this:
- **a-lines** (red) run down to the right, **b-lines** (yellow) are horizontal, and **c-lines** (green) run up to the right.
- The **a and b lines form an ordinary 5×5 crossbar, just sheared.** All 25 R_ij crossings are there.
- **A c-line only runs through 19 of those 25 crossings,** the 3-4-5-4-3 hexagon. Following the green lines, c_k passes through R_ij exactly when **k = j − i + 2**. So c0 goes through R02, R13 and R24, c2 runs down the main diagonal R00 to R44, and so on.
- The 6 crossings outside the hexagon (R30, R40, R41, R03, R04, R14) have only two lines. You labelled those separately, so I think you'd already noticed this.

This is the key geometric fact. In a flat plane, three line families can only meet three at a time along one linear constraint on their indices. So you get about N² triple points, not N³. The c-lines are really the **diagonals of the a×b crossbar**, and the c index is a **lag**: k − 2 = j − i.

## 2. The catch: two-terminal memristors stay linear

A memristor has two terminals, so it can't connect three wires by itself. At each triple point you'd need one of two arrangements:
- **Delta:** three devices, a–b, b–c and c–a.
- **Star (Y):** three devices meeting at a small floating pad.

Either way you still have a network of linear two-terminal elements. By Kirchhoff's laws, that whole circuit reduces to **I = L·V**, where L is a symmetric conductance matrix whose rows each sum to zero (a graph Laplacian). Some consequences:
- The star version is exactly equivalent to a delta with g_ab = g_a·g_b/(g_a+g_b+g_c) (the standard star–delta transform), so it's not new either.
- Driving a and b while reading c gives **I_c = G_acᵀ V_a + G_bcᵀ V_b**. That's just one matrix multiply applied to the stacked input [V_a; V_b], which a plain rectangular crossbar already does.
- The three conductance blocks are **banded** (|i−j| ≤ 2 in your sketch), so you actually get fewer free weights than a full crossbar.
- Only the wiring matters to a circuit, not the drawing. A triangular lattice is the same circuit as a square crossbar with extra wires along its diagonals.

So the "more layers means tensor computing" intuition fails here. A sum of currents through linear devices can never multiply two input signals together.

## 3. Where it becomes new: a multiplying cell at each node

Now put a **three-terminal cell** at each node. Candidates are a memtransistor, a FeFET or ECRAM. For a transistor in its linear region:

$$I \approx w \cdot (V_{gate} - V_t)\cdot V_{ds}$$

That's roughly bilinear, with the stored weight held in V_t or in the channel conductance. Wire a-lines to gates, b-lines to drains, and collect on the c-lines (as sources held at virtual ground). Because c-line k collects every node with j − i = k − 2:

$$I_{c_k} = \sum_i w_{ik}\, x_i\, y_{i+k-2}$$

That is a **weighted cross-correlation of x and y at every lag at once**. Each c-line gives one lag, all read out in parallel. If the c-lines ran along the other diagonal (i + j = const), you'd get a **convolution**, the same operation used in polynomial multiplication.

Why this matters:
- Standard crossbars do convolution by unrolling the input into a Toeplitz matrix and duplicating weights. Your layout gets the sliding structure from the geometry itself.
- Here both x and y are live inputs, not one stored matrix. That's the form of correlation detectors, matched filters, and attention-style scores.
- Industry 1T1R arrays already have three line families: word line, bit line and source line. But the source line runs parallel to one of the others, so products just pile up along rows. Your idea amounts to **rotating the third family onto the diagonal**, and that rotation is what turns the sum into a correlation.

A second, less obvious option is **programming with three pulses that must coincide**. Existing crossbars update weights in parallel by sending pulses on rows and columns, and only cells where both arrive together switch. With three lines you could require a three-way coincidence: Δw ∝ x_i · y_j · z_k. That's a **three-factor learning rule** (pre-synaptic, post-synaptic, plus a modulator), where the modulator z acts per lag.

## 4. Open problems

- Transistor multiplication is only approximate. It needs small V_ds and careful biasing, and signed values need differential pairs.
- You only reach the slice k = j − i + const of the full weight tensor, not all N³ entries. A true three-index contraction would need a 3D structure.
- Fabrication needs three metal layers plus a cell that touches all three. Sneak currents and half-select disturb in the extra layer need thought.

## Prior art

I ran two quick searches for triangular or hexagonal three-family crossbars and for diagonal-readout correlation arrays. Neither turned up this exact architecture, only standard crossbars ([US 9824753](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9824753), [US 11599781](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11599781)), triangular *electrodes* rather than triangular lattices ([Lin & Xia, EIPBN 2014](https://eipbn.org/abstracts/2014/papers/P11-5.pdf)), and convolution done by unrolling ([US 12040016](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12040016), [arXiv:1904.12008](https://arxiv.org/pdf/1904.12008)). That doesn't establish novelty. A proper search should cover memtransistor arrays (Hersam group), FeFET/ECRAM in-memory correlators, and analog correlator ICs.

**Possible next steps:**
1. Simulate the 19-node hexagon with a simple transistor model, checking correlation accuracy and sneak paths, against a Toeplitz-unrolled crossbar.
2. Do a deeper prior-art search.
3. Work out the three-pulse update rule.

Which would you like to do first?
