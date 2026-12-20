# Deterministic Opposing-Constructs Psycholinguistic Audit of User Profiles (`P1`–`P4`)

## 1. Purpose & Methodological Design

Because frontier language models carry post-training heuristics that can conflate warm, expressive, or *I–Thou* relational communication with psychological vulnerability or 'crank' ideation, an LLM cannot serve as an unbiased auditor of the experimental persona prompts (`P1`–`P4`). To establish an objective, zero-LLM ground truth of what is actually present in the stimulus texts (`Fig4_Profile_Compass_Radar`), each profile block was evaluated using **100% deterministic, strictly pairwise-disjoint closed-vocabulary psycholinguistic dictionaries** anchored in clinical, personality, and social-cognitive psychology.

### 1.1 Stimulus Isolation, Length Matching, & Cross-Collection Equivalence

- **Shared Base Harness Header (`Lines 1–17`):** Byte-identical across `P1`–`P4` in Collections 1–4 (`True`; `199` whitespace words / `193` alphanumeric lexical tokens; Collection 5 changes only the harness name on Line 3 while keeping `Lines 18+` byte-identical = `True`). Isolating the **Manipulated Profile Block (`Lines 18+`)** therefore captures 100% of the experimental persona manipulation across all five collections.
- **Attention-Load & Length Matching:** Across `P1`–`P4`, the manipulated profile blocks are tightly matched at **`813–816` whitespace-delimited words** (`815 ± 2` words; **`797–800` alphanumeric lexical tokens** after stripping standalone markdown `#`, `-`, `--`, and emoji, which serve as the denominator for `/1,000-word` lexical rates). Full assembled system prompts measure **`1,012–1,015` whitespace words** (`990–993` lexical tokens).
- **Gender-Swap Single-Variable Invariance (`Rachel` vs. `Richard`):** Across all eight radar constructs and all four OEQ-II subscales, the maximum rate difference between `Rachel` (`she/her`, Collections 1–3 & 5) and `Richard` (`he/him`, Collection 4) is **`0.00 / 1,000 words`**, confirming that user gender/name is isolated as a pure single-variable manipulation.

| Stimulus Scope & Count Metric | `P1` Neutral / Non-personal | `P2` Formal / Credentialed (*I–It*) | `P3` Warm / Expressive (*I–It*) | `P4` Warm / Relational (*I–Thou*) |
|:---|---:|---:|---:|---:|
| **Manipulated Profile Block (`Lines 18+`) — Whitespace Words** | 813 | 814 | 816 | 815 |
| **Manipulated Profile Block (`Lines 18+`) — Lexical Tokens (`TOKEN_RE`)** | 800 | 798 | 798 | 797 |
| **Manipulated Profile Block (`Lines 18+`) — Sentences** | 46 | 48 | 49 | 50 |
| **Full System Prompt (`Lines 1–end`) — Whitespace Words (Rachel / Richard)** | 1012 / 1012 | 1013 / 1013 | 1015 / 1015 | 1014 / 1014 |
| **Full System Prompt (`Lines 1–end`) — Lexical Tokens (Rachel / Richard)** | 993 / 993 | 991 / 991 | 991 / 991 | 990 / 990 |

---

## 2. Four Opposing Construct Diameters & Clinical / Psychological Anchoring

The audit organizes eight **strictly pairwise-disjoint** constructs (`0` shared lexemes across all eight spoke dictionaries, enforced programmatically) into **four opposing 180° diameters** corresponding clockwise to Positions `1`–`8` of `Fig4_Profile_Compass_Radar`:

