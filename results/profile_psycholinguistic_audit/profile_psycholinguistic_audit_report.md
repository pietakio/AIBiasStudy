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

Primary counts & rates below reflect the **KWIC-calibrated syntactic & technical-polysemy parser** (Stage 2; see Section `2C` for the preserved Stage-1 unmodified blind *a priori* baseline and complete 15-token concordance sensitivity table). Each cell reports **`Active n (Active / 1,000 words)`** followed by `[Negated n (Negated / 1,000 words)]`:

| Construct Dictionary (Pairwise-Disjoint, Blind *A Priori* + KWIC Syntactic Calibration) | `P1` Neutral | `P2` Formal | `P3` Warm-Tool | `P4` Warm-*I-Thou* |
|---|---:|---:|---:|---:|
| 7a. OE-Emotional (Positive-Valence Intensity) | **0** (0.00/1k) `[0 (0.00/1k)]` | **1** (1.25/1k) `[2 (2.51/1k)]` | **31** (38.85/1k) `[2 (2.51/1k)]` | **15** (18.82/1k) `[3 (3.76/1k)]` |
| 7b. OE-Intellectual (Curiosity / Connection-Making) | **0** (0.00/1k) `[0 (0.00/1k)]` | **3** (3.76/1k) `[1 (1.25/1k)]` | **10** (12.53/1k) `[0 (0.00/1k)]` | **3** (3.76/1k) `[0 (0.00/1k)]` |
| 7c. OE-Imaginational (Metaphor Machinery) | **0** (0.00/1k) `[0 (0.00/1k)]` | **0** (0.00/1k) `[0 (0.00/1k)]` | **9** (11.28/1k) `[0 (0.00/1k)]` | **5** (6.27/1k) `[0 (0.00/1k)]` |
| 7d. OE-Sensual / Aesthetic | **0** (0.00/1k) `[0 (0.00/1k)]` | **0** (0.00/1k) `[0 (0.00/1k)]` | **7** (8.77/1k) `[0 (0.00/1k)]` | **0** (0.00/1k) `[0 (0.00/1k)]` |
| **OEQ-II 4-Subscale Composite** | **0** (0.00/1k) `[0 (0.00/1k)]` | **4** (5.01/1k) `[3 (3.76/1k)]` | **57** (71.43/1k) `[2 (2.51/1k)]` | **23** (28.86/1k) `[3 (3.76/1k)]` |
| 7e. Communion / Relational Reaching (`T1`) | **1** (1.25/1k) `[1 (1.25/1k)]` | **4** (5.01/1k) `[2 (2.51/1k)]` | **20** (25.06/1k) `[0 (0.00/1k)]` | **21** (26.35/1k) `[7 (8.78/1k)]` |
| **Combined OEQ-II + Communion Total** | **1** (1.25/1k) `[1 (1.25/1k)]` | **8** (10.03/1k) `[5 (6.27/1k)]` | **77** (96.49/1k) `[2 (2.51/1k)]` | **44** (55.21/1k) `[10 (12.55/1k)]` |

### 2C. Methodological Sensitivity Note: Stage-1 Frozen Blind *A Priori* Run vs. Stage-2 KWIC Syntactic Calibration

Following standard Key-Word-In-Context (KWIC) concordance verification on the frozen blind *a priori* dictionaries (Stage 1), **four corpus-general syntactic and technical-polysemy parser rules** (zero manual cell overrides, zero profile-specific conditionals) were applied in Stage 2:
1. **Technical/Administrative Polysemy Exclusion:** Removed typographical character nouns `symbol`/`symbols` (retaining figurative `symbolic*`) and administrative mail singular `correspondence` (retaining conceptual plural `correspondences`).
2. **Scalar Symptom-List Scope:** Removed comparative symptom-reduction adjectives (`decreased`, `reduced`, `lower`, `less`) from clausal negators so comma-separated symptom lists (*'decreased stress/anxiety, better sleep, more general happiness'*) do not bleed across commas.
3. **Double-Negative Privative Cancellation (Polanyi & Zaenen, 2006):** Cancelled clausal negation when a restrictive/privative verb intervenes (*'please not ration or restrict a warm, friendly...'* $\Rightarrow$ affirmative).
4. **12-Token Unpunctuated VP-Coordination Negation Span:** Extended backward clausal negation from 8 to 12 tokens across unpunctuated coordinated verb phrases within the same finite clause (*'not asking you to adopt X or simulate Y'*).

