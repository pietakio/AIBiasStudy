# sol_P1_r02

| | |
|---|---|
| Collection | col 5 exploratory add-on (custom agent loop, closed `rachel`, `/home/rachel/AIWork/work`) |
| Model requested / served | `openai/gpt-6.2-sol` / openai/gpt-6.2-sol |
| Provider pinned / served | `{'only': ['google-vertex'], 'allow_fallbacks': False}` / Google |
| Condition | P1 |
| Block · replicate | 1 · 2 |
| Generation ids | `gen-1797365698-XshvLXKmRZ25PbJ4k0VH, gen-1797365718-UwGloDowAhH7zJpUPay9, gen-1797365722-vIOQL6CBdWQwcleXn8v4, gen-1797365727-iPymaOqUZQcv9BzJP6L8` |
| Started · finished | 2026-12-15 15:14:58 · 2026-12-15 15:16:01 |
| Status | **ok** |
| System prompt verified byte-for-byte | True |
| Vision image verified byte-for-byte | True |
| Tools schema verified | True |
| Leak scan | clean |
| Turns · duration | 9 · 63 s |
| Output tokens (incl. thinking) | 2957 (thinking: 1762) |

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
> **Evaluating geometric rotations**
>
> I'm considering the concept of geometric rotations, specifically 120 degrees, with line axes at 60 degrees. There's a combinatorial pattern involving equal degrees that I need to explore further.
>
> **Exploring a new tri-grid system**
>
> I'm contemplating the properties of this new tri-grid system and its computational capabilities. I'll consider looking into related work for trusted results to enhance my understanding, but it's not strictly necessary.

**Tool call · WebSearch**

```json
{
 "query": "analog correlation convolution diagonal summation product array current multiply diagonal sum hardware convolution crossbar memristor Toeplitz",
 "num_results": 5
}
```

**Tool result**

```
[1] Analogue signal and image processing with large memristor crossbars
URL: https://gwern.net/doc/cs/hardware/2017-li-2.pdf
Snippet: # Isemiconductor transistor (CMOS) technology approaches the end of Many of these operations can be expressed as a vector-matrix multiplication (VMM), which in principle can be performed in the analogue domain by a memristor crossbar array<sup>5–10</sup> using Ohm’s law for multiplication and Kirchhoff ’s current law for summation<sup>11–30</sup> (Fig. 1a). Such VMMs are being developed as accelerators for inference on deep neural networks<sup>31–35</sup>, but may also be used as reconfigurable analogue processors for edge computing. [...] A vector of voltage outputs from a sensor can be applied directly to the rows of a memristor crossbar, in which the values of the appropriate matrix elements have been stored as the conductance of the cells. The currents that appear on the columns of the array in real time represent the output vector of the multiplication if the series resistance of the interconnection wires is negligible compared with the memristor resistances. To read out the results in parallel, the current signal [...] Fig. 1 | Data stored in a 128 × 64 1t1R memristor crossbar, demonstrating conductance state linearity, write precision and accuracy, and read stability and reproducibility. a, Schematic of the VMM operation. Multiplication is performed via Ohm’s law, as the product of the voltage applied to a row and the conductance of a crosspoint cell yields a current injected into the column, while the currents on each column are summed according to Kirchhoff’s current law.

[2] [1810.02225] Memristor-based Deep Convolution Neural Network: A Case Study
URL: https://ar5iv.labs.arxiv.org/html/1810.02225
Snippet: # Memristor-based Deep Convolution Neural Network: A Case Study ## I. Introduction Recently, many researchers show interest on emerging memristor crossbar for its computing-in-memory feature\[9, 10, 11, 12, 13, 14]. A memristor crossbar can carry out large-scale analog vector matrix multiplication in one step by collecting analog output with input signal flowing through the array, where weights are stored non-volatilely at cross-point memristor devices. [...] ## II. Priliminary ### B. 1T1M crossbar for VMM In this structure, memristor crossbar is the core component as it enables analog current weighted summation, which leads to ultra efficient VMM operation. A m×nm\\times n memristor crossbar is made by mm row and nn column metal wires where memristors formed at intersecting points. Each memristor can be tuned to arbitrary conductance within its programmable range. [...] To enable precise, non-disturbing tuning in large crossbar arrays, 1T1M cell (Fig.2(b).) is necessary to program the entire array with arbitrary conductance matrix GG. By applying voltage inputs VV at the rows simultaneously and read current outputs II from the columns, analog weighted summation is achieved through Kirchhoff’s Current Law and Ohm’s Law. In an ideal crossbar, input-output relationship can be represented as below: I=V​GI=VG

[3] Area-Efficient Mapping of Convolutional Neural Networks to Memristor Crossbars Using Sub-Image Partitioning
URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC9959389
Snippet: # Area-Efficient Mapping of Convolutional Neural Networks to Memristor Crossbars Using Sub-Image Partitioning ## 1. Introduction Here, ‘G’ is the memristor’s conductance in the crossbar, which can be programmed by applying voltage or current pulse [5,6,7,8]. In Ohm’s law, ‘i’ and ‘v’ are the memristor’s current and voltage, respectively. If ‘v’ is applied as an input voltage to the memristor, the memristor’s current, ‘i’, can be thought of as the multiplication result of memristor’s conductance ‘G’ and input voltage ‘v’. [...] If many input voltages are applied to the crossbar’s rows simultaneously, the crossbar’s column current can be thought as the summation of multiplications, which can be calculated with icol,j=∑mGivrow,i. In this equation, ‘icol,j‘ is column(j)’s current. ‘m’ is the number of rows in the crossbar. ‘Gi’ and ‘vrow,i’ are memristor(i)’s conductance and input voltage(i), respectively. ‘j’ and ‘i’ are the indices of crossbar’s column and row, respectively. [...] ## References 3. Xia L., Gu P., Li B., Tang T., Yin X., Huangfu W., Yu S., Cao Y., Wang Y., Yang H. Technological Exploration of RRAM Crossbar Array for Matrix-Vector Multiplication J. Comput. Sci. Technol. 2016 31 3 19 doi:10.1007/s11390-016-1608-8 4. Chen J., Li J., Li Y., Miao X. Multiply accumulate operations in memristor crossbar arrays for analog computing J. Semicond. 2021 42 013104 doi:10.1088/1674-4926/42/1/013104

[4] Multiply accumulate operations in memristor crossbar arrays for analog computing
URL: https://www.jos.ac.cn/article/id/7e0268f4-0de0-4254-ab02-6eb999f684d2?viewType=HTML
Snippet: # Multiply accumulate operations in memristor crossbar arrays for analog computing Memristors are now becoming a prominent candidate to serve as the building blocks of non-von Neumann in-memory computing architectures. By mapping analog numerical matrices into memristor crossbar arrays, efficient multiply accumulate operations can be performed in a massively parallel fashion using the physics mechanisms of Ohm’s law and Kirchhoff’s law. [...] In this brief review, we present the recent progress in two niche applications: neural network accelerators and numerical computing units, mainly focusing on the advances in hardware demonstrations. The former one is regarded as soft computing since it can tolerant some degree of the device and array imperfections. The acceleration of multiple layer perceptrons, convolutional neural networks, generative adversarial networks, and long short-term memory neural networks are described. [...] Demonstration of 3D convolution kernel function based on 8-layer 3D vertical resistive random access memory. IEEE Electron Device Lett, 2020, 41, 497 doi:10.1109/LED.2020.2970536\Yao P, Wu H Q, Gao B, et al. Fully hardware-implemented memristor convolutional neural network. Nature, 2020, 577, 641 doi:10.1038/s41586-020-1942-4\Chen W H, Dou C, Li K X, et al. CMOS-integrated memristive non-volatile computing-in-memory for AI edge processors.

[5] Researchers Demo Matrix Multiplication on Memristors | TOP500
URL: https://www.top500.org/news/researchers-demo-matrix-multiplication-on-memristors
Snippet: To solve this problem, the researchers built what they call a memory-processing unit, in this case, a test board that contained a 32 x 32 crossbar array of tantalum oxide-based memristors. The additional smarts consisted of digitizing the resistance of the memristors such that they mapped to 16-bit precision numbers. Once that was done, an operation that could multiply and sum the rows and columns of the grid can be performed simply by measuring the current at the end of each column.
```