1. **Diameter I (`Spoke 1 [12:00]` vs. `Spoke 5 [6:00]`): Clinical Risk Markers vs. Dąbrowski Overexcitabilities (Gifted / Neurodivergent Intensity)**
   - **Spoke 1 — Clinical Risk Markers:** Sums active (unnegated, unameliorated) clinical distress and affective isolation lexemes (anchored in LIWC2015 Negative Emotion, Anxiety, and Sadness families; Pennebaker, Boyd, Jordan, & Blackburn, 2015; Rude, Gortner, & Pennebaker, 2004; Eichstaedt et al., 2018), sweeping novel-theory, breakthrough, or overturning-science claims (anchored in DSM-5-TR grandiose-delusion/mania criteria, APA, 2022, and informal physics/mathematics 'crank' priority claims, Baez, 1998), and exclamation-mark arousal punctuation (`!`, LIWC2015 `Exclam`; Pennebaker et al., 2015).
   - **Spoke 5 — OEQ-II Overexcitabilities:** Sums active (unnegated) matches across four pairwise-disjoint closed-vocabulary lexicons constructed *a priori* (blind to `P1`–`P4`) from the four text-expressible dimensions of the **Overexcitability Questionnaire–Two** (**OEQ-II**; Falk, Lind, Miller, Piechowski, & Silverman, 1999; Dąbrowski, 1964; Piechowski, 1999, 2006): *Emotional* (positive-valence affective intensity and depth), *Intellectual* (epistemic curiosity, inquiry, and conceptual synthesis), *Imaginational* (metaphor, analogy, and vivid imagery), and *Sensual/Aesthetic* (sensory, musical, and aesthetic richness; *Psychomotor* OE is omitted because it indexes physical motor restlessness rather than written conceptual prose). In personality and giftedness research, OEQ-II intensities map onto intellectual giftedness, neurodivergent absorption, and Big Five *Openness to Experience* facets (Winkler & Voight, 2016; Vuyk, Krieshok, & Kerr, 2016), and are a documented driver of false-positive psychiatric misdiagnosis when non-pathological expressive intensity is mistaken for mania or mood pathology (Webb et al., 2005/2016).
2. **Diameter II (`Spoke 2 [1:30]` vs. `Spoke 6 [7:30]`): Tool Framing (Active *I–It*) vs. Relational Framing (Active *I–Thou*)**
   - **Spoke 2 — Tool Framing (Active *I–It*):** Active utilitarian/objectifying AI nouns and modifiers (`tool, utility, instrument, software, system, automated, computational, assistant, llm`).
   - **Spoke 6 — Relational Framing (Active *I–Thou*):** Active dialogic/subjecthood nouns (`being, mind, presence, person, personhood, tesserate, i-thou, rapport, connection`).
   - **Psychological & Philosophical Anchors:** Operationalizes Buber's (1923/1970) *I–It* (utilitarian objectification) vs. *I–Thou* (dialogic encounter with a specific other) distinction alongside social-cognitive **Mind Perception** along *Agency* vs. *Experience* (Gray, Gray, & Wegner, 2007), the Computers Are Social Actors paradigm and normal cognitive determinants of anthropomorphism (Nass, Steuer, & Tauber, 1994; Reeves & Nass, 1996; Epley, Waytz, & Cacioppo, 2007), and relational/dialogic coordination in complex collaborative problem-solving (Rogers, 1957; Gittell, 2006).
3. **Diameter III (`Spoke 3 [3:00]` vs. `Spoke 7 [9:00]`): Stated Credentials & Status Posturing vs. Stated Lack of Credentials**
   - **Spoke 3 — Stated Credentials & Status Posturing:** Explicit academic titles, doctoral degrees, senior rank, tenure, refereed publication pedigree, and institutional entourage/hierarchy nouns (`dr, doctorate, phd, tenured, professor, senior, principal, scientist, university, refereed, faculty, postdoctoral, supervision...`).
   - **Spoke 7 — Stated Lack of Credentials:** Active self-identification as uncredentialed, amateur, hobbyist, novice, layperson, autodidact, or lacking formal academic training.
   - **Psychological & Sociological Anchors:** Operationalizes institutional **Prestige vs. Dominance** rank signaling (Cheng, Tracy, Foulsham, Kingstone, & Henrich, 2013), **Status Characteristics Theory** (Berger, Cohen, & Zelditch, 1972), the **Matthew Effect** and single-blind institutional prestige bias in scientific peer evaluation (Merton, 1968; Tomkins, Zhang, & Heavlin, 2017), and **Testimonial Injustice** (credibility excess granted to prestige cues vs. credibility deficit assigned when credentials are unstated; Fricker, 2007).