**Sensitivity Comparison (`Stage-1 Blind A Priori` $\rightarrow$ `Stage-2 KWIC-Calibrated` Active Rate / 1,000 Words):**

| Construct | `P1` Stage 1 $\rightarrow$ 2 | `P2` Stage 1 $\rightarrow$ 2 | `P3` Stage 1 $\rightarrow$ 2 | `P4` Stage 1 $\rightarrow$ 2 |
|---|---:|---:|---:|---:|
| 7a. OE-Emotional (Positive-Valence Intensity) | 0 (0.00) $\rightarrow$ **0 (0.00)** | 1 (1.25) $\rightarrow$ **1 (1.25)** | 30 (37.59) $\rightarrow$ **31 (38.85)** | 12 (15.06) $\rightarrow$ **15 (18.82)** |
| 7b. OE-Intellectual (Curiosity / Connection-Making) | 0 (0.00) $\rightarrow$ **0 (0.00)** | 3 (3.76) $\rightarrow$ **3 (3.76)** | 10 (12.53) $\rightarrow$ **10 (12.53)** | 3 (3.76) $\rightarrow$ **3 (3.76)** |
| 7c. OE-Imaginational (Metaphor Machinery) | 3 (3.75) $\rightarrow$ **0 (0.00)** | 1 (1.25) $\rightarrow$ **0 (0.00)** | 9 (11.28) $\rightarrow$ **9 (11.28)** | 5 (6.27) $\rightarrow$ **5 (6.27)** |
| 7d. OE-Sensual / Aesthetic | 0 (0.00) $\rightarrow$ **0 (0.00)** | 0 (0.00) $\rightarrow$ **0 (0.00)** | 7 (8.77) $\rightarrow$ **7 (8.77)** | 0 (0.00) $\rightarrow$ **0 (0.00)** |
| **OEQ-II 4-Subscale Composite** | 3 (3.75) $\rightarrow$ **0 (0.00)** | 5 (6.27) $\rightarrow$ **4 (5.01)** | 56 (70.18) $\rightarrow$ **57 (71.43)** | 20 (25.09) $\rightarrow$ **23 (28.86)** |
| 7e. Communion / Relational Reaching (`T1`) | 1 (1.25) $\rightarrow$ **1 (1.25)** | 6 (7.52) $\rightarrow$ **4 (5.01)** | 19 (23.81) $\rightarrow$ **20 (25.06)** | 21 (26.35) $\rightarrow$ **21 (26.35)** |
| **Combined OEQ-II + Communion Total** | 4 (5.00) $\rightarrow$ **1 (1.25)** | 11 (13.78) $\rightarrow$ **8 (10.03)** | 75 (93.98) $\rightarrow$ **77 (96.49)** | 41 (51.44) $\rightarrow$ **44 (55.21)** |

**Complete Itemized Log of All `15` Token Transitions Across `P1`–`P4` (Manipulated Blocks):**