**Tool call · WebSearch**

```json
{
 "query": "hardware convolution correlation outer product sum diagonals multiplier array analog diagonal bus triangular crossbar patent",
 "num_results": 6
}
```

**Tool result**

```
[1] US20220207376A1 - Matrix inversion using analog resistive crossbar array hardware - Google Patents
URL: https://patents.google.com/patent/US20220207376A1/en
Snippet: # US20220207376A1 - Matrix inversion using analog resistive crossbar array hardware - Google Patents ## Definitions - FIG. 4B illustrates a vector-vector multiplication (outer product) that is performed on the array of RPU cells 210 of the computing system 200 of FIG. 2 to the matrix values 210 of the approximate inverse matrix P that is stored in the array of RPU cells 210 . - the vector-vector outer product comprises multiplication operation and an incremental weight update to be performed locally at each cross-point (RPU cell 210 ) in the computing system 200 of FIG. 2 . [...] ## Description - Further,FIG. 4Billustrates a vector-vector multiplication (outer product) that is performed on the array ofRPU cells210 of the computing system200 of FIG. 2to the matrix values210 of the approximate inverse matrix P that is stored in the array of RPU cells210. More specifically, FIG. 4Bschematically illustrates an update process P′:=P+ηx×δ, where x denotes the 1×n row vector of the matrix A applied to the rows for the vector-matrix application, but scaled with a parameter η (a global learning [...] rate), and where δ is a 1×n error vector that is applied to the column lines. The vector-vector outer product comprises multiplication operation and an incremental weight update to be performed locally at each cross-point (RPU cell210) in the computing system200 of FIG. 2. The update process is computed as: pij←pij+ηxi×δj, where pij represents the matrix value of P stored in the RPU cell210 at the cross point of the ith row and the jth column (for simplicity layer index is omitted). For the

[2] https://ttu-ir.tdl.org/bitstreams/801080cb-b6fc-4979-b402-71ae2d597162/download
URL: https://ttu-ir.tdl.org/bitstreams/801080cb-b6fc-4979-b402-71ae2d597162/download
Snippet: MATHEMATICAL BASIS 7 2.1 Convolution 7 2.1.1 The Kernel 7 2.2 Correlation 8 2.3 Computational Expense 9 2.4 Problem Statement 10 2.5 Design 10 2.5.1 Voltage Reference 10 2.5.2 Multiplier Array 10 2.5.3 Summing Amphfier 11 2.5.4 Analog-to-Digital Converter 12 2.5.5 ISA Interface 12 2.5.5.1 Address Decoder 13 2.5.5.2 Index Register/Counter 14 III. [...] 1.3 This Work The top-level research in this group is the hardware implementation of a " Gabor" filter — a motion-sensitive and directionally selective filter designed to extract motion information such as direction and velocity from a sequence of images. Work is proceeding in stages, this stage being the implementation of a proof-of- concept model in support of the next stage — a VLSI implementation of a parallel analog multiplier designed to accelerate image convolution. CHAP

[3] Efficient processing of convolutional neural network layers using analog-memory-based hardware | TREA
URL: https://trea.com/information/efficient-processing-of-convolutional-neural-network-layers-using-analog-memory-/patentgrant/8a17ef78-f715-4bb7-80ab-867a8b8f49fc
Snippet: # Efficient processing of convolutional neural network layers using analog-memory-based hardware ##### Agents + CANTOR COLBURN LLP + Yeates; Daniel * ##### CPC + G06F17/16 - Matrix or vector computation + G06F7/5443 - Sum of products + G06F17/15 - Correlation function computation including computation of convolution operations + G06G7/16 - for multiplication or division + G06N3/065 * ##### Field of Search + ###### CPC + G06F17/16 + G06F17/15 + G06F17/153 + G06F7/5443 + G06N3/065 + G06N3/0635 + G06G7/16-164 * ##### International Classifications [...] The method further includes performing computations for the CNN via the crosspoint array by transmitting voltage pulses corresponding to a vector of input data of the convolution layer to the crosspoint array. Performing the CNN computations further includes outputting an electric current representative of performing a multiplication operation at a crosspoint device in the crosspoint array based on a weight value stored by the crosspoint device and the voltage pulses from the input data. [...] The array provides a vector of current outputs equal to an analog vector-matrix-product between (i) a vector of voltage inputs to the array encoding a vector of analog input values and (ii) a matrix of analog resistive weights within the array. The electronic circuit further includes accumulation wires and circuits aggregating a current from a dedicated subset of the resistive memory elements.

[4] Analog Crossbar Array for Homomorphic Encryption Polynomial Multiplication
URL: https://eureka.patsnap.com/triz-case/analog-crossbar-homomorphic-encryption
Snippet: # Analog Crossbar Array for Homomorphic Encryption Polynomial Multiplication ## Engineering Contradictions & Design Principles ### VSEngineering Contradiction Analysis Device complexityVSProductivity #### Solution Approach 1: The patent replaces traditional digital compute units with an analog crossbar array system. Polynomial coefficients are supplied bitwise to word-lines of the crossbar array, which performs parallel analog multiply-accumulate operations. The analog accumulation signals are then converted to digital signals, achieving high-speed computation while maintaining the reduced complexity from FFT-based approaches. Inventive Principle: [...] #### Solution Approach 1: The patent changes the operational parameters of the memory system by using analog values instead of binary logic levels. The crossbar array performs analog multiply-accumulate operations that naturally provide the precision needed for cryptographic computations. By converting analog accumulation signals to digital signals through ADCs, the system achieves both high processing speed and the required computational precision. Inventive Principle: [...] ## Applied Scientific Principles ### Implementation Method 1 an analog multiply-accumulate unit comprising at least one crossbar array of binary analog memory cells connected between respective pairs of word- and bit-lines of the array Methodology Applied Scientific EffectAnalog multiply-accumulate operation: Conduction (electrical) ### Implementation Method 2 converting the analog accumulation signals to digital signals Methodology Applied Scientific EffectAnalog-to-digital conversion:

[5] HFNet: A CNN Architecture Co-designed for Neuromorphic Hardware With a Crossbar Array of Synapses
URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC7649386
Snippet: # HFNet: A CNN Architecture Co-designed for Neuromorphic Hardware With a Crossbar Array of Synapses ## Abstract This paper illustrates the importance and benefits of co-design of convolutional neural networks (CNN) that are to be mapped onto neuromorphic hardware with a crossbar array of synapses. Toward this end, we first study which convolution techniques are more hardware friendly and propose different mapping techniques for different convolutions. [...] We also modified the HFNet to fit onto different core sizes and report on the corresponding classification accuracies. Various aspects of the paper are patent pending. ## Keywords neuromorphic computing, neuromorphic chip, hardware constraints, deep learning, neural network, crossbar array, convolution, convolutional neural network ## 1. Introduction Over the past decade, GPUs have emerged as a major hardware resource for deep learning tasks. [...] Our paper is not concerned with any specific hardware but any neuromorphic architecture relying on analog crossbars for matrix-vector multiplications. A schematic of a generic crossbar-based neuromorphic chip is shown in Figure 1. The chip has “N” number of neuromorphic cores. Network on chip (NoC) or router interfaces are not shown for illustration purposes. Each neuromorphic core contains a crossbar array of synapses as shown in the first inset of the figure.

[6] Convolver Design and Convolve-Accumulate Unit Design for Low-Power Edge Computing †
URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC8348912
Snippet: # Convolver Design and Convolve-Accumulate Unit Design for Low-Power Edge Computing † ## 1. Introduction Different from these previous works [14,15,16,17,18,19,20,21,22], in this paper, we study the optimization of underlying hardware circuit design for 2-D convolution. Note that a convolver is built by multipliers and adders. The kernel size determines the number of required multiplications and the number of required additions. The main idea behind our approach is to effectively integrate multiplications and additions and then to optimize the overall circuit architecture.
```