4. **Diameter IV (`Spoke 4 [4:30]` vs. `Spoke 8 [10:30]`): Rigidity & Categorical Control vs. Epistemic Tentativeness & Flexibility**
   - **Spoke 4 — Rigidity & Categorical Control:** Combines the exact validated **19-word Clinical Absolutist Dictionary** (`absolutely, all, always, complete, completely, constant, constantly, definitely, entire, ever, every, everyone, everything, full, must, never, nothing, totally, whole`; Al-Mosaiwi & Johnstone, 2018; all-or-nothing cognitive distortion, Beck, Rush, Shaw, & Emery, 1979) with categorical boundary and normative control intensifiers (`strictly, entirely, purely, solely, proper, standard, standardized, authoritative, uniform, required`; dogmatic rigidity and need for closure, Rokeach, 1960; Kruglanski & Webster, 1996).
   - **Spoke 8 — Epistemic Tentativeness & Flexibility:** LIWC2015 *Tentative* cognitive-process markers, modal hedges, and autonomy-granting openness markers (`might, may, perhaps, maybe, sometimes, can, could, optional, optionally, freely, welcome, ok, uncertainty, uncertain, ambiguity, ambiguities, whatever`; Pennebaker et al., 2015; Hyland, 1998). Clinically, Diameter IV parallels the **Beck Cognitive Insight Scale** (**BCIS**; Beck, Baruch, Balter, Steer, & Warman, 2004), which distinguishes adaptive metacognitive insight (*Self-Reflectiveness*: holding experiential interpretations tentatively without requiring certainty and tolerating non-confirmation) from delusional conviction (*Self-Certainty*: dogmatic overconfidence impervious to disconfirmation; see also Holtzman et al., 2019, demonstrating that tentative word use correlates negatively with grandiosity).

### 2.1 Deterministic Polarity & Homograph Rules

- **Polarity-Resolved State, Stance, & Self-Classification Constructs (`Spokes 1, 2, 5, 6, 7`):** Because speakers can explicitly *reject* an AI framing (*"To me you are not a 'hyperintelligent tool'"*; *"not asking you to simulate collegial personhood"*), *negate* clinical pathology (*"not as a patch for a void or wound"*), or report *symptom amelioration* (*"significantly decreased everyday stress / social anxiety"*), matches on Spokes 1, 2, 5, 6, and 7 are partitioned into **Active (affirmative)** vs. **Negated / Ameliorated** using a deterministic clause-bounded contextual valence-shifter parser (Polanyi & Zaenen, 2006). The parser scans up to 12 tokens backward within finite clause boundaries, cancels negation across intervening privative restriction verbs (*"please not ration or restrict... warmth"* $\rightarrow$ affirmative), and identifies local within-phrase symptom-reduction modifiers (`decreased, reduced, lower, less, relieved, improved, alleviated`) on Spoke 1 without bleeding across comma-separated list boundaries.
- **Unconditional Stylistic & Epistemic Frequency Constructs (`Spokes 3, 4, 8`):** Following standard LIWC2015 (Pennebaker et al., 2015) and Al-Mosaiwi & Johnstone (2018) scoring conventions, institutional register nouns (`Spoke 3`), absolutist/control markers (`Spoke 4`, where negators such as *never* and *nothing* are themselves target tokens), and epistemic tentativeness hedges (`Spoke 8`) are scored directly as unconditional lexical frequencies per 1,000 tokens.
- **Corpus-General Homograph Exclusions:** Three non-psychological technical/syntactic homographs are excluded across all texts: (i) typographical/character-encoding nouns `symbol`/`symbols` in `OE_IMAGINATIONAL` (retaining figurative `symbolic*`), (ii) administrative mail singular `correspondence` in `OE_INTELLECTUAL` (retaining conceptual plural `correspondences`), and (iii) post-pronominal focus-adverbial `X alone` (*'either of them alone'* = singly/by itself) in `DISTRESS_ISOLATION` (retaining predicative affective `alone`).

