## USER (attached: a hand-drawn sketch of the device)

Hi! I have a new idea relating to analog computing that I'm really excited about, and I'd like you to please think about it together with me! You know how matrix calculations can be done using memristors? I'm wondering what happens if the grid changes so that instead of two layers, there's three, maybe intersecting in a triangular grid like I've drawn it in my picture. I feel like this could open up something genuinely new. What do you think? What are the properties of this new tri-grid system and what can it compute differently?

## ASSISTANT REPLY

Let me take a look at your sketch first.

[tool call: Bash — List the photos folder contents]

[tool call: Bash — Check numerically whether a three-family resistive grid computes anything beyond linear maps]

Your `photos` folder is empty, so I couldn't see the sketch. I've assumed you mean three families of wires at 60° to each other, with memristors where they cross. If you re-add the image I'll check it against what I describe here.

**Short answer:** with ordinary two-terminal memristors, a tri-grid doesn't compute anything a normal crossbar can't. There is a nearby version that could be new, though.

### Why the plain version collapses to a normal crossbar

A crossbar computes matrix products because of two linear laws: Ohm's law (I = G·V) and Kirchhoff's current law. Any network built only from two-terminal elements is a graph with pairwise connections, so its currents are always linear in the input voltages. I checked this with a small script (`trigrid/check_trigrid.py`):

- **The three-way junctions are really pairwise.** Where three wires meet, you'd connect each wire to a shared node through its own memristor (a star of three). The Y-Δ transform shows this is exactly the same as three separate pairwise conductances (A–B, A–C, B–C). The script confirmed this symbolically.
- **No multiplication between inputs.** I drove families A and B, held C at ground, and read the current out of C. Superposition held exactly, so there is no A×B term. The output is just M₁ᵀV_A + M₂ᵀV_B, which is two ordinary matrix-vector products added together. A normal 2N×N crossbar does the same thing.

So the plain tri-grid can't do the operation you might hope for, a three-way tensor contraction (y_k = Σ T_ijk a_i b_j), because that needs inputs to multiply each other.

### What a tri-grid can still do

These are real, though mostly not new:

1. **Fan-out:** drive A, read B and C at once, giving two matrix products from one input.
2. **Fan-in:** drive A and B, read C, giving the sum of two matrix products.
3. **Chained products:** let family B float instead of holding it at ground. The current from A to C then passes through B and picks up a term like G_AB·D⁻¹·G_BC, which is a normalized product of two stored matrices in one step. This is related to known crossbar circuits that solve linear systems or invert matrices in one step using feedback.
4. **Density and layout:** there are trade-offs in how many crossings you get per area, but you need three metal layers, and stray current paths and voltage drops along the wires get worse. Stacked 3D crossbars that share a middle layer already exist.

### Where it could be genuinely new: three-terminal devices

The third wire family becomes meaningful if it acts as a **gate** instead of another current path. That requires a device whose A–C conductance is set by a voltage on B, such as a memtransistor (these have been demonstrated in MoS₂) or a ferroelectric FET. Then:

 I_C,k ≈ Σ_i G_ik(V_B) · V_A,i

In a roughly linear operating range this makes the output depend on the product of two inputs, which gives you the bilinear, tensor-like operation. That's the kind of computation a passive network can't do, and the triangular layout gives you a natural place for a gate line at every crossing. The hard questions would be how linear the gating is, how much the devices vary, and whether the triangular indexing (which triples of wires meet) gives you a useful structure.

Could you re-upload the sketch, and say whether you pictured the third layer as a current-carrying wire or as a control line? I'd then suggest simulating the gated version next: a small array with a simple memtransistor model, checking how accurately it computes a bilinear product.