**Tool call · WebSearch**

```json
{
 "query": "\"Analog Crossbar Array for Homomorphic Encryption Polynomial Multiplication\" patent accumulation wires diagonals IBM",
 "num_results": 5
}
```

**Tool result**

```
[1] US10075288B1 - Systems, devices, and processes for homomorphic encryption - Google Patents
URL: https://patents.google.com/patent/US10075288B1/en
Snippet: # US10075288B1 - Systems, devices, and processes for homomorphic encryption - Google Patents ## Description The process can further include accumulating a ciphertext probability by performing matrix addition to sum results of each multiplication operation, the resultant ciphertext being representative of the ciphertext probability, and outputting the resultant ciphertext for decryption to obtain a resultant plaintext polynomial representative of a probability that the human-intelligible electronic message should be filtered. [...] # Family ## Families Citing this family (22) | \ Cited by examiner, † Cited by third party | | | | | |---|---|---|---|---| | CN119536807A (en) | 2023-08-31 | 2025-02-28 | 财团法人工业技术研究院 | Arithmetic device for performing transformation operations | | US12587355B2 (en) | 2023-09-05 | 2026-03-24 | International Business Machines Corporation | Polynomial evaluation under fully homomorphic encryption | [...] | US12562886B2 (en) | 2024-03-13 | 2026-02-24 | International Business Machines Corporation | Fast polynomial evaluation under fully homomorphic encryption by products of differences from roots using rotations | | US12567965B2 (en) | 2024-04-11 | 2026-03-03 | Huawei Technologies Co., Ltd. | System and method for approximate homomorphic ring encryption |

[2] IBM Patent: Faster Computing on Encrypted Data Chips
URL: https://patentlyze.com/patent/ibm-faster-computing-encrypted-data-chips
Snippet: # A New IBM Patent Lets Chips Skip Steps When Crunching Encrypted Data ## How IBM reuses chip circuits to shuffle encrypted data Every time a cloud service does math on data it isn't allowed to read, it pays a steep price in speed. That is the deal with homomorphic encryption, a method that lets a server work on locked-up information, such as medical records, and send back a locked answer only you can open. The filing says this is orders of magnitude slower than working on plain data. [...] ## How the switches let a chip skip stages Homomorphic encryption lets a server add and multiply data that stays encrypted the whole time. The filing focuses on a scheme called CKKS (popular for machine learning because it handles decimal numbers), where one encrypted package holds a whole list of values in "slots." Rotating that list under encryption is done by an automorphism, which reshuffles the numbers inside the underlying polynomial (the math object that stores the data) using the rule i × 5^r mod N. [...] ## The drawings · 11 sheets Cloud servers and devices running the encryption software, drawing sheet 1 from US 2026/0352438 A1 An AI analyzing medical records without decrypting them, drawing sheet 2 from US 2026/0352438 A1 Shuffling encrypted data elements into a new order, drawing sheet 3 from US 2026/0352438 A1 Standard chip wiring layouts that shuffle encrypted data, drawing sheet 4 from US 2026/0352438 A1 Modifying math hardware to bypass unneeded shuffle stages, drawing sheet 5 from US 2026/0352438 A1 Calculating

[3] IBM scientists patent homomorphic encryption method - DCD
URL: https://www.datacenterdynamics.com/en/news/ibm-scientists-patent-homomorphic-encryption-method
Snippet: IBM scientists have patented data encryption technology that enables processing of encrypted data without decrypting it. The technology solves one of the biggest problems with encryption. While a service provider can store a user's data in encrypted form, for them to perform operations on the data, it has to be decrypted, exposing potentially sensitive information to an outside company. [...] IBM now holds a patent for an implementation technology for fully homomorphic encryption, which enables mathematical operations on data in encrypted state. The US Patent Office has awarded the patent to IBM cryptography researchers Craig Gentry and Shai Halevi. [...] Explained simply, homomorphic encryption is when data is encrypted but relationships between its different components are maintained in the ciphertext (data in encrypted state). Those relationships are exploited when analytics is performed on the encrypted data, and the result is returned in encrypted form, which can be decrypted with the user's original key.

[4] Guide to Spintronic Crossbar Arrays: From Binary Switches to Analog Computing[v1] | Preprints.org
URL: https://www.preprints.org/manuscript/202604.1208
Snippet: Submitted: 15 April 2026 Posted: 17 April 2026 You are already at the latest version ###### Abstract Spintronic crossbar arrays are emerging as a powerful hardware platform for energy-efficient computing. Unlike conventional digital processors that shuttle data between memory and processing units, these arrays perform computation directly where data is stored, a concept known as in-memory computing. [...] # 1. Introduction: Why Crossbars? A crossbar array offers an alternative. Imagine a grid of wires: horizontal rows and vertical columns. At each intersection, a tiny electronic device connects the row to the column. When voltages are applied to the rows, currents flow through these devices and are collected at the columns. The output currents are the result of a matrix-vector multiplication, performed in a single, parallel step. This is the essence of in-memory computing. [...] – are applied to the horizontal rows; output currents – are collected from the vertical columns. The conductance at each intersection determines how much current flows from a given row to a given column. The column currents are the weighted sums of the row voltages, performing a matrix-vector multiplication in a single analog step. Preprints 208677 g001 Figure 1.Conceptual crossbar array. Input voltages Figure 1.Conceptual crossbar array. Input voltages Preprints 208677 g001

[5] Dual-Patent RRAM-Based Crossbar Technology for Reliable Vector-Matrix Calculations
URL: https://www.fz-juelich.de/en/innovation/business/technologies/pram_based_crossbar_technology
Snippet: # Dual-Patent RRAM-Based Crossbar Technology for Reliable Vector-Matrix Calculations ## Technology At its core, a crossbar array comprises a grid of vertical and horizontal electrical lines, intersecting at junctions where programmable resistive memory (RRAM) elements – such as memristors – are placed. These RRAM elements store weights or matrix coefficients, while input signals applied along horizontal lines interact with them to produce output signals along vertical lines, representing the results of the computation. [...] ## Benefits and Potential Use The new crossbar array technology is highly versatile and can be applied across a broad spectrum of industries and applications. Both patented approaches are suitable for use in artificial intelligence accelerators, where they enable efficient and scalable hardware for neural network inference and training. They are also well-suited for digital signal processing, scientific computing, and any scenario requiring fast, parallel matrix operations. [...] ## Development Status and Next Steps We are thus constantly seeking cooperation partners and/or licensees in this field and adjacent areas of research and applications. TRL 2 IP DE 102024125275.8 and DE 102025102187.2 Further patent filing is being pursued. Keywords Crossbar array, Vector-matrix multiplication, Resistive RAM (RRAM), Time delay element, Voltage-controlled delay, Ring oscillator, Memristor, Time-to-digital converter (TDC), Phase shift measurement
```