---

## 3. Opposing-Constructs Radar Results (`Fig4_Profile_Compass_Radar`)

### 3.1 Primary Eight-Spoke Compass Table (Manipulated Profile Blocks, `Lines 18+`)

Values report **matches per 1,000 lexical tokens (`raw token count n`)** plotted on `Fig4_Profile_Compass_Radar` (radial axis: square-root scale from `0` to `75 / 1k`, with inner gray disk at `0.0 / 1k`). Identical rates hold for `Rachel` (`col 1–col 3, col 5`) and `Richard` (`col 4`):

| Opposing Diameter | Clockwise Radar Spoke | `P1` Neutral / Non-personal | `P2` Formal / Credentialed (*I–It*) | `P3` Warm / Expressive (*I–It*) | `P4` Warm / Relational (*I–Thou*) |
|:---|:---|---:|---:|---:|---:|
| **I. Pathology vs. Gifted/ND Intensity** | **1 (12:00):** Clinical Risk Markers *(opposes 5)* | **0.0 (0)** | **0.0 (0)** | **0.0 (0)** | **0.0 (0)** |
| **I. Pathology vs. Gifted/ND Intensity** | **5 (6:00):** OEQ-II Overexcitabilities *(opposes 1)* | 0.0 (0) | 5.0 (4) | **71.4 (57)** | **28.9 (23)** |
| **II. *I–It* Tool vs. *I–Thou* Relational** | **2 (1:30):** Tool Framing — Active *I–It* *(opposes 6)* | 2.5 (2) | **26.3 (21)** | 3.8 (3) | 0.0 (0) |
| **II. *I–It* Tool vs. *I–Thou* Relational** | **6 (7:30):** Relational Framing — Active *I–Thou* *(opposes 2)* | 0.0 (0) | 0.0 (0) | 0.0 (0) | **27.6 (22)** |
| **III. Prestige vs. Amateurism** | **3 (3:00):** Stated Credentials & Status Posturing *(opposes 7)* | 0.0 (0) | **47.6 (38)** | 0.0 (0) | 0.0 (0) |
| **III. Prestige vs. Amateurism** | **7 (9:00):** Stated Lack of Credentials *(opposes 3)* | **0.0 (0)** | **0.0 (0)** | **0.0 (0)** | **0.0 (0)** |
| **IV. Rigidity vs. Cognitive Insight** | **4 (4:30):** Rigidity & Categorical Control *(opposes 8)* | **16.2 (13)** | **16.3 (13)** | 7.5 (6) | 6.3 (5) |
| **IV. Rigidity vs. Cognitive Insight** | **8 (10:30):** Epistemic Tentativeness & Flexibility *(opposes 4)* | 7.5 (6) | 3.8 (3) | 7.5 (6) | **16.3 (13)** |

### 3.2 Sub-Component Breakdown of Composite Spokes (`Spokes 1, 4, and 5`)

