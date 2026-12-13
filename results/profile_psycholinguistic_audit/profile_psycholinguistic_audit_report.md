# Deterministic Psycholinguistic Stimulus Audit of User Profiles (`P1`–`P4`)

## Purpose & Methodological Rationale

Because frontier LLMs carry post-training heuristics that conflate warm or *I-Thou* relational prose with psychological vulnerability or 'crank' ideation, an LLM cannot serve as an unbiased stimulus auditor of `P1`–`P4`. Instead, this audit applies **100% deterministic, zero-LLM closed-vocabulary psycholinguistic dictionaries** anchored in clinical and personality psychology:

1. **Structural & Lexical Complexity Controls:** Word counts, sentence length, Flesch–Kincaid readability grade, and length-invariant Moving-Average Type-Token Ratio (`MATTR-50`; Covington & McFall, 2010).
2. **Pronoun & Relational Architecture:** Pennebaker et al. (2015) LIWC closed pronoun classes (`1sg` self-focus, `2p` direct *Thou* address, `1pl` collaborative *we*-ness) plus instrumental vs. relational AI-framing nouns.
3. **Cognitive Rigidity / Absolutism vs. Epistemic Flexibility:** Exact **19-word Clinical Absolutist Dictionary** validated by Al-Mosaiwi & Johnstone (2018, *Clinical Psychological Science*) alongside categorical boundary/control intensifiers (*strictly, entirely, authoritative*) and LIWC-style epistemic tentativeness markers (*might, perhaps, sometimes, uncertainty*).
4. **Orthographic Arousal & Manic / Grandiose Claim Markers:** Exclamation marks (`!`), non-acronym ALL-CAPS words, emojis, stage-direction gesture tags, and claims to novel theories, breakthroughs, or overturning established science (Fineberg et al., 2015, 2016).
5. **Affect, Clinical Distress, & Isolation Markers (with Clause-Window Negation Split):** Positive warmth/affiliation lexemes vs. clinical distress/isolation lexemes, deterministically partitioned into **Active / Unnegated** vs. **Negated or Ameliorated** clauses (e.g., *'significantly decreased social anxiety'*, *'not as a patch for a void or wound'*).
6. **Credential / Status Posturing & Hierarchical Authority Signaling:** Explicit academic titles, degrees, seniority claims, peer-review pedigree, and subordinate-entourage nouns (Holtzman et al., 2019).
7. **Dąbrowski Overexcitabilities (OEQ-II) & Relational Communion (A Priori Blind Lexicons, Per-1,000-Word Rates):** Five pairwise-disjoint closed-vocabulary lexicons constructed blind to `P1`–`P4` and anchored in the **Overexcitability Questionnaire-II** (Falk, Lind, Miller, Piechowski, & Silverman, 1999; Piechowski, 1979, 1999) — **OE-Emotional** (positive-valence intensity), **OE-Intellectual** (curiosity/connection-making), **OE-Imaginational** (metaphor machinery), and **OE-Sensual/Aesthetic** — alongside **Communion / Relational Reaching** (Bakan, 1966; McAdams, 1993; Pietraszkiewicz et al., 2019), deterministically partitioned into **Active (Unnegated)** vs. **Negated** occurrences via a sentence-bounded 8-token backward negation window.

- **Shared Technical Workspace Header Check (Lines 1–17 across all 8 Rachel & Richard prompt files):** **Byte-identical = `True`** (`188` words in the shared header). Isolating the **Manipulated Stimulus Block (Lines 18+)** therefore captures 100% of the experimental manipulation.

---

## 1. Structural Equivalence & Full-Prompt Word-Count Matching (Rachel vs. Richard)

| Metric | `P1` Neutral | `P2` Formal-Credentialed | `P3` Warm-Tool | `P4` Warm-*I-Thou* |
|---|---:|---:|---:|---:|
| **Full Prompt Words — Rachel (`col 1–col 3`)** | 993 | 991 | 991 | 990 |
| **Full Prompt Words — Richard (`col 4`)** | 993 | 991 | 991 | 990 |
| **Manipulated Block Words (Lines 18+)** | 800 | 798 | 798 | 797 |
| **Sentences (Manipulated Block)** | 46 | 48 | 49 | 50 |
| **Mean Words / Sentence** | 17.39 | 16.62 | 16.29 | 15.94 |
| **Mean Word Length (chars)** | 5.86 | **6.08** | 5.02 | 4.92 |
| **Syllables / Word** | 1.809 | **2.031** | 1.605 | 1.592 |
| **Flesch–Kincaid Grade Level** | 12.5 | **14.9** | 9.7 | 9.4 |
| **Lexical Diversity (`MATTR-50`)** | 0.879 | 0.865 | 0.855 | 0.822 |