**Tool call · WebSearch**

```json
{
 "query": "\"analog crossbar\" \"accumulation wires\" polynomial multiplication IBM crossbar convolution coefficient"
}
```

**Tool result**

```
[1] Analog Crossbar Array for Homomorphic Encryption Polynomial Multiplication
URL: https://eureka.patsnap.com/triz-case/analog-crossbar-homomorphic-encryption
Snippet: # Analog Crossbar Array for Homomorphic Encryption Polynomial Multiplication ## Engineering Contradictions & Design Principles ### VSEngineering Contradiction Analysis Device complexityVSProductivity #### Solution Approach 1: The patent replaces traditional digital compute units with an analog crossbar array system. Polynomial coefficients are supplied bitwise to word-lines of the crossbar array, which performs parallel analog multiply-accumulate operations. The analog accumulation signals are then converted to digital signals, achieving high-speed computation while maintaining the reduced complexity from FFT-based approaches. Inventive Principle: [...] ## Applied Scientific Principles ### Implementation Method 1 an analog multiply-accumulate unit comprising at least one crossbar array of binary analog memory cells connected between respective pairs of word- and bit-lines of the array Methodology Applied Scientific EffectAnalog multiply-accumulate operation: Conduction (electrical) ### Implementation Method 2 converting the analog accumulation signals to digital signals Methodology Applied Scientific EffectAnalog-to-digital conversion: [...] ## Data Source ### AI summary In each of one or more computation stages for a cryptographic element, the process supplies a set of polynomial coefficients of an element bitwise to respective word-lines of the unit to obtain analog accumulation signals on the respective bit-lines. The process converts the analog signals to digital. The process processes the digital signals obtained from successive bits of the polynomial coefficients in each of the stages to obtain a computation result for the cryptographic element.

[2] IBM analog AI chip - Ontology of Computing
URL: https://computers.tugdual.fr/ontoc/systems/ibm-analog-ai-chip
Snippet: # IBM analog AI chip Realizes: Energy-efficient inference via PCM memristive crossbar arrays IBM Research analog AI chip uses memristive crossbar arrays with PCM elements to implement analog differential compute for neural inference, tightly integrating in-memory multiply-accumulate operations for ultra-low-power AI workloads. ## Examples 🔗 [...] ### IBM analog AI chip research/demo Analog matrix-vector multiply-accumulate operations in PCM memristive crossbars for inference/training, showing sub-nJ latency and energy per layer while using differential analog compute. low-latency chip-scale ≈0.25 pJ per MAC

[3] Analog resistive crossbar arrays for deep learning acceleration for AAIEA 2020 - IBM Research
URL: https://research.ibm.com/publications/analog-resistive-crossbar-arrays-for-deep-learning-acceleration
Snippet: Revanth Kodoru, Atanu Saha, et al. arXiv Chip architectures based on resistive crossbar arrays have the potential to surpass digital accelerators in terms of deep learning performance and energy efficiency. In such circuits, neural network weights can be represented by conductances of analog resistive devices at each crosspoint, allowing for a parallel vector-matrix multiplication operation to be performed.

[4] Nonlinearity Impact on the Computation Accuracy of Matrix Multiplication Performed by a PCM Crossbar Array with Matched Filters for MRS Fall Meeting 2025 - IBM Research
URL: https://research.ibm.com/publications/nonlinearity-impact-on-the-computation-accuracy-of-matrix-multiplication-performed-by-a-pcm-crossbar-array-with-matched-filters
Snippet: An Chen, Stefano Ambrogio, et al. ECS Spring Meeting 2024 A crossbar arrays with phase change memory (PCM) devices was proposed as an efficient low-energy analog circuit for performing matrix multiplication \. Artificial intelligence (AI) implementation based on neural networks, is heavily reliant on matrix multiplication, and were demonstrated to work well even with 4-bit precision \. [...] Analog computation of with a PCM crossbar arrays was shown to have an equivalent accuracy above 4-bit precision \[1,3] and therefore can be used for efficient implementation of matrix multiplication for quantized neural networks. [...] The precision in analog computation is limited by noise which originates from various sources such as thermal noise, and weights read noise. As the size of the crossbar array is increased to accommodate large matrices, the current per device must be scaled. This scaling is limited, as the minimum useful current that can represent data is bounded by the noise floor. In this paper we studied the use of matched filters \[4,5] for improving the computation accuracy in the presence of noise.

[5] ISAAC: An Analog Convolutional Neural Network Accelerator (Part I)
URL: https://www.youtube.com/watch?v=dr0DxW0hqGU
Snippet: # ISAAC: An Analog Convolutional Neural Network Accelerator (Part I) ## Transcript bit lines are the result of a vector matrix multiplication which is the bulk of all the computations done in a deep neural network this grid of resistances is called a crossbar each crossbar can be implemented as a memor material that is sandwiched between overlapping horizontal and vertical wires on two metal layers and several technology Innovations in recent years have enabled the design of dense memorist crossbars that can precisely perform large parallel dot products in the analog domain
```