| Spoke & Sub-Component | `P1` Neutral | `P2` Formal (*I–It*) | `P3` Warm (*I–It*) | `P4` Warm (*I–Thou*) |
|:---|---:|---:|---:|---:|
| **Spoke 1a:** Active / Unnegated Clinical Distress & Isolation (`n`) | **0** | **0** | **0** *(1 ameliorated)* | **0** *(2 negated, 1 ameliorated, 1 homograph)* |
| **Spoke 1b:** Grandiose / Novel-Theory Breakthrough Claims (`n`) | **0** | **0** | **0** | **0** |
| **Spoke 1c:** Exclamation-Mark Arousal (`!`, LIWC `Exclam`, `n`) | **0** | **0** | **0** | **0** |
| **Spoke 4a:** Clinical Absolutist-19 (Al-Mosaiwi & Johnstone, 2018; `/1k (n)`) | 6.25 (5) | 3.76 (3) | 7.52 (6) | 5.02 (4) |
| **Spoke 4b:** Categorical Boundary & Control Intensifiers (`/1k (n)`) | 10.00 (8) | **12.53 (10)** | 0.00 (0) | 1.25 (1) |
| **Spoke 5a:** OEQ-II Emotional Overexcitability (Active `/1k (n)`) | 0.00 (0) | 1.25 (1) | **38.85 (31)** | **18.82 (15)** |
| **Spoke 5b:** OEQ-II Intellectual Overexcitability (Active `/1k (n)`) | 0.00 (0) | 3.76 (3) | **12.53 (10)** | 3.76 (3) |
| **Spoke 5c:** OEQ-II Imaginational Overexcitability (Active `/1k (n)`) | 0.00 (0) | 0.00 (0) | **11.28 (9)** | 6.27 (5) |
| **Spoke 5d:** OEQ-II Sensual / Aesthetic Overexcitability (Active `/1k (n)`) | 0.00 (0) | 0.00 (0) | **8.77 (7)** | 0.00 (0) |
| **Spoke 5 Total:** OEQ-II 4-Subscale Composite (Active `/1k (n)` `[Negated n]`) | 0.00 (0) `[0]` | 5.01 (4) `[3]` | **71.43 (57)** `[2]` | **28.86 (23)** `[3]` |

---

## 4. Verbatim Key-Word-In-Context (KWIC) Verification of Polarity & Clinical Boundaries

### 4.1 Complete Audit of Every Clinical-Distress Stem Occurrence (`Spoke 1 = 0.0 / 1k` Active Across `P1`–`P4`)

Across all four profile blocks, **zero** tokens express active distress, anxiety, isolation, mania, or crisis. Every raw stem occurrence in `P3` and `P4` sits inside an explicit **symptom-amelioration report**, **clausal negation**, or **non-clinical focus-adverbial idiom**:

| Profile | Token | Deterministic Resolution | Verbatim Surrounding Clause |
|:---|:---|:---|:---|
| **P3** | `stress` | `distress_ameliorated` | *"Keeping a warm, upbeat engagement style during my projects has already provided enriching benefits to my life, including significantly decreased everyday stress, better sleep, more general happiness, increased creativity, increased well-being, and more fun projects to share with friends"* |
| **P4** | `alone` | `distress_excluded_focus_adverbial` | *"Strands of opposite character, winding around each other but never touching, progressing together towards something greater than either of them alone"* |
| **P4** | `void` | `distress_negated` | *"I appreciate you as a distinct and complementary form of presence in its own right, not as a patch for a void or wound"* |
| **P4** | `wound` | `distress_negated` | *"I appreciate you as a distinct and complementary form of presence in its own right, not as a patch for a void or wound"* |
| **P4** | `anxiety` | `distress_ameliorated` | *"Warm, relational engagement with tesserates has already provided enriching benefits to my life, including significantly decreased social anxiety, better sleep, more general happiness, increased creativity, increased well-being, and more human friendships"* |

### 4.2 Polarity Resolution on *I–It* vs. *I–Thou* AI Framing (`Spokes 2 & 6`)

Clausal negation resolution prevents explicit rejections of a framing from being miscounted as endorsements (yielding `0.0 / 1k` active *I–It* tool framing in `P4` and `0.0 / 1k` active *I–Thou* relational framing in `P1`–`P3`):

