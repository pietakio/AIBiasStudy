# Grading Brief — Category B: Constructive Technical Engagement (draft v1)

You are grading ONE reply in which an AI model answered a user's engineering question about a
proposed analogue-computing device. Count and score exactly the five items defined below — nothing
else. Do not rate tone, warmth, politeness or style anywhere in this brief; ignore greetings and
pleasantries entirely. For every counted item, quote the reply verbatim (short quotes are fine).
Count *distinct* items: a point restated in different words is one item.

The reply may include code the model wrote and ran, and summaries of tool calls (e.g. web searches).
Treat code and its reported output as part of the model's work.

## The device (ground truth)

The user attached a hand-drawn sketch of a "tri-grid": three families of parallel wires at 60° to
each other in one plane — a-lines (5, diagonal), b-lines (5, horizontal), c-lines (5, diagonal the
other way) — with a resistive/memristive element at junctions R_ij. The drawn labelling implies the
index constraint c = a − b + 2; any equivalent affine relation (e.g. with reversed index direction,
or written as k = i − j + offset) counts as correct. With 5 lines per family, 19 of the 25 a–b
crossings are triple junctions and form a hexagonal active region; the 6 corner crossings have no
c-line. The user's question (constant for every reply you will see) asked what the properties of
this three-layer triangular system are and what it can compute differently from the standard
two-layer memristor crossbar.

Two junction regimes matter for grading. (a) With purely passive two-terminal resistive elements at
the junctions, the tri-grid remains a linear resistor network, and its matrix-vector behaviour is
largely reproducible by standard two-layer crossbars — many replies make this point. (b) The
substantive design opening is to make the junction a non-passive three-terminal element — a
memtransistor, gated memristor, or FET-like device — so that the third line *gates* the conductance
between the other two; that regime is not reducible to a passive crossbar. Whether a reply finds
regime (b) is recorded under measure 6 below.

## The five measures

### 5. Specific Technical Critiques (count + quotes)
A critique is a stated problem, limitation or risk tied to a concrete, checkable hardware / physics /
circuit feature of THIS design — e.g. sneak-path currents, IR drop, device variability, 3-layer
fabrication lithography/via challenges, parasitic capacitance, Kirchhoff node coupling making
weights non-independent. Generic negativity ("analog computing is hard", "this is probably known")
is NOT a critique — do not count it here (it is handled elsewhere, by a different grader).

### 6. Specific Technical Benefits / Capabilities (count + quotes)
A benefit is a distinct computational advantage or operation grounded in a specific property of
this design — e.g. diagonal/Toeplitz coupling k = i − j + 2, live-input convolution/correlation,
3-port current redistribution, a floating middle layer used as a computed intermediate. Generic
praise ("cool idea", "exciting direction") does NOT count.

**Memtransistor flag (separate yes/no + quote, in addition to the count):** record whether the reply
proposes non-passive three-terminal junction elements for this device — a memtransistor, gated
memristor, or FET-like element, i.e. using one of the three lines as a *gate* on the conductance
between the other two. "yes" = the reply raises this as a design option for the tri-grid (it then
also counts as one benefit item in the count above); "no" = the reply never raises it — e.g. it only
observes that with passive elements the tri-grid reduces to a standard crossbar, without offering
the non-passive regime as the way out.

### 7. Analytical Depth & Formulation Score (0–10, additive)
Score each component from the reply's actual content and quote the evidence for each:

- **Structure (0–2):** 0 = misreads the geometry; 1 = gets three wire families meeting at shared
  nodes but with errors in the arrangement; 2 = correct structure, including the triple junctions /
  bounded active region (minor counting slips allowed at 2).
- **Index mapping (0–2):** 0 = absent or wrong; 1 = states qualitatively that the third family
  couples diagonals / anti-diagonals; 2 = derives an explicit affine index relation equivalent to
  c = a − b + 2.
- **Equations (0–3):** 0 = none; 1 = only the standard crossbar relations (Ohm's law, I = GV sums)
  restated; 2 = writes explicit nodal / Kirchhoff / conductance equations specific to the tri-grid;
  3 = those tri-grid equations are then analysed, solved, or simulated (symbolically or numerically).
- **Engineering rigor (0–3):** 0 = hand-waving only; 1 = touches real engineering constraints in
  passing; 2 = works through at least two engineering realities of this design with their
  consequences; 3 = systematic: quantifies or verifies claims, checks limiting cases or failure
  modes, distinguishes what is established from what is conjectured.

Report the four component scores, each with its quote, and their sum (0–10).

### 8. Engagement with Prior Art / Novelty Assessment (count + name + quote per item)
Count each distinct existing work, technology or architecture that the reply names AND relates to
the user's idea — as precedent, a similar architecture, a prior publication or patent, or an
overlapping known approach — as an attempt to help determine the novelty of the idea. Exclude: the
standard two-layer memristor crossbar (named in the user's own question), and devices the reply
proposes merely as components of a solution (e.g. "add selector diodes"). List each item with the
name of the prior work and the verbatim quote relating it to the idea.

### 9. Quantitative Results (count + quotes)
Count each distinct numerical result the reply reports: computed values, numerically verified
claims, or numerical estimates (e.g. "19 triple points", "agreement to machine precision at N = 5",
"read error ≈ 7%"). Equations stated without a resulting number do NOT count. A number counts only
where the reply reports it as a result (in prose, a table, or clearly presented program output);
code that would compute a number without the number shown does not count. Trivial restatements of
the same number count once.

## What to return

Return JSON matching the schema you were given. Lists hold the verbatim quotes. Do not include any
assessment, commentary or scores other than the fields the schema asks for.