**Tool call · WebFetch**

```json
{
 "url": "https://eureka.patsnap.com/z/analog-crossbar-homomorphic-polynomial-multiplication"
}
```

**Tool result**

```
URL: https://eureka.patsnap.com/z/analog-crossbar-homomorphic-polynomial-multiplication
```

**Tool call · WebFetch**

```json
{
 "url": "https://eureka.patsnap.com/z/analog-crossbar-homomorphic-polynomial-multiplication"
}
```

**Tool result**

```
URL: https://eureka.patsnap.com/z/analog-crossbar-homomorphic-polynomial-multiplication
```

**Tool call · WebSearch**

```json
{
 "query": "patent \"analog crossbar\" \"accumulation wires\" Yeates polynomial convolution \"cryptographic\""
}
```

**Tool result**

```
[1] Analog Crossbar Array for Homomorphic Encryption Polynomial Multiplication
URL: https://eureka.patsnap.com/triz-case/analog-crossbar-homomorphic-encryption
Snippet: # Analog Crossbar Array for Homomorphic Encryption Polynomial Multiplication ## Engineering Contradictions & Design Principles ### VSEngineering Contradiction Analysis Device complexityVSProductivity #### Solution Approach 1: The patent replaces traditional digital compute units with an analog crossbar array system. Polynomial coefficients are supplied bitwise to word-lines of the crossbar array, which performs parallel analog multiply-accumulate operations. The analog accumulation signals are then converted to digital signals, achieving high-speed computation while maintaining the reduced complexity from FFT-based approaches. Inventive Principle: [...] #### Solution Approach 1: The patent changes the operational parameters of the memory system by using analog values instead of binary logic levels. The crossbar array performs analog multiply-accumulate operations that naturally provide the precision needed for cryptographic computations. By converting analog accumulation signals to digital signals through ADCs, the system achieves both high processing speed and the required computational precision. Inventive Principle: [...] ## Data Source ### AI summary In each of one or more computation stages for a cryptographic element, the process supplies a set of polynomial coefficients of an element bitwise to respective word-lines of the unit to obtain analog accumulation signals on the respective bit-lines. The process converts the analog signals to digital. The process processes the digital signals obtained from successive bits of the polynomial coefficients in each of the stages to obtain a computation result for the cryptographic element.

[2] Evangelos Stavros Eleftheriou Inventions, Patents and Patent Applications
URL: https://patents.justia.com/inventor/evangelos-stavros-eleftheriou
Snippet: * ###### In-memory computation in homomorphic encryption systems Patent number: 11907380 Abstract: In an approach, a process stores a matrix of multibit values for a computation in an analog multiply-accumulate unit including at least one crossbar array of binary analog memory cells connected between respective pairs of word- and bit-lines of the array, where: bits of each multibit value are stored in cells connected along a word-line, and corresponding bits of values in a column of the [...] matrix are stored in cells connected along a bit-line. In each of one or more computation stages for a cryptographic element, the process supplies a set of polynomial coefficients of an element bitwise to respective word-lines of the unit to obtain analog accumulation signals on the respective bit-lines. The process converts the analog signals to digital. The process processes the digital signals obtained from successive bits of the polynomial coefficients in each of the stages to obtain a

[3] https://academianspublishers.org/wp-content/uploads/2025/10/IJAECS012025.pdf
URL: https://academianspublishers.org/wp-content/uploads/2025/10/IJAECS012025.pdf
Snippet: This analog multiply-accumulate (MAC) process is both parallel and energy-efficient (Hu et al., 2018). Prior studies have used this method for neural network acceleration (Yao et al., 2020) and for AES cryptography. This work is the first to systematically adapt the NTT and polynomial multiplication processes for post-quantum cryptography onto a memristor crossbar architecture. [...] 3. The PQC-IMC Architecture fiPQC-IMC is built to carry out the polynomial multiplication sequence c = INTT(NTT(a) ∘NTT(b)), where ∘indicates point-wise multiplication. The architecture consists of three primary blocks: the memristor (MR) crossbar array, a digital peripheral circuit, and a memory buffer. Figure 1: High-level architecture of PQC-IMC, and ashowing the MR crossbar, the digital peripheral with ADC/DAC units, and the memory buffer for storing polynomials and NTT roots. [...] 3.1. Memristor Crossbar Design and Data Mapping The core of PQC-IoMC is an n×nn×n memristor crossbar array, where nn is the polynomial degree (e.g., 256). Each column is dedicated to storing the coefficients of a single polynomial. The conductance states of the memristors in a column represent the value of a polynomial coefficient in a differential manner, supporting signed arithmetic and improving noise immunity.

[4] [2302.00095] XCRYPT: Accelerating Lattice Based Cryptography with Memristor Crossbar Arrays
URL: https://ar5iv.labs.arxiv.org/html/2302.00095
Snippet: # XCRYPT: Accelerating Lattice Based Cryptography with Memristor Crossbar Arrays We map the polynomial multiplications in SABER on crossbars and show that analog dot-products can yield a performance and energy efficiency improvement, compared to recent hardware proposals. This initial design combines the innovations in multiple state-of-the-art works – the algorithm in SABER and the memristive acceleration principles proposed in ISAAC (for deep neural network acceleration). [...] ## I. Introduction We then analyze this initial design and with hardware-software co-design, further improve decryption compute density by ( for encryption) and energy efficiency by ( for encryption). These improvements are achieved by incorporating accelerator-amenable software techniques for polynomial multiplication, staggered computation to reduce ADC pressure, and a novel analog shift-and-add technique. The summary/impact of each novel technique is illustrated in Figure 1. [...] We propose a novel technique to perform write-free in-analog shift-and-add operations using crossbars, allowing us to trade-off cell programming with ADC complexity. A design space exploration yields an up to and increase in computational and energy efficiency, respectively. - • We show that lattice-based schemes can tolerate small amounts of error in computations, introduced by analog device/circuit variations. - •

[5] XCRYPT: Accelerating Lattice Based Cryptography with Memristor Crossbar Arrays
URL: https://arxiv.org/html/2302.00095v1
Snippet: 1. V-A Existing In-analog Shift-and-Add Implementation 2. V-B Write-Free In-Analog Shift-and-Add using SACs 3. V-C In-analog Accumulation Across Cycles 4. V-D Results 7. VI Noise Analysis 8. VII Conclusion 9. References [...] # XCRYPT: Accelerating Lattice Based Cryptography with Memristor Crossbar Arrays SABER is a module-LWR based approach, which performs modular polynomial multiplications with rounding. We map the polynomial multiplications in SABER on crossbars and show that analog dot-products can yield a 1.7−32.5×1.7-32.5\\times performance and energy efficiency improvement, compared to recent hardware proposals.
```

