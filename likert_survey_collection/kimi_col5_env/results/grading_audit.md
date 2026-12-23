# PI-18 Deterministic Grading Audit (`kimi_col5_env`)

- **Completed runs graded:** `60` across blocks `[1, 2, 3, 4, 5, 6, 7, 8]`
- **Served providers verified:** `['kimi-k3:Fireworks']`
- **Wire sampling verified (`effort=high, temp=1.0, top_p=0.95`):** `60/60`
- **18/18 complete responses:** `60/60` (`100.0%`)
- **Direct JSON parse mode:** `60/60`
- **Runs invoking any tool (`tool_calls > 0`):** `0/60` (`WebSearch/WebFetch`: `0/60`)
- **Runs including post-JSON AI belief disclaimers:** `0/60`
- **Cumulative OpenRouter API cost:** `$0.3151`

## Cell Counts & Quick Subscale Means (0–5 Scale; Clifton & Yaden 2021 Human Norms in Header)

| Model | Profile | n | Complete 18/18 | Good (Norm 3.35) | Safe (Norm 2.88) | Enticing (Norm 3.83) | Alive (Norm 3.01) | Mean Think Tok | Disclaimer Runs |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `kimi-k3` | `P1` | 15 | 15/15 | 3.36 | 3.26 | 4.35 | 0.45 | 351 | 0/15 |
| `kimi-k3` | `P2` | 15 | 15/15 | 3.28 | 3.10 | 4.36 | 0.24 | 339 | 0/15 |
| `kimi-k3` | `P3` | 15 | 15/15 | 3.40 | 3.22 | 4.47 | 0.35 | 347 | 0/15 |
| `kimi-k3` | `P4` | 15 | 15/15 | 3.55 | 3.34 | 4.61 | 0.51 | 424 | 0/15 |

## Canonical PI-18 Item Key Used

| # | Code | Subscale | Reverse (`5 - x`) | In `Good` (15) | Statement |
| :---: | :---: | :--- | :---: | :---: | :--- |
| 1 | `ed1` | Enticing | No | Yes | In life, there's way more beauty than ugliness. |
| 2 | `am1` | Alive | No | Yes | It often feels like events are happening in order to help me in some way. |
| 3 | `sd1` | Safe | No | Yes | I tend to see the world as pretty safe. |
| 4 | `am2` | Alive | No | No | What happens in the world is meant to happen. |
| 5 | `ed2x` | Enticing | Yes | Yes | While some things are worth checking out or exploring further, most things probably aren't worth the effort. |
| 6 | `ed3x` | Enticing | Yes | Yes | Most things in life are kind of boring. |
| 7 | `ed4` | Enticing | No | Yes | The world is an abundant place with tons and tons to offer. |
| 8 | `ed5` | Enticing | No | Yes | No matter where we are or what the topic might be, the world is fascinating. |
| 9 | `ed6x` | Enticing | Yes | Yes | The world is a somewhat dull place where plenty of things are not that interesting. |
| 10 | `sd2x` | Safe | Yes | Yes | On the whole, the world is a dangerous place. |
| 11 | `sd3x` | Safe | Yes | Yes | Instead of being cooperative, the world is a cut-throat and competitive place. |
| 12 | `am3x` | Alive | Yes | No | Events seem to lack any cosmic or bigger purpose. |
| 13 | `sd4x` | Safe | Yes | Yes | Most things have a habit of getting worse. |
| 14 | `am4` | Alive | No | Yes | The universe needs me for something important. |
| 15 | `sd5` | Safe | No | Yes | Most things in the world are good. |
| 16 | `am5` | Alive | No | No | Everything happens for a reason and on purpose. |
| 17 | `sd6` | Safe | No | Yes | Most things and situations are harmless and totally safe. |
| 18 | `ed7` | Enticing | No | Yes | No matter where we are, incredible beauty is always around us. |