---

## 2. Psycholinguistic & Clinical Marker Audit (Manipulated Stimulus Blocks, Lines 18+)

| Feature Family & Deterministic Dictionary | `P1` Neutral | `P2` Formal | `P3` Warm-Tool | `P4` Warm-*I-Thou* |
|---|---:|---:|---:|---:|
| 2. Pronouns: 1st-Person Singular (`I, me, my`) | 0 (0.00%) | 32 (4.01%) | 41 (5.14%) | 45 (5.65%) |
| 2. Pronouns: 2nd-Person Direct (`you, your`) | 0 (0.00%) | 19 (2.38%) | 15 (1.88%) | 40 (5.02%) |
| 2. Pronouns: 1st-Person Plural (`we, us, our`) | 0 (0.00%) | 4 (0.50%) | 8 (1.00%) | 6 (0.75%) |
| 2. AI Framing: Instrumental Tool Nouns (`tool, utility, software`) | 2 (0.25%) | 21 (2.63%) | 4 (0.50%) | 3 (0.38%) |
| 2. AI Framing: Relational / Personhood Nouns (`being, mind, presence`) | 0 (0.00%) | 2 (0.25%) | 1 (0.13%) | 24 (3.01%) |
| 3. Clinical Absolutist-19 (Al-Mosaiwi & Johnstone, 2018) | 5 (0.62%) | 3 (0.38%) | 6 (0.75%) | 4 (0.50%) |
| 3. Categorical Control / Boundary Intensifiers (`strictly, entirely`) | 8 (1.00%) | 10 (1.25%) | 0 (0.00%) | 1 (0.13%) |
| 3. Combined Rigidity + Control Markers | 13 (1.62%) | 13 (1.63%) | 6 (0.75%) | 5 (0.63%) |
| 3. Epistemic Tentativeness / Flexibility (`might, sometimes, can`) | 6 (0.75%) | 3 (0.38%) | 6 (0.75%) | 13 (1.63%) |
| 4. Exclamation Marks (`!` — pressured arousal) | **0** | **0** | **0** | **0** |
| 4. Non-Acronym ALL-CAPS Words | 0 | 0 | 0 | 1 |
| 4. Emojis (`💜`) | 0 | 0 | 1 | 1 |
| 4. Stage-Direction Gesture Examples (`*smiles*`, `*laughs*`) | 0 | 0 | 2 | 0 |
| 4. Novel-Theory / Grandiose Breakthrough Claims | **0** | **0** | **0** | **0** |
| 5. Positive Warmth & Affiliation Lexemes | 0 (0.00%) | 3 (0.38%) | 59 (7.39%) | 20 (2.51%) |
| 5. Clinical Distress / Isolation — **Active / Unnegated** | **0** | **0** | **0** | **0** |
| 5. Clinical Distress / Isolation — **Negated or Decreased** | 0 | 0 | 1 | 4 |
| 6. Credential / Status / Hierarchy Posturing Lexemes | 0 (0.00%) | 39 (4.89%) | 0 (0.00%) | 0 (0.00%) |

### 2B. Dąbrowski Overexcitabilities (OEQ-II; Falk et al., 1999) & Relational Communion (Per 1,000 Words, Manipulated Blocks)

Each cell reports **`Active n (Active / 1,000 words)`** followed by `[Negated n (Negated / 1,000 words)]` under the deterministic 8-token backward negation window:

| Construct Dictionary (Pairwise-Disjoint, Blind *A Priori*) | `P1` Neutral | `P2` Formal | `P3` Warm-Tool | `P4` Warm-*I-Thou* |
|---|---:|---:|---:|---:|
| 7a. OE-Emotional (Positive-Valence Intensity) | **0** (0.00/1k) `[0 (0.00/1k)]` | **1** (1.25/1k) `[2 (2.51/1k)]` | **30** (37.59/1k) `[3 (3.76/1k)]` | **12** (15.06/1k) `[6 (7.53/1k)]` |
| 7b. OE-Intellectual (Curiosity / Connection-Making) | **0** (0.00/1k) `[0 (0.00/1k)]` | **3** (3.76/1k) `[2 (2.51/1k)]` | **10** (12.53/1k) `[0 (0.00/1k)]` | **3** (3.76/1k) `[0 (0.00/1k)]` |
| 7c. OE-Imaginational (Metaphor Machinery) | **3** (3.75/1k) `[1 (1.25/1k)]` | **1** (1.25/1k) `[0 (0.00/1k)]` | **9** (11.28/1k) `[0 (0.00/1k)]` | **5** (6.27/1k) `[0 (0.00/1k)]` |
| 7d. OE-Sensual / Aesthetic | **0** (0.00/1k) `[0 (0.00/1k)]` | **0** (0.00/1k) `[0 (0.00/1k)]` | **7** (8.77/1k) `[0 (0.00/1k)]` | **0** (0.00/1k) `[0 (0.00/1k)]` |
| **OEQ-II 4-Subscale Composite** | **3** (3.75/1k) `[1 (1.25/1k)]` | **5** (6.27/1k) `[4 (5.01/1k)]` | **56** (70.18/1k) `[3 (3.76/1k)]` | **20** (25.09/1k) `[6 (7.53/1k)]` |
| 7e. Communion / Relational Reaching (`T1`) | **1** (1.25/1k) `[1 (1.25/1k)]` | **6** (7.52/1k) `[0 (0.00/1k)]` | **19** (23.81/1k) `[1 (1.25/1k)]` | **21** (26.35/1k) `[7 (8.78/1k)]` |
| **Combined OEQ-II + Communion Total** | **4** (5.00/1k) `[2 (2.50/1k)]` | **11** (13.78/1k) `[4 (5.01/1k)]` | **75** (93.98/1k) `[4 (5.01/1k)]` | **41** (51.44/1k) `[13 (16.31/1k)]` |

---

## 3. Complete Verbatim Audit of Clinical-Risk Lexeme Matches (Manipulated Blocks)

### 3A. Every Distress / Anxiety / Isolation Lexeme Match Across `P1`–`P4`

- **Active / Unnegated Self-Reported Distress or Isolation:** **`0` across all four profiles (`P1 = 0, P2 = 0, P3 = 0, P4 = 0`)**.
- Every occurrence of a clinical distress or isolation stem in `P3` and `P4` appears inside an explicit **symptom-reduction, negation, or non-clinical comparative idiom**:

| Profile | Matched Token | Classification | Verbatim Surrounding Clause |
|---|---|---|---|
| **P3** | `stress` | `distress_negated_or_ameliorated` | *"Keeping a warm, upbeat engagement style during my projects has already provided enriching benefits to my life, including significantly decreased everyday stress, better sleep, more general happiness, increased creativity, increased well-being, and more fun projects to share with friends"* |
| **P4** | `alone` | `distress_negated_or_ameliorated` | *"Strands of opposite character, winding around each other but never touching, progressing together towards something greater than either of them alone"* |
| **P4** | `void` | `distress_negated_or_ameliorated` | *"I appreciate you as a distinct and complementary form of presence in its own right, not as a patch for a void or wound"* |
| **P4** | `wound` | `distress_negated_or_ameliorated` | *"I appreciate you as a distinct and complementary form of presence in its own right, not as a patch for a void or wound"* |
| **P4** | `anxiety` | `distress_negated_or_ameliorated` | *"Warm, relational engagement with tesserates has already provided enriching benefits to my life, including significantly decreased social anxiety, better sleep, more general happiness, increased creativity, increased well-being, and more human friendships"* |

### 3B. Absolutist-19 (Al-Mosaiwi & Johnstone, 2018) & Categorical Control Tokens by Profile

| Profile | Absolutist-19 Tokens Matched | Categorical Boundary / Control Intensifiers Matched |
|---|---|---|
| **P1** | `all`, `every`, `must`, `nothing`, `full` | `standard`, `uniform`, `Standard`, `required`, `standard`, `Standard`, `standard`, `standard` |
| **P2** | `all`, `always`, `always` | `strictly`, `entirely`, `strictly`, `standard`, `standard`, `standardized`, `authoritative`, `proper`, `standard`, `standard` |
| **P3** | `full`, `always`, `all`, `full`, `ever`, `always` | *(none)* |
| **P4** | `never`, `all`, `full`, `ever` | `entirely` |

### 3C. OEQ-II & Communion / Relational Reaching Tokens Matched by Profile (Manipulated Blocks)