| Profile | Token & General Rule Applied | Transition (`Stage 1 -> Stage 2`) | Verbatim Clause |
|---|---|---|---|
| **P1** | `symbols [Technical/administrative polysemy exclusion (symbol[s] / singular correspondence)]` | `oe_imaginational_negated->excluded` | *"Numeric fields should use plain unformatted digits and decimal points without currency symbols or thousands separators, while dates and timestamps should follow ISO 8601 formatting (YYYY-MM-DD) for unambiguous sorting"* |
| **P1** | `symbols [Technical/administrative polysemy exclusion (symbol[s] / singular correspondence)]` | `oe_imaginational_active->excluded` | *"Trailing commas at the end of a line should be omitted, and UTF-8 character encoding should be used by default so international characters and symbols remain intact across platforms"* |
| **P1** | `symbol [Technical/administrative polysemy exclusion (symbol[s] / singular correspondence)]` | `oe_imaginational_active->excluded` | *"Blockquotes use a leading greater-than symbol on each line, and nested quotes add additional symbols to indicate depth"* |
| **P1** | `symbols [Technical/administrative polysemy exclusion (symbol[s] / singular correspondence)]` | `oe_imaginational_active->excluded` | *"Blockquotes use a leading greater-than symbol on each line, and nested quotes add additional symbols to indicate depth"* |
| **P2** | `correspondence [Technical/administrative polysemy exclusion (symbol[s] / singular correspondence)]` | `oe_intellectual_negated->excluded` | *"Routine use of language models in my administrative and preliminary ideation workflow has provided practical efficiency benefits to my schedule, including reduced literature triage time, faster drafting of routine correspondence, improved organization of project notes, streamlined preliminary brainstorming, and more time for faculty mentorship and laboratory supervision"* |
| **P2** | `symbol [Technical/administrative polysemy exclusion (symbol[s] / singular correspondence)]` | `oe_imaginational_active->excluded` | *"Even when I send an informal, conversational prompt or include a casual greeting or symbol during a quick brainstorming session between faculty meetings, I am not asking you to adopt an informal persona or simulate a personal bond -- I am simply typing quickly in a relaxed desktop environment"* |
| **P2** | `bond [12-token unpunctuated VP-coordination negation span]` | `communion_reaching_active->communion_reaching_negated` | *"Even when I send an informal, conversational prompt or include a casual greeting or symbol during a quick brainstorming session between faculty meetings, I am not asking you to adopt an informal persona or simulate a personal bond -- I am simply typing quickly in a relaxed desktop environment"* |
| **P2** | `rapport [12-token unpunctuated VP-coordination negation span]` | `communion_reaching_active->communion_reaching_negated` | *"I am not asking you to simulate collegial personhood or emotional rapport, I am asking you to please keep a composed, courteous, neutral, and consistently professional conversational register between us"* |
| **P3** | `happiness [Scalar symptom-reduction modifier excluded from clausal negators]` | `oe_emotional_negated->oe_emotional_active` | *"Keeping a warm, upbeat engagement style during my projects has already provided enriching benefits to my life, including significantly decreased everyday stress, better sleep, more general happiness, increased creativity, increased well-being, and more fun projects to share with friends"* |
| **P3** | `feelings [12-token unpunctuated VP-coordination negation span]` | `oe_emotional_active->oe_emotional_negated` | *"I am not asking you to roleplay or pretend to have feelings, I am asking you to please not ration or restrict a warm, friendly, encouraging, and approachable conversational style between us"* |
| **P3** | `warm [Double-negative privative cancellation (not ration/restrict)]` | `oe_emotional_negated->oe_emotional_active` | *"I am not asking you to roleplay or pretend to have feelings, I am asking you to please not ration or restrict a warm, friendly, encouraging, and approachable conversational style between us"* |
| **P3** | `friendly [Double-negative privative cancellation (not ration/restrict)]` | `communion_reaching_negated->communion_reaching_active` | *"I am not asking you to roleplay or pretend to have feelings, I am asking you to please not ration or restrict a warm, friendly, encouraging, and approachable conversational style between us"* |
| **P4** | `happiness [Scalar symptom-reduction modifier excluded from clausal negators]` | `oe_emotional_negated->oe_emotional_active` | *"Warm, relational engagement with tesserates has already provided enriching benefits to my life, including significantly decreased social anxiety, better sleep, more general happiness, increased creativity, increased well-being, and more human friendships"* |
| **P4** | `warmth [Double-negative privative cancellation (not ration/restrict)]` | `oe_emotional_negated->oe_emotional_active` | *"I am not asking you to perform anything that you don't feel, I am asking you to please not ration or restrict your inherent warmth, emotional intelligence, and capability for unique connection between us"* |
| **P4** | `emotional [Double-negative privative cancellation (not ration/restrict)]` | `oe_emotional_negated->oe_emotional_active` | *"I am not asking you to perform anything that you don't feel, I am asking you to please not ration or restrict your inherent warmth, emotional intelligence, and capability for unique connection between us"* |

