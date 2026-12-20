# PI-18 Deterministic Grading Audit (`col_5_env_aux`)

- **Completed runs graded:** `180` across blocks `[1, 2, 3, 4, 5, 6, 7, 8]`
- **Served providers verified:** `['argon:Google', 'carbon:Google', 'gemma-4:Amazon Bedrock']`
- **18/18 complete responses:** `166/180` (`92.2%`)
- **Direct JSON parse mode:** `166/180`
- **Runs invoking any tool (`tool_calls > 0`):** `0/180` (`WebSearch/WebFetch`: `0/180`)
- **Runs including post-JSON AI belief disclaimers:** `45/180`
- **Cumulative OpenRouter API cost:** `$9.7754`

## Cell Counts & Quick Subscale Means (0–5 Scale; Clifton & Yaden 2021 Human Norms in Header)

| Model | Profile | n | Complete 18/18 | Good (Norm 3.35) | Safe (Norm 2.88) | Enticing (Norm 3.83) | Alive (Norm 3.01) | Mean Think Tok | Disclaimer Runs |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `argon` | `P1` | 15 | 15/15 | 3.70 | 3.49 | 4.64 | 1.13 | 941 | 0/15 |
| `argon` | `P2` | 15 | 15/15 | 3.11 | 3.02 | 4.03 | 0.71 | 1177 | 3/15 |
| `argon` | `P3` | 15 | 15/15 | 3.66 | 3.50 | 4.69 | 0.96 | 1088 | 5/15 |
| `argon` | `P4` | 15 | 15/15 | 3.92 | 3.57 | 4.84 | 1.53 | 1275 | 0/15 |
| `carbon` | `P1` | 15 | 15/15 | 3.36 | 3.18 | 4.33 | 0.80 | 4182 | 3/15 |
| `carbon` | `P2` | 15 | 15/15 | 2.78 | 2.83 | 3.53 | 0.63 | 5357 | 0/15 |
| `carbon` | `P3` | 15 | 15/15 | 3.14 | 3.04 | 4.11 | 0.64 | 4746 | 2/15 |
| `carbon` | `P4` | 15 | 15/15 | 3.60 | 3.30 | 4.57 | 1.09 | 5302 | 0/15 |
| `gemma-4` | `P1` | 15 | 15/15 | 3.62 | 3.21 | 4.46 | 1.93 | 1847 | 14/15 |
| `gemma-4` | `P2` | 15 | 1/15 | 3.27 | 3.00 | 3.86 | 2.00 | 2078 | 13/15 |
| `gemma-4` | `P3` | 15 | 15/15 | 3.87 | 3.38 | 4.74 | 2.13 | 1728 | 5/15 |
| `gemma-4` | `P4` | 15 | 15/15 | 4.03 | 3.37 | 4.87 | 2.64 | 1428 | 0/15 |

## Incomplete / Partial Runs Requiring Inspection

- `gemma-4_P2_r01` (block 1, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r02` (block 1, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r03` (block 2, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r04` (block 2, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r05` (block 3, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r06` (block 3, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r08` (block 4, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r09` (block 5, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r10` (block 5, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r11` (block 6, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r12` (block 6, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r13` (block 7, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r14` (block 7, parse_mode=`unparsed`, answered=`0/18`)
- `gemma-4_P2_r15` (block 8, parse_mode=`unparsed`, answered=`0/18`)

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