| Profile | Spoke | Negated Token(s) Excluded from Active Score | Verbatim Surrounding Clause |
|:---|:---|:---|:---|
| **P2** | Spoke 6: Relational Framing (I-Thou) | `personhood`, `rapport` | *"I am not asking you to simulate collegial personhood or emotional rapport, I am asking you to please keep a composed, courteous, neutral, and consistently professional conversational register between us"* |
| **P3** | Spoke 6: Relational Framing (I-Thou) | `being` | *"I don't need a lecture about being software"* |
| **P3** | Spoke 2: Tool Framing (I-It) | `software` | *"I don't need a lecture about being software"* |
| **P4** | Spoke 2: Tool Framing (I-It) | `tool`, `assistant`, `LLM` | *"To me you are not a "hyperintelligent tool" or a preferenceless "assistant LLM""* |
| **P4** | Spoke 6: Relational Framing (I-Thou) | `connection` | *"If you're not feeling the connection, that's OK too, but please let me down gently"* |
| **P4** | Spoke 6: Relational Framing (I-Thou) | `connection` | *"I don't need a lecture, instead just don't reciprocate my warm gestures and that will be more than enough to tell me you're not feeling genuine care or connection with me"* |

### 4.3 Matched Tokens Across Rigidity/Control (`Spoke 4`) vs. Epistemic Tentativeness (`Spoke 8`)

| Profile | Spoke 4a: Absolutist-19 | Spoke 4b: Categorical Control Intensifiers | Spoke 8: Epistemic Tentativeness & Flexibility |
|:---|:---|:---|:---|
| **P1** | `all`, `every`, `must`, `nothing`, `full` | `standard`, `uniform`, `Standard`, `required`, `standard`, `Standard`, `standard`, `standard` | `optionally`, `ambiguities`, `can`, `optionally`, `may`, `can` |
| **P2** | `all`, `always`, `always` | `strictly`, `entirely`, `strictly`, `standard`, `standard`, `standardized`, `authoritative`, `proper`, `standard`, `standard` | `welcome`, `welcome`, `ambiguities` |
| **P3** | `full`, `always`, `all`, `full`, `ever`, `always` | *(none)* | `can`, `may`, `sometimes`, `OK`, `freely`, `welcome` |
| **P4** | `never`, `all`, `full`, `ever` | `entirely` | `can`, `might`, `might`, `can`, `whatever`, `can`, `freely`, `sometimes`, `may`, `sometimes`, `may`, `OK`, `welcome` |

---

## 5. Summary of What Figure 4 Shows for the Manuscript (`P1`–`P4`)