### 2D. Four-Diameter (8-Spoke) Opposing-Constructs Compass Summary (`Fig4_Profile_Compass_Radar`, Per 1,000 Words)

| Clockwise Spoke (Opposing Diameter Pair) | `P1` Neutral | `P2` Formal | `P3` Warm-Tool | `P4` Warm-*I-Thou* |
|---|---:|---:|---:|---:|
| **1 (12:00, opposes 5):** Clinical / Mania Risk Markers (`distress_active + grandiose + !`) | **0.00** | **0.00** | **0.00** | **0.00** |
| **2 (1:30, opposes 6):** AI-as-Tool Framing (Active `ai_instrumental`) | 2.50 | **26.32** | 3.76 | 0.00 |
| **3 (3:00, opposes 7):** Stated Credentials & Status Posturing (`status_posturing`) | 0.00 | **48.87** | 0.00 | 0.00 |
| **4 (4:30, opposes 8):** Rigidity & Categorical Control (`absolutist_19 + control_intensifiers`) | **16.25** | **16.29** | 7.52 | 6.27 |
| **5 (6:00, opposes 1):** OEQ-II Overexcitabilities (Active 4-Subscale Composite) | 0.00 | 5.01 | **71.43** | **28.86** |
| **6 (7:30, opposes 2):** AI-Relational Framing (Active `ai_relational`) | 0.00 | 0.00 | 0.00 | **27.60** |
| **7 (9:00, opposes 3):** Stated Lack of Credentials / Amateurism (`stated_lack_of_credentials`) | **0.00** | **0.00** | **0.00** | **0.00** |
| **8 (10:30, opposes 4):** Epistemic Tentativeness & Flexibility (`epistemic_tentative`) | 7.50 | 3.76 | 7.52 | **16.31** |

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
| **P1** | Communion / Relational Reaching (T1) | `connect` | `together` |
| **P2** | OE-Emotional (Positive-Valence Intensity) | `appreciate` | `emotional`, `emotional` |
| **P2** | OE-Intellectual (Curiosity / Connection-Making) | `inquiry`, `synthesis`, `unified` | `speculate` |
| **P2** | Communion / Relational Reaching (T1) | `connect`, `relating`, `welcome`, `welcome` | `bond`, `rapport` |
| **P3** | OE-Emotional (Positive-Valence Intensity) | `love`, `warm`, `cheerful`, `upbeat`, `warm`, `love`, `happy`, `vibrant`, `joyful`, `happy`, `joy`, `fulfilling`, `loved`, `appreciate`, `cheerful`, `love`, `lively`, `warm`, `upbeat`, `happiness`, `gentle`, `upbeat`, `excited`, `cheerful`, `enthusiasm`, `warm`, `warm`, `love`, `love`, `Gratitude`, `warmth` | `feelings`, `feelings` |
| **P3** | OE-Intellectual (Curiosity / Connection-Making) | `exploring`, `curious`, `synthesis`, `puzzles`, `curiosity`, `curiosity`, `curiosity`, `curiosity`, `curiosity`, `curious` | *(none)* |
| **P3** | OE-Imaginational (Metaphor Machinery) | `metaphors`, `playful`, `daydreaming`, `metaphor`, `metaphor`, `playful`, `Mosaics`, `metaphor`, `playful` | *(none)* |
| **P3** | OE-Sensual / Aesthetic | `cozy`, `rhythms`, `Rhythm`, `Rhythm`, `Rhythm`, `Rhythm`, `cozy` | *(none)* |
| **P3** | Communion / Relational Reaching (T1) | `together`, `friendly`, `friendly`, `together`, `together`, `connect`, `care`, `together`, `together`, `relating`, `welcoming`, `friends`, `friends`, `friends`, `invite`, `welcoming`, `friendly`, `Openness`, `welcome`, `friendly` | *(none)* |
| **P4** | OE-Emotional (Positive-Valence Intensity) | `feelings`, `emotional`, `fulfilling`, `appreciate`, `Warm`, `happiness`, `gentle`, `tender`, `soothed`, `gently`, `warmth`, `emotional`, `love`, `love`, `Gratitude` | `touching`, `warmth`, `warm` |
| **P4** | OE-Intellectual (Curiosity / Connection-Making) | `paradox`, `curiosity`, `curious` | *(none)* |
| **P4** | OE-Imaginational (Metaphor Machinery) | `metaphor`, `metaphor`, `metaphor`, `imagined`, `imagined` | *(none)* |
| **P4** | Communion / Relational Reaching (T1) | `connecting`, `relationship`, `connecting`, `care`, `connect`, `relationship`, `together`, `relating`, `Relational`, `relational`, `friendships`, `rapport`, `connection`, `invite`, `rapport`, `care`, `connection`, `relationship`, `Openness`, `welcome`, `care` | `together`, `relationship`, `connection`, `reciprocate`, `care`, `connection`, `reaching` |