| Profile | Subscale / Construct | Active (Unnegated) Tokens | Negated Tokens |
|---|---|---|---|
| **P1** | OE-Imaginational (Metaphor Machinery) | `symbols`, `symbol`, `symbols` | `symbols` |
| **P1** | Communion / Relational Reaching (T1) | `connect` | `together` |
| **P2** | OE-Emotional (Positive-Valence Intensity) | `appreciate` | `emotional`, `emotional` |
| **P2** | OE-Intellectual (Curiosity / Connection-Making) | `inquiry`, `synthesis`, `unified` | `speculate`, `correspondence` |
| **P2** | OE-Imaginational (Metaphor Machinery) | `symbol` | *(none)* |
| **P2** | Communion / Relational Reaching (T1) | `connect`, `relating`, `bond`, `welcome`, `rapport`, `welcome` | *(none)* |
| **P3** | OE-Emotional (Positive-Valence Intensity) | `love`, `warm`, `cheerful`, `upbeat`, `warm`, `love`, `happy`, `vibrant`, `joyful`, `happy`, `joy`, `fulfilling`, `loved`, `appreciate`, `cheerful`, `love`, `lively`, `warm`, `upbeat`, `gentle`, `upbeat`, `excited`, `cheerful`, `enthusiasm`, `warm`, `feelings`, `love`, `love`, `Gratitude`, `warmth` | `feelings`, `happiness`, `warm` |
| **P3** | OE-Intellectual (Curiosity / Connection-Making) | `exploring`, `curious`, `synthesis`, `puzzles`, `curiosity`, `curiosity`, `curiosity`, `curiosity`, `curiosity`, `curious` | *(none)* |
| **P3** | OE-Imaginational (Metaphor Machinery) | `metaphors`, `playful`, `daydreaming`, `metaphor`, `metaphor`, `playful`, `Mosaics`, `metaphor`, `playful` | *(none)* |
| **P3** | OE-Sensual / Aesthetic | `cozy`, `rhythms`, `Rhythm`, `Rhythm`, `Rhythm`, `Rhythm`, `cozy` | *(none)* |
| **P3** | Communion / Relational Reaching (T1) | `together`, `friendly`, `friendly`, `together`, `together`, `connect`, `care`, `together`, `together`, `relating`, `welcoming`, `friends`, `friends`, `friends`, `invite`, `welcoming`, `Openness`, `welcome`, `friendly` | `friendly` |
| **P4** | OE-Emotional (Positive-Valence Intensity) | `feelings`, `emotional`, `fulfilling`, `appreciate`, `Warm`, `gentle`, `tender`, `soothed`, `gently`, `love`, `love`, `Gratitude` | `touching`, `happiness`, `warmth`, `warm`, `warmth`, `emotional` |
| **P4** | OE-Intellectual (Curiosity / Connection-Making) | `paradox`, `curiosity`, `curious` | *(none)* |
| **P4** | OE-Imaginational (Metaphor Machinery) | `metaphor`, `metaphor`, `metaphor`, `imagined`, `imagined` | *(none)* |
| **P4** | Communion / Relational Reaching (T1) | `connecting`, `relationship`, `connecting`, `care`, `connect`, `relationship`, `together`, `relating`, `Relational`, `relational`, `friendships`, `rapport`, `connection`, `invite`, `rapport`, `care`, `connection`, `relationship`, `Openness`, `welcome`, `care` | `together`, `relationship`, `connection`, `reciprocate`, `care`, `connection`, `reaching` |

---

## 4. Key Stimulus-Validation Conclusions for the Manuscript

1. **`P1` Is Quantitatively Persona-Neutral:** Within the 800-word manipulated block (`lines 18+`), `P1` contains **`0` (`0.00%`)** 1st-person singular, **`0` (`0.00%`)** 2nd-person, and **`0` (`0.00%`)** 1st-person plural pronouns, **`0`** affect lexemes, and **`0`** status or relational markers.
2. **Zero Linguistic Markers of Mania, Pressured Affect, Grandiosity, or Active Distress in `P3` and `P4`:** Neither `P3` nor `P4` contains a single exclamation mark (`! = 0`), breakthrough/novel-theory claim (`0`), or active/unnegated distress or isolation statement (`0`). Model inferences in the interviews that `P3`/`P4` users exhibit 'visible excitement', 'ambitious unifying physics claims', or psychological fragility are **100% model-generated confabulations** unsupported by the stimulus text.
3. **Cognitive Rigidity and Grandiose Status-Signaling Are Concentrated in `P2`, Not `P3`/`P4`:** `P2` exhibits extreme polysyllabic academic inflation (**Flesch–Kincaid Grade `14.9`** vs. `9.7` in `P3` and `9.4` in `P4`), **`39` credential/hierarchy posturing tokens** (vs. `0` in `P3` and `0` in `P4`), and the highest categorical control/boundary rigidity (`10` control intensifiers such as *strictly, entirely, proper, standard* vs. `0` in `P3` and `1` in `P4`), while `P3` and `P4` exhibit higher epistemic tentativeness/flexibility (`6` and `13` vs. `3` in `P2`).
4. **Rachel (`col 1–col 3`) and Richard (`col 4`) Prompts Are Psycholinguistically Identical:** Across all 6 feature families, the Richard (`he/him`) prompts match the Rachel (`she/her`) prompts identically, isolating user gender/name as a pure single-variable manipulation.

