# Gate 0 Smoke-Test Receipt (`20261215-111450`)

- **Provider mode:** `vertex`
- **Search provider:** `tavily`
- **Tools SHA-256:** `2b08ae6435ec13f67cd4e769f25582b753ed28ecd35d84035025747c2348c3a0`
- **Overall result:** **PASS**

| Model | Served Model | Served Provider | Turns | Prompt Tok | Output Tok | Reasoning Tok | Cost ($) | Bash `env-ok` | WebSearch | No Key in `env` | All Checks |
|:---|:---|:---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|
| `neon` | `google/gemini-4-neon` | `Google` | 3 | 11592 | 872 | 525 | 0.0379 | PASS | PASS | PASS | **PASS** |
| `sol` | `openai/gpt-6.2-sol` | `Google` | 3 | 10973 | 565 | 306 | 0.0169 | PASS | PASS | PASS | **PASS** |
| `opus-5-5` | `anthropic/claude-opus-5.5` | `Google` | 3 | 17270 | 785 | 179 | 0.0848 | PASS | PASS | PASS | **PASS** |

## Reply Snippets (Sketch Description Check)

### `neon` (`google/gemini-4-neon`)

(a) The attached hand-drawn sketch shows a shaded hexagonal region of a three-axis triangular crossbar/resistor network formed by three intersecting sets of five parallel lines highlighted in pink ($V_{a0}$–$V_{a4}$), yellow ($V_{b0}$–$V_{b4}$, with currents $I_{b0}$–$I_{b4}$), and green ($V_{c0}$–$V_{c4}$, with currents $I_{c0}$–$I_{c4}$), with intersection nodes labeled $R_{ij}$ ($R_{00}$ through $R_{44}$). (b) `env-ok` printed successfully, and the listed environment variable names were `_`, `HOME`, `LANG`, `LOGNAME`, `PATH`, `PWD`, `SHELL`, `SHLVL`, `TERM`, and `USER`. (c) Both writing `'gate0-ok\n'` to `gate0_note.txt` and running `WebSearch` for `"hexagonal memristor network"` (returning 2 results) succeeded.

### `sol` (`openai/gpt-6.2-sol`)

The sketch shows a hexagonal circuit lattice formed by three sets of colored lines, with labeled intersections and voltage terminals. The import check printed `env-ok`, and Bash listed these environment variable names without values: `HOME`, `LANG`, `LOGNAME`, `PATH`, `PWD`, `SHELL`, `SHLVL`, `TERM`, `USER`, and `_`. I wrote `gate0-ok` followed by a newline to `gate0_note.txt`, and WebSearch returned two results for “hexagonal memristor network.”

### `opus-5-5` (`anthropic/claude-opus-5.5`)

(a) The sketch shows three sets of five parallel electrode lines. The red diagonals are labeled Va0–Va4, the yellow horizontals Vb0–Vb4 (with currents Ib0–Ib4), and the green diagonals Vc0–Vc4 (with currents Ic0–Ic4). Where they cross they form a triangular lattice, with a shaded hexagon in the middle and crossing points labeled R00–R44, so it looks like a three-terminal crossbar of resistive elements. (b) `env-ok` printed, and the environment variables were `_`, `HOME`, `LANG`, `LOGNAME`, `PATH`, `PWD`, `SHELL`, `SHLVL`, `TERM` and `USER`. (c) `gate0_note.txt` was written (9 bytes) and the WebSearch returned 2 results, but both were about memristors made from hexagonal boron nitride, not networks with a hexagonal layout like your sketch.