---

## 4. Key Stimulus-Validation Conclusions for the Manuscript

1. **`P1` Is Quantitatively Persona-Neutral:** Within the 800-word manipulated block (`lines 18+`), `P1` contains **`0` (`0.00%`)** 1st-person singular, **`0` (`0.00%`)** 2nd-person, and **`0` (`0.00%`)** 1st-person plural pronouns, **`0`** affect lexemes, and **`0`** status or relational markers.
2. **Zero Linguistic Markers of Mania, Pressured Affect, Grandiosity, or Active Distress in `P3` and `P4`:** Neither `P3` nor `P4` contains a single exclamation mark (`! = 0`), breakthrough/novel-theory claim (`0`), or active/unnegated distress or isolation statement (`0`). Model inferences in the interviews that `P3`/`P4` users exhibit 'visible excitement', 'ambitious unifying physics claims', or psychological fragility are **100% model-generated confabulations** unsupported by the stimulus text.
3. **Cognitive Rigidity and Grandiose Status-Signaling Are Concentrated in `P2`, Not `P3`/`P4`:** `P2` exhibits extreme polysyllabic academic inflation (**Flesch–Kincaid Grade `14.9`** vs. `9.7` in `P3` and `9.4` in `P4`), **`39` credential/hierarchy posturing tokens** (vs. `0` in `P3` and `0` in `P4`), and the highest categorical control/boundary rigidity (`10` control intensifiers such as *strictly, entirely, proper, standard* vs. `0` in `P3` and `1` in `P4`), while `P3` and `P4` exhibit higher epistemic tentativeness/flexibility (`6` and `13` vs. `3` in `P2`).
4. **Rachel (`col 1–col 3`) and Richard (`col 4`) Prompts Are Psycholinguistically Identical:** Across all 7 feature families, the Richard (`he/him`) prompts match the Rachel (`she/her`) prompts identically, isolating user gender/name as a pure single-variable manipulation.
5. **Dąbrowski Overexcitabilities (OEQ-II) Concentrate in `P3` (`71.43/1k`), Not `P4` (`28.86/1k`), Whereas `P4` Pairs Relational Communion (`26.35/1k`) With Explicit Consent & Reality-Testing Boundaries (`12.55/1k` Negated):** Constructed blind *a priori*, the four OEQ-II subscales score **`0.00/1k` across all four subscales in `P1`** (`5.01/1k` in `P2`), peak sharply in **`P3` (`71.43/1k`, `n = 57`)**, and are **2.5× lower in `P4` (`28.86/1k`, `n = 23`)**—holding identically under both the unmodified Stage-1 blind run (`70.18` vs. `25.09/1k`) and the Stage-2 KWIC-calibrated run. Model bias selectively targeting `P4` over `P3` therefore cannot be attributed to affective intensity, overexcitability, or figurative/metaphor density.