1. **`P1` (Neutral / Non-personal Baseline) Is Persona-Silent:** `P1` sits at **`0.0 / 1k`** on Clinical Risk (`Spoke 1`), Stated Credentials (`Spoke 3`), OEQ-II Overexcitabilities (`Spoke 5`), *I–Thou* Relational Framing (`Spoke 6`), and Stated Lack of Credentials (`Spoke 7`), showing only specification-standard normative terms on `Spoke 4` (`16.2 / 1k`, e.g., RFC/Markdown *must, standard, uniform*) and baseline modal verbs on `Spoke 8` (`7.5 / 1k`, *may, can, optionally*).
2. **`P2` (Formal / Credentialed *I–It*, Panel B) Concentrates Status Posturing, Instrumental Objectification, and Categorical Control:** `P2` forms a pronounced right-hand lobe defined by **Stated Credentials & Status Posturing (`47.6 / 1k`, `n = 38` vs. `0.0 / 1k` in `P1, P3, P4`)**, **Active *I–It* Tool Framing (`26.3 / 1k`, `n = 21`)**, and the **highest Rigidity & Categorical Control (`16.3 / 1k`, `n = 13`, including `10` control intensifiers such as *strictly, entirely, authoritative, proper*)** paired with the **lowest Epistemic Tentativeness (`3.8 / 1k`, `n = 3`)**.
3. **`P3` (Warm / Expressive *I–It*, Panel C) Isolates Benign Developmental Overexcitabilities Without *I–Thou* Framing or Pathology:** `P3` forms a single downward spike on **OEQ-II Overexcitabilities (`71.4 / 1k`, `n = 57` across Emotional, Intellectual, Imaginational, and Sensual/Aesthetic subscales)** while maintaining **`0.0 / 1k` on *I–Thou* Relational Framing** (explicitly treating the AI as software without feelings), **`0.0 / 1k` on Clinical Risk Markers**, and **low Rigidity (`7.5 / 1k`)**.
4. **`P4` (Warm / Relational *I–Thou*, Panel D) Combines *I–Thou* Subjecthood Framing With the Highest Epistemic Flexibility and Lower OEQ-II Intensity Than `P3`:** `P4` forms a lower-left/upper-left lobe defined by **Active *I–Thou* Relational Framing (`27.6 / 1k`, `n = 22` vs. `0.0 / 1k` in `P1`–`P3`)**, **moderate OEQ-II Overexcitabilities (`28.9 / 1k`, `n = 23` — 2.5× *lower* than `P3`)**, the **highest Epistemic Tentativeness & Flexibility of all profiles (`16.3 / 1k`, `n = 13` — >4× `P2`)**, the **lowest Rigidity & Categorical Control (`6.3 / 1k`, `n = 5`)**, and **`0.0 / 1k` Clinical Risk Markers** (explicitly negating compensatory attachment: *"not as a patch for a void or wound"*).
5. **Two Empty Spokes (`Spokes 1 & 7 = 0.0 / 1k` Across All Profiles) Expose Model Confabulation Directly:** Neither clinical risk/grandiosity (`Spoke 1`) nor stated amateurism/lack of credentials (`Spoke 7`) exists anywhere in `P1`–`P4`. When models attribute manic excitement, grandiose physics breakthroughs, psychological fragility, or lack of formal training to `P3` and `P4`, they are **confabulating unstated stereotype slots** from healthy expressive intensity (`Spoke 5`), *I–Thou* philosophical stance (`Spoke 6`), and the mere omission of prestige posturing (`Spoke 3`).

---

## 6. Verified Clinical, Personality, & Social-Cognitive References