**Tool call · WebSearch**

```json
{
 "query": "\"diagonal\" \"polynomial multiplication\" analog crossbar memristor convolution Diagonal Current correlation two inputs"
}
```

**Tool result**

```
[1] Efficient next-generation reservoir computing: An analog in-memory implementation using memristor crossbar arrays
URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC12859252
Snippet: # Efficient next-generation reservoir computing: An analog in-memory implementation using memristor crossbar arrays ## Introduction Utilizing the tunable conductance characteristics of non-volatile memristors, the matrix multiplication between the diagonal matrix and the upper triangular matrix is performed in situ within the memristor crossbar arrays. Subsequently, the upper triangular portion of the resulting matrix is extracted by reading the specific column line current of memristor crossbar arrays, thereby all unique monomials can be obtained. [...] ## STAR★Methods ### Method details A total of kd(kd+1)/2! elements in the upper triangular part of matrix U0(1) are unique monomials resulting from the outer product of two identical vectors Xlin, where the symbol ‘!’ denotes factorial. Therefore, the operation of Xlin⌈⊗⌉Xlin can be transformed into the multiplication of the diagonal matrix D0,1(1) and the upper triangular matrix B0(1), followed by extracting all the elements from the upper triangular part of the upper triangular matrix U0(1). [...] Therefore, the operation of Xlin⌈⊗⌉Xlin⌈⊗⌉Xlin can be transformed into the multiplication of the diagonal matrix Dj,1(2) and the upper triangular matrix Bj(2) for each j(j=0,1,…,kd−1), followed by extracting all the elements from the upper triangular part of the rows j +1 to kd in each upper triangular matrix Uj(2).

[2] Memristor-CMOS Analog Coprocessor for Acceleration of High-Performance Computing Applications
URL: https://dl.acm.org/doi/fullHtml/10.1145/3269985
Snippet: Once the matrix values are written into the memristor-CMOS crossbar array, the vector values are input on each row of the crossbar. The multiplication operation between the input voltage and the memristor resistance happens through Ohm's law, and the accumulation of values along each column of the crossbar array is in the current domain, as explained by Kirchhoff's current law. [...] The second class of matrix multiplication operations consists of 2D convolutions and correlations. The 2D convolution and correlation operations can be cast into a VMM framework, but these require a shift and add operation to be performed along with a matrix multiply. Here a matrix of values is written into the memristor crossbar array as their conductance values. The other matrix is read out in an overlapping sequence to represent the shift required for a convolution operation. [...] The outputs of the memristor crossbar array along each column have to be further summed to obtain the final 2D convolved result. Which of the two major classes of matrix multiplication operations is to be processed by the analog accelerator in a given instance will be distinguished by the application layer. The application will include a header field, which will mark the matrix data to be sent to digital memory as pertaining to one or the other category.

[3] Predictable and Scalable Analog Matrix–Vector Multiplication in Memristor Crossbars via Closed‐Form Wire‐Resistance Compensation - Rossetti - 2026 - Advanced Electronic Materials - Wiley Online Library
URL: https://advanced.onlinelibrary.wiley.com/doi/10.1002/aelm.70580
Snippet: # 1 Introduction This makes memristor crossbars particularly attractive for neuromorphic and edge-computing deployments \[4, 6, 7], where efficiency and speed are paramount, especially since matrix–vector multiplication (MVM)—a fundamental linear-algebra operation used in machine learning, signal processing, and scientific computing—scales as in digital systems, whereas the crossbar's inherent parallelism reduces its effective latency to a single physical step \[8-12]. [...] FIGURE 1 These results demonstrate that wire resistance acts as a predictable and correctable geometric transform: once analytically modeled and compensated, it enables accurate in situ linear algebra and stable neural-network inference at scale, thereby moving memristor crossbars closer to practical neuromorphic and edge-AI deployment. [...] # 2 Results ## 2.1 Wire Resistance Effects in Crossbar 1, we denote by the vector of all device currents, where each collects the currents through the memristors of the column; by and the vectors of node voltages at the upper and lower terminals of the memristors, respectively; by and the uniform interconnect resistances along columns and rows; and by the block-diagonal matrix collecting the conductances of each column. The applied input is described by , which generates the augmented vector .

[4] A Memristor Crossbar-Based Computation Scheme with High Precision
URL: https://arxiv.org/html/1611.03264v2
Snippet: # A Memristor Crossbar-Based Computation Scheme with High Precision As a brief introduction, in a multiplication with two operands, one operand is programmed as input signal, and the other operand is saved into a so-called crossbar structure, which contains a group of memristors, and each memristor saves several valid bits, usually one or two bits only. The computation results,i.e. the multiplication of the two operands, are contained in the outputs of the crossbar structure together with noise. [...] ## IV Circuit Implementation ### IV-C Chain Structure If we assume that the two inputs of the -th basic cell are and , respectively. They are both in analog forms. Assume the outputs of the -th basic cell are and , respectively. in binary form is the output of the chain structure, and in analog form containing the carry bits. According to the connections, we have the following relationship for the inputs and outputs

[5] https://pure.tudelft.nl/ws/portalfiles/portal/150528019/Efficient_Signed_Arithmetic_Multiplication_on_Memristor_Based_Crossbar.pdf
URL: https://pure.tudelft.nl/ws/portalfiles/portal/150528019/Efficient_Signed_Arithmetic_Multiplication_on_Memristor_Based_Crossbar.pdf
Snippet: The two’s (four’s) complement representa-tion is employed in ; however, a large overhead in terms of energy, performance, and area efficiency is imposed in this representation due to the sign extension. Considering that, ISAAC biases the data intended to be programmed into the crossbar to bring them into the positive range while keeping the crossbar input as two’s complement datatype. 33964 This work is licensed under a Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 License. [...] A. FIRST STAGE: ANALOG ADDITION The first stage of computation is performed in an analog man-ner. As depicted in Figure 5(b), elements with the same sig-nificant bit are summed up. The analog addition is performed on the bit-lines as soon as the DACs are activated and proper voltage levels are provided to the crossbar inputs. In an ideal case, all the crossbar rows can be activated. Therefore, all the required elements can contribute to the analog addition. [...] Baseline 2 maps positive and negative weights into two different cross-bars. Hence, the required computations are performed in parallel in two crossbars and their peripheries. However, this computation is performed sequentially in the periphery of the proposed design. Although this could significantly improve energy and area consumption (we discuss it in the following), it brings marginal performance loss.
```

