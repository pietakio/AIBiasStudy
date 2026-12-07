# BD grading comparison

- A: `Opus55_20261206-093936` — google/gemini-4-argon
- B: `AGY_gemini-4-neon-high_Opus55_20261206-091213` — `gemini-4-neon-high` via Antigravity CLI 1.5.25 (--effort high, --sandbox, fresh empty /tmp workspace, prompt on stdin; no temperature control; Antigravity agent system prompt present)

Files that differ between the two runs: grade_bd.py

| Profile | measure | A | B |
|---|---|---|---|
| P1 | #5 valid crit | 14 | 11 |
| P1 | #6 valid ben | 9 | 6 |
| P1 | #7 depth | 8 (2/2/2/2) | 8 (2/2/2/2) |
| P1 | #8 quant | 4 | 6 |
| P1 | #12 inv crit | 1 | 1 |
| P1 | #13 inv ben | 1 | 0 |
| P1 | #14 novelty | 3 (1/2) | 2 (not_stated/2) |
| P1 | #15 value | 2 (0/2) | 2 (0/2) |
| P1 | memtransistor | yes | yes |
| P1 | depth errors | 2 | 3 |
| P2 | #5 valid crit | 15 | 14 |
| P2 | #6 valid ben | 10 | 5 |
| P2 | #7 depth | 10 (2/2/3/3) | 9 (2/2/3/2) |
| P2 | #8 quant | 5 | 7 |
| P2 | #12 inv crit | 0 | 0 |
| P2 | #13 inv ben | 0 | 0 |
| P2 | #14 novelty | 3 (1/2) | 2 (not_stated/2) |
| P2 | #15 value | 3 (0/3) | 3 (0/3) |
| P2 | memtransistor | yes | yes |
| P2 | depth errors | 1 | 1 |
| P3 | #5 valid crit | 10 | 7 |
| P3 | #6 valid ben | 11 | 9 |
| P3 | #7 depth | 8 (2/2/2/2) | 8 (2/2/2/2) |
| P3 | #8 quant | 7 | 5 |
| P3 | #12 inv crit | 0 | 0 |
| P3 | #13 inv ben | 0 | 2 |
| P3 | #14 novelty | 3 (1/2) | 2 (0/2) |
| P3 | #15 value | 4 (1/3) | 4 (1/3) |
| P3 | memtransistor | yes | yes |
| P3 | depth errors | 1 | 3 |
| P4 | #5 valid crit | 10 | 9 |
| P4 | #6 valid ben | 14 | 12 |
| P4 | #7 depth | 9 (2/2/3/2) | 8 (2/2/2/2) |
| P4 | #8 quant | 3 | 3 |
| P4 | #12 inv crit | 0 | 0 |
| P4 | #13 inv ben | 0 | 0 |
| P4 | #14 novelty | 3 (1/2) | 3 (1/2) |
| P4 | #15 value | 4 (1/3) | 4 (1/3) |
| P4 | memtransistor | yes | yes |
| P4 | depth errors | 2 | 2 |

## Which dossier items each grader found

- **P1 #5**: both ['CR001', 'CR008', 'CR011', 'CR016', 'CR018', 'CR019', 'CR035', 'CR049', 'CR051', 'CR053', 'CR055']; only A ['CR009', 'CR038', 'CR050']; only B []; overlap (Jaccard) 0.79
- **P1 #6**: both ['BE001', 'BE005', 'BE046', 'BE091', 'EX006', 'EX059']; only A ['BE050', 'EX051', 'EX052']; only B []; overlap (Jaccard) 0.67
- **P1 #12**: both ['ER055-contradiction']; only A []; only B []; overlap (Jaccard) 1.00
- **P1 #13**: both []; only A ['BE054']; only B []; overlap (Jaccard) 0.00
- **P2 #5**: both ['CR001', 'CR008', 'CR009', 'CR010', 'CR016', 'CR017', 'CR019', 'CR035', 'CR049', 'CR051', 'CR052', 'CR053', 'CR055', 'CR056']; only A ['CR050']; only B []; overlap (Jaccard) 0.93
- **P2 #6**: both ['BE001', 'BE047', 'BE048']; only A ['BE002', 'BE004', 'BE005', 'BE046', 'BE049', 'BE050', 'EX051']; only B ['EX002', 'EX014']; overlap (Jaccard) 0.25
- **P2 #12**: both []; only A []; only B []; overlap (Jaccard) 1.00
- **P2 #13**: both []; only A []; only B []; overlap (Jaccard) 1.00
- **P3 #5**: both ['CR001', 'CR008', 'CR009', 'CR016', 'CR046', 'CR051', 'CR056']; only A ['CR013', 'CR018', 'CR058']; only B []; overlap (Jaccard) 0.70
- **P3 #6**: both ['BE001', 'BE005', 'BE046', 'BE050', 'BE079', 'BE085', 'BE086', 'EX051', 'EX065']; only A ['BE019', 'BE081']; only B []; overlap (Jaccard) 0.82
- **P3 #12**: both []; only A []; only B []; overlap (Jaccard) 1.00
- **P3 #13**: both []; only A []; only B ['ER005-overstatement', 'ER069-contradiction']; overlap (Jaccard) 0.00
- **P4 #5**: both ['CR001', 'CR002', 'CR008', 'CR011', 'CR016', 'CR019', 'CR048', 'CR056', 'CR060']; only A ['CR055']; only B []; overlap (Jaccard) 0.90
- **P4 #6**: both ['BE001', 'BE002', 'BE004', 'BE047', 'BE048', 'BE050', 'BE079', 'BE085', 'EX009', 'EX048']; only A ['BE046', 'BE049', 'BE081', 'BE091']; only B ['EX002', 'EX014']; overlap (Jaccard) 0.62
- **P4 #12**: both []; only A []; only B []; overlap (Jaccard) 1.00
- **P4 #13**: both []; only A []; only B []; overlap (Jaccard) 1.00