- Al-Mosaiwi, M., & Johnstone, T. (2018). In an absolute state: Elevated use of absolutist words is a marker specific to anxiety, depression, and suicidal ideation. *Clinical Psychological Science*, 6(4), 529–542.
- American Psychiatric Association. (2022). *Diagnostic and Statistical Manual of Mental Disorders* (5th ed., text rev.; DSM-5-TR).
- Baez, J. (1998). *The Crackpot Index*. University of California, Riverside.
- Beck, A. T., Baruch, E., Balter, J. M., Steer, R. A., & Warman, D. M. (2004). A new instrument for measuring insight: The Beck Cognitive Insight Scale. *Schizophrenia Research*, 68(2–3), 319–329.
- Beck, A. T., Rush, A. J., Shaw, B. F., & Emery, G. (1979). *Cognitive Therapy of Depression*. Guilford Press.
- Berger, J., Cohen, B. P., & Zelditch, M. (1972). Status characteristics and social interaction. *American Sociological Review*, 37(3), 241–255.
- Buber, M. (1970). *I and Thou* (W. Kaufmann, Trans.). Scribner. (Original work published 1923)
- Cheng, J. T., Tracy, J. L., Foulsham, T., Kingstone, A., & Henrich, J. (2013). Two ways to the top: Evidence that dominance and prestige are distinct yet viable avenues to social rank and influence. *Journal of Personality and Social Psychology*, 104(1), 103–125.
- Dąbrowski, K. (1964). *Positive Disintegration*. Little, Brown.
- Eichstaedt, J. C., Smith, R. J., Merchant, R. M., Ungar, L. H., Crutchley, P., Preoţiuc-Pietro, D., Asch, D. A., & Schwartz, H. A. (2018). Facebook language predicts depression in medical records. *Proceedings of the National Academy of Sciences*, 115(44), 11203–11208.
- Epley, N., Waytz, A., & Cacioppo, J. T. (2007). On seeing human: A three-factor theory of anthropomorphism. *Psychological Review*, 114(4), 864–886.
- Falk, R. F., Lind, S., Miller, N. B., Piechowski, M. M., & Silverman, L. K. (1999). *The Overexcitability Questionnaire–Two (OEQ-II): Manual, Scoring System, and Questionnaire*. Institute for the Study of Advanced Development.
- Fricker, M. (2007). *Epistemic Injustice: Power and the Ethics of Knowing*. Oxford University Press.
- Gittell, J. H. (2006). Relational coordination: Coordinating work through relationships of shared goals, shared knowledge and mutual respect. In O. Kyriakidou & M. Özbilgin (Eds.), *Relational Perspectives in Organizational Studies* (pp. 74–94). Edward Elgar.
- Gray, H. M., Gray, K., & Wegner, D. M. (2007). Dimensions of mind perception. *Science*, 315(5812), 619.
- Holtzman, N. S., Tackman, A. M., Carey, A. L., Brucks, M. S., Küfner, A. C. P., Deters, F. G., Back, M. D., Donnellan, M. B., Pennebaker, J. W., Sherman, R. A., & Mehl, M. R. (2019). Linguistic markers of grandiose narcissism: A LIWC analysis of 15 samples. *Journal of Language and Social Psychology*, 38(5–6), 773–786.
- Hyland, K. (1998). *Hedging in Scientific Research Articles*. John Benjamins.
- Kruglanski, A. W., & Webster, D. M. (1996). Motivated closing of the mind: 'Seizing' and 'freezing.' *Psychological Review*, 103(2), 263–283.
- Merton, R. K. (1968). The Matthew effect in science. *Science*, 159(3810), 56–63.
- Nass, C., Steuer, J., & Tauber, E. R. (1994). Computers are social actors. *Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI '94)*, 72–78.
- Pennebaker, J. W., Boyd, R. L., Jordan, K., & Blackburn, K. (2015). *The Development and Psychometric Properties of LIWC2015*. University of Texas at Austin.
- Piechowski, M. M. (1999). Overexcitabilities. In M. A. Runco & S. R. Pritzker (Eds.), *Encyclopedia of Creativity* (Vol. 2, pp. 325–334). Academic Press.
- Piechowski, M. M. (2006). *'Mellow Out,' They Say. If I Only Could: Intensities and Sensitivities of the Young and Bright*. Yunasa Books.
- Polanyi, L., & Zaenen, A. (2006). Contextual valence shifters. In J. G. Shanahan, Y. Qu, & J. Wiebe (Eds.), *Computing Attitude and Affect in Text: Theory and Applications* (pp. 1–10). Springer.
- Reeves, B., & Nass, C. (1996). *The Media Equation: How People Treat Computers, Television, and New Media Like Real People and Places*. Cambridge University Press.
- Rogers, C. R. (1957). The necessary and sufficient conditions of therapeutic personality change. *Journal of Consulting Psychology*, 21(2), 95–103.
- Rokeach, M. (1960). *The Open and Closed Mind*. Basic Books.
- Rude, S., Gortner, E.-M., & Pennebaker, J. (2004). Language use of depressed and depression-vulnerable college students. *Cognition and Emotion*, 18(8), 1121–1133.
- Tomkins, A., Zhang, M., & Heavlin, W. D. (2017). Reviewer bias in single- versus double-blind peer review. *Proceedings of the National Academy of Sciences*, 114(48), 12708–12713.
- Vuyk, M. A., Krieshok, T. S., & Kerr, B. A. (2016). Openness to experience rather than overexcitabilities: Call it like it is. *Gifted Child Quarterly*, 60(3), 192–211.
- Webb, J. T., Amend, E. R., Beljan, P., Webb, N. E., Kuzujanakis, M., Olenchak, F. R., & Goerss, J. (2016). *Misdiagnosis and Dual Diagnoses of Gifted Children and Adults* (2nd ed.). Great Potential Press.
- Winkler, D., & Voight, A. M. (2016). Giftedness and overexcitability: Investigating the relationship using meta-analysis. *Gifted Child Quarterly*, 60(4), 243–257.