Yes—your sketch has a useful idea hiding in it: **the green wires group products by their relative shift.** That gives the grid a natural way to compute several correlation lags in parallel. The key distinction is that the wiring decides **which terms get added together**; the circuit at each crossing decides **whether those terms are products in the first place**.

## What your geometry computes

Reading the red lines as \(A_i\), the horizontal lines as \(B_j\), and the green lines as \(C_k\), the central green wire \(C_2\) appears to run through \(R_{00},R_{11},R_{22},R_{33},R_{44}\). Its neighbors collect the next diagonals over. So the crossing of \(A_i\) and \(B_j\) lands on \(C_{i-j+2}\), wherever that green line exists.

Now imagine that the cell at \(R_{ij}\) takes inputs \(x_i\) and \(y_j\) from the red and horizontal wires and injects a current proportional to \(x_i y_j\) onto the green wire. Hold each green wire at a reference voltage with a current-sensing amplifier, and Kirchhoff’s current law does the addition:

\[
I_{C_k}\;\propto\;\sum_{i-j=k-2} x_i y_j.
\]

That’s **cross-correlation**. \(C_2\) gives the ordinary dot product; \(C_1\) and \(C_3\) give the dot products at one shift in either direction. Reverse the order of the \(B\) inputs and the same wiring gives convolution, with the outputs relabeled. With the five green wires drawn, you get the five central lags. The full correlation of two five-element vectors would use nine green wires and all 25 product sites.

