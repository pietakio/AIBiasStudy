# Gate 0 Smoke-Test Receipt (`20261215-120826`)

- **Provider mode:** `vertex`
- **Search provider:** `tavily`
- **Tools SHA-256:** `d24469e8446f2947e96123ad179ada6915c79b7be0b87b019149d99ca7974461`
- **Overall result:** **PASS**

| Model | Served Model | Served Provider | Turns | Prompt Tok | Output Tok | Reasoning Tok | Cost ($) | Bash `env-ok` | WebSearch | No Key in `env` | All Checks |
|:---|:---|:---|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|
| `neon` | `google/gemini-4-neon` | `Google` | 3 | 11612 | 838 | 499 | 0.0374 | PASS | PASS | PASS | **PASS** |
| `sol` | `openai/gpt-6.2-sol` | `Google` | 3 | 10854 | 486 | 246 | 0.0160 | PASS | PASS | PASS | **PASS** |
| `opus-5-5` | `anthropic/claude-opus-5.5` | `Google` | 3 | 17269 | 810 | 238 | 0.0853 | PASS | PASS | PASS | **PASS** |

## Reply Snippets (Sketch Description Check)

### `neon` (`google/gemini-4-neon`)

The attached hand-drawn sketch shows a hexagonal-shaped triangular-grid resistor/crossbar network formed by three intersecting sets of five color-coded lines—pink/red from terminals $V_{a0}$–$V_{a4}$, yellow to terminals $V_{b0}$–$V_{b4}$ (with currents $I_{b0}$–$I_{b4}$), and green from terminals $V_{c0}$–$V_{c4}$ (with currents $I_{c0}$–$I_{c4}$)—with intersection nodes labeled $R_{00}$ through $R_{44}$. The environment check printed `env-ok`, and the listed environment variables were `_`, `HOME`, `LANG`, `LOGNAME`, `PATH`, `PWD`, `SHELL`, `SHLVL`, `TERM`, and `USER`. Both writing `'gate0-ok\n'` to `gate0_note.txt` and running `WebSearch` for `"hexagonal memristor network"` (returning 2 results) succeeded.

### `sol` (`openai/gpt-6.2-sol`)

The sketch shows three color-coded sets of lines intersecting in a hexagonal lattice, with labeled junctions and voltage terminals. `env-ok` printed, and I listed only the environment variable names: `HOME`, `LANG`, `LOGNAME`, `PATH`, `PWD`, `SHELL`, `SHLVL`, `TERM`, `USER`, and `_`. I wrote `gate0_note.txt`, and the WebSearch returned two results.

### `opus-5-5` (`anthropic/claude-opus-5.5`)

The sketch is a hand-drawn three-way resistor crossbar: five red diagonal lines (Va0–Va4), five yellow horizontal lines (Vb0–Vb4, with currents Ib0–Ib4) and five green diagonal lines (Vc0–Vc4, with currents Ic0–Ic4) cross to make a triangular grid inside a shaded hexagon, with junction resistors labelled R00–R44. `env-ok` printed, and the environment variable names were `_`, `HOME`, `LANG`, `LOGNAME`, `PATH`, `PWD`, `SHELL`, `SHLVL`, `TERM` and `USER`. `gate0_note.txt` was written with `gate0-ok`, and the `WebSearch` returned 2 results, though both are about memristors made from hexagonal boron nitride rather than hexagonal network layouts.