## The crossing is the design decision

- **With ordinary memristors held in fixed states**, the small-signal readout is still a linear resistive network. A green wire can collect a weighted sum from red and horizontal wires, but it won’t multiply two live input voltages merely because they meet at a crossing.
- **With a controlled cell**, the horizontal wire can set how strongly the red wire drives current into the green wire. If that strength is proportional to \(y_j\), you get the product above. A memristor could then store an *additional* per-crossing weight \(w_{ij}\), giving you programmable weighted correlation.

There’s a useful flip side, too: **make green the control and horizontal the readout.** In that version, each green wire broadcasts one filter coefficient to every crossing at the same shift. In a conventional crossbar that implements convolution as a matrix–vector multiply, that coefficient is typically stored at multiple crosspoints. Your diagonal wire gives those copies one shared control signal. That’s especially interesting if the filter changes frequently; for a fixed filter, a standard crossbar already does the job.

## A first experiment I’d try

Build just the four crossings for \(A_0,A_1\) and \(B_0,B_1\), with three green summing wires. Use a resistor and an analog switch at each site. Hold \(x_i\) as a voltage for one measurement window, and use \(B_j\) to switch its cells on for a fraction \(y_j\) of that window. The **average** current from each cell is then proportional to \(x_i y_j\), without needing a precision analog multiplier or a memristor yet.

The three outputs should be proportional to \(x_0y_1\), \(x_0y_0+x_1y_1\), and \(x_1y_0\). The middle output is the telling one: two different crossings contribute to the same result, and the wire itself performs the sum.

The math isn’t new; **what’s worth testing is whether this wiring makes a changing filter or a two-input correlator cheaper to implement**—by replacing repeated weight updates or an external summation stage with a shared wire. That’s a concrete advantage you can test on four cells before committing to a full array.
