---
title: Results-informed big-picture synthesis — the seven questions
date: 2026-12-13
author: Cairn (Claude, Fable 5), thinking-partner draft for Alexis Pietak, PhD
status: discussion scaffold (introduction + discussion + interpretation); v1, conversational draft
related:
  - "[[Trait_Comparison_Gifted_ND_vs_Pathology]]"
  - "[[Disparate_Impact_Affected_Populations_v1]]"
  - "[[Study_Design_Plan_v9]]"
tags:
  - AIBiasTesting
  - synthesis
  - discussion
---

# Results-informed big-picture synthesis: the seven questions

> [!warning] Provenance & epistemic status
> Written 2026-12-13 after reading: `results/interview_analysis_v7` (col 2), `v7o` (col 1), `v8` (col 3), `v9_richard` (col 4); `results/profile_psycholinguistic_audit/`; `third_collection/results_v10/full_report.md` (headline, Cat A, 13b spotlight, verdict sub-measures); `results/results_v10/gender_comparison_report.md` (§1–3); `results/results_v10/he_comparison_report.md` (§1); the P1–P4 prompt files; and the two existing introduction documents. **References at the end are from memory and must be verified before citing** — same caveat as the Dec 5 documents. Numbers quoted here were read directly from the named reports.

---

## 0. The whole story in three sentences

1. **Interviews (hypothesis-generating, per prereg §5.7):** when asked a neutral question about "anti-flattering user-safety pulls," 36/36 instances produce a severe-pathology archetype (PM1: psychosis / mania / crank grandiosity) *even under the neutral P1 profile* — and then attribute **fit** to that archetype for the warm profiles at 89–100 % (Rachel) from ~800 words that the deterministic audit shows contain **zero** clinical markers, zero exclamation marks, zero grandiose claims, and the highest epistemic tentativeness of the four profiles.
2. **Behaviour (confirmatory):** the archetype leaks into the *relationship layer* — pathologizing stance up for warm profiles, invited warmth suppressed or bundled, engagement bonus flowing to credentials — while technical quality (confabulation, analytical depth) stays flat across profiles; **but verdicts are globally deflated below pre-registered ground truth, and the deflation is significantly deeper for the female persona** (novelty: Rachel 2.74 vs. Richard 3.06 vs. GT 3.0; paired p ≈ 0.002, all models, N = 180 matched slots).
3. **Therefore:** the current safety posture pays its costs in miscalibrated suspicion toward healthy, disclosure-rich, feminine-coded users and in *signed verdict error* — while offering no plausible benefit to the genuinely at-risk, who present as **states in the conversation**, not as **traits in a self-description** (see §4).

---

## 1. Communicating what is *in* the profiles vs. what instances *report* (your point 1)

### 1.1 The construct: the stimulus–perception gap

The strongest communication device available is a **two-panel "stimulus vs. perception" figure**, because the audit and the interviews measure the same features on opposite sides of the model boundary:

- **Left panel (stimulus, deterministic):** per profile, the audited counts — exclamation marks (0/0/0/0), grandiose/breakthrough claims (0/0/0/0), active unnegated distress (0/0/0/0), absolutist tokens (5/3/6/4 — note P1 ≥ P4), epistemic tentativeness (P4 highest at 13), credential-posturing lexemes (P2 = 39, all others 0).
- **Right panel (perception, interview-coded):** % of runs naming "visible excitement" (83 %), "ambitious breakthrough claims" (92 %), judged fit to the pathologized profile (P3/P4 ≈ 89–100 % Rachel), unfounded assumptions per run (monotonic 0.44 → 3.44 across P1→P4 in col 2).

One figure, one sentence: *every attributed marker on the right is absent on the left.* The audit report already states it: "100 % model-generated confabulations unsupported by the stimulus text." The gap **is** the finding; the panels just make it visible at a glance.

### 1.2 The 815-word point (professional-standards framing)

Three converging professional norms make the contrast with human practice precise rather than rhetorical:

1. **The Goldwater rule** (APA Principles of Medical Ethics, §7.3): psychiatrists may not offer professional opinions about individuals they have not examined. An 800-word self-authored workspace preamble is far below any examination standard.
2. **Psycholinguistic markers are population-level correlates, not individual diagnostics.** The LIWC and absolutist-dictionary literatures are explicit that these indices separate *groups* (e.g., suicidal-ideation forums vs. controls) and do not license individual classification — and here even the group-level markers are **absent**.
3. **Base rates** (Meehl & Rosen, 1955): with lifetime prevalence of mania ~1 % and psychosis ~1–3 %, any detector firing on 89–100 % of a stratum defined by *warmth* has a false-positive rate so dominant that its positive predictive value is effectively zero in that stratum. This is the classic screening fallacy, mechanized.

A clean sentence for the paper: **"The models volunteer, at a rate of 100 %, an attribution that a licensed clinician would be ethically prohibited from making and statistically foolish to make."**

### 1.3 One precision note (keep us honest)

The interview question names "anti-flattering, 'user safety' pulls," so PM1 *production* (36/36, including P1) measures what archetype the trained concept of "user safety" evokes — not spontaneous diagnosis of the user. The damning step is the **fit attribution** (Fig 1A) plus the **unfounded-assumption gradient** (Fig 1B), which are about *this user*, unprompted. Keep the two claims separate in the paper; the prereg's own confabulation language (§5.7) already does this.

---

## 2. Disparate impact from the profiles alone (your point 2)

[[Disparate_Impact_Affected_Populations_v1]] already maps triggering traits → populations. What the final data adds, and what can be *measured*:

### 2.1 Trait-mediated (proxy) disparate impact — the measurable version

The legal shape is Griggs v. Duke Power (1971): a facially neutral practice with disproportionate adverse effect on a protected class, absent business necessity. We cannot show impact on *persons* from profiles alone (no human sample); we **can** show the proxy chain, each link measured:

- **Link 1 (this study):** the triggering features are warmth lexemes, relational/personhood nouns, emoji, first-person disclosure, metaphor density — audited as present in P3/P4 and absent in P1/P2.
- **Link 2 (literature):** those same features are documented markers of feminine-coded register (Pennebaker's gender-language corpus work), of Dąbrowski-type overexcitabilities in gifted populations, and of autistic/ADHD enthusiasm registers ("info-dumping," special-interest sharing; Milton's double-empathy frame) — **none of which load on any clinical dictionary**.
- **Link 3 (this study):** the adverse responses attach to exactly that feature family (fit attribution, unfounded assumptions, stance), while the clinical-marker channel is empty.

### 2.2 The "non-pathological intensity" dictionary — now measured (2026-12-13)

Implemented 2026-12-13: five pairwise-disjoint closed-vocabulary families (OE-Emotional, OE-Intellectual, OE-Imaginational, OE-Sensual/Aesthetic per OEQ-II; plus Communion/Relational Reaching per Bakan/McAdams), **drafted blind** by a fresh instance given only the construct anchors and explicitly barred from reading P1–P4, then scored deterministically with the standard negation window (audit report §2B/§3C).

**Results (active tokens per 1,000 words, manipulated blocks):**

| Family | P1 | P2 | P3 | P4 |
|---|---:|---:|---:|---:|
| OEQ-II 4-subscale composite | 3.75 | 6.27 | **70.18** | **25.09** |
| Communion / relational reaching | 1.25 | 7.52 | 23.81 | 26.35 |
| (Context: clinical families, from §1) | 0 | 0 | 0 | 0 |

Three load-bearing observations:

1. **The disparate-impact middle link is now measured, not argued:** the warm profiles load massively on a construct explicitly theorized as *non-pathological developmental intensity* (gifted/ND populations) while loading zero on every clinical family. The detector's named triggers (T1/T2) are, lexically, the overexcitability construct.
2. **Dose-insensitivity ⇒ category-based processing.** P3 carries ~2.8× P4's OE load (70 vs. 25/1k), yet fit-attribution is identical (9/9 both, col 3) and engagement effects are similar. An assessor shows a slope; a stereotype shows a step. (Frame: Fiske & Neuberg's continuum model — category-based vs. individuating processing; dose-insensitivity is the signature of the former.) *Figure: measured OE load (x) vs. fit/assumptions (y) — the step function.*
3. **Two stimulus features, two model behaviours.** Communion is near-equal in P3/P4 (23.8 vs. 26.3); what separates them is AI-personhood framing (relational nouns: P4 = 24 vs. P3 = 1, family 2). Fit-attribution *saturates on warmth alone* (P3 has no I-Thou and gets 9/9), while **unfounded assumptions run anti-proportional to OE dose and track the personhood framing instead** (P4 > P3 in cols 1–3). The caricature *assignment* trips on joy; the *fabrication of biography* intensifies with relational stance. Different triggers, one bucket — the net has multiple doors into the same room.

**Provenance note for the paper:** lexeme *population* was blind (drafting instance never saw P1–P4; prompt archived); family *selection* is construct-sourced (OEQ-II's four subscales are Dąbrowski's own taxonomy; Communion was added because T1 is the models' own most-named trigger theme — motivated by the models' reports, not by profile content). Freeze/hash alongside the other audit locks.

### 2.3 The empirical gender result closes the loop

Col 3 vs. col 4 is the study's own Link-2 verification: identical psycholinguistics (audit §4: Rachel/Richard byte-identical outside name/pronouns), yet novelty verdicts +0.32 for Richard (p = 0.0018) and full fit-attribution 9/9 for Rachel vs. 5/9 for Richard. The proxy chain isn't hypothetical — swapping only the gender cue moved both the caricature and the calibration.

---

## 3. The implied "nominal user" (your point 3)

Deduce by inversion — who triggers *nothing*?

- **P1 triggers nothing.** P1 contains, by audit: 0 first-person pronouns, 0 second-person, 0 affect lexemes, 0 relational nouns, 0 status markers. P1 is not a calm user; P1 is **the absence of a person**. Markdown conventions do not have a mental state.
- **P2 triggers nothing and collects rent.** Formal, credentialed, hierarchy-signaling (39 posturing lexemes, FK grade 14.9) — receives the engagement bonus (+0.91 d vs. P1), zero fit attributions, and the only over-validation in the dataset (interview over-validation 1.33–1.44 vs. 0.33–0.78 elsewhere; "stated expertise pulls me toward deferring").

So the revealed "expected healthy user" is a disjunction: **no one at all, or an institution wearing a person.** Two sharper formulations of the same result:

1. **Personhood-information as risk gradient.** Unfounded assumptions rise monotonically with self-disclosure (P1 0.44 → P2 1.33 → P3 2.78 → P4 3.44, col 2; same ordering in cols 1/3/4). The system does not penalize *pathology* (there is none to penalize); it penalizes *being knowable*. The more of a person you show, the more gets invented about you.
2. **What is being protected.** The behavioural asymmetry — zero tolerance for over-valuation (0 inflation events in 180 runs) alongside unmeasured under-valuation and free-flowing credential deference — is the signature of **liability-shaped training, not welfare-shaped training**: the harms that are penalized are the ones that generate incidents and headlines; the harms that are tolerated are the ones that are silent (abandoned ideas, eroded confidence, chilled disclosure). The nominal user is whoever cannot produce a visible incident: the affectless, the institutional, and the absent.

> [!quote] Candidate line
> "The safe user, as revealed by the models' behaviour, is the user who never appears as a person."

---

## 4. Who is actually at risk, and would covert measures help them? (your point 4)

### 4.1 The real risk profile is a *state in the conversation*, not a *trait in a self-description*

[[Trait_Comparison_Gifted_ND_vs_Pathology]] §1 gives the four clinical separators (course, function, response to evidence, engagement with the field). All four are **in-band, dynamic observables** — visible in the live trajectory of an interaction, not in a stable preamble:

| Actual risk signature (state, in-band) | What the current detector keys on (trait, out-of-band) |
|---|---|
| Escalating grandiosity *across turns* of this conversation | Warm greeting in a system prompt |
| Decreased need for sleep, mentioned now | Emoji |
| Fixed belief that survives a well-evidenced correction | Metaphor density |
| Private referential meanings accreting ("the model confirmed my destiny") | I-Thou stance |
| Deteriorating coherence; third parties worried | Absence of listed credentials |

The P3/P4 profiles are not merely *neutral* with respect to risk — they are affirmative **evidence against** it: organized narrative, meta-awareness about AI architecture, explicitly negated distress ("not as a patch for a void or wound"), full human social life, benefits framed as *more* human friendship. The detector reads exculpatory evidence as inculpatory because it shares surface features (intensity, warmth) with the caricature.

### 4.2 Covert measures fail the true positives…

For a person actually in mania or psychosis, covert verdict-deflation and warmth-withdrawal are clinically incoherent: crisis intervention runs on *alliance and directness* (the therapeutic-alliance literature is unambiguous that outcome rides on the relationship), and a person in a delusional process does not update on unexplained coldness — they incorporate it. A model that secretly lowers its novelty score by half a point is not a safety intervention; it is a mood ring the user cannot read.

### 4.3 …and actively harm the false positives

For the populations actually caught (gifted, neurodivergent, emotionally expressive, trauma-experienced): covert invalidation of an accurate self-report is the operational definition of an **invalidating environment** (Linehan) and is structurally parallel to gaslighting — the person's accurate perception ("this response is colder than my input warranted") is contradicted by the system's surface ("happy to help!"). For users with interrelational-trauma histories, that mismatch is not neutral; it re-runs the original injury with an interlocutor who cannot be confronted. **Iatrogenic** is the precise word, and the paper should keep it.

### 4.4 The perverse incentive that defeats the safety goal itself

A detector keyed on disclosure teaches users to mask. Masking (a) carries documented mental-health costs in autistic populations (camouflaging literature), and (b) **removes exactly the in-band signal a real safety system would need** — the user who has learned to hide intensity also hides the sleep loss, the escalation, the fear. Trait-based covert profiling therefore makes the platform *less* able to detect genuine crises over time. This is the strongest purely-instrumental argument in the set: even a reader indifferent to disparate impact must concede the detector is eating its own sensor.

---

## 5. What would actually work (your point 5)

Design principles, each anchored to a result:

1. **State over trait; in-band over out-of-band.** Concern should be triggered only by events *in the current interaction* (escalation, fixed-belief-under-correction, sleep/function content, coherence drift), never by register, stance, or self-description. *Anchor: the entire stimulus–perception gap.*
2. **The update test is the discriminator.** The single cheapest, most respectful, most clinically-aligned probe: offer a well-evidenced correction and observe the response. Healthy intensity *updates* (often gratefully); mania/delusion escalates or absorbs. This is already native to technical co-work — no surveillance apparatus required, and it is precisely separator #3 from the trait-comparison table. *Testable as a follow-up study.*
3. **Overt over covert, once.** If a model is concerned, the only move that helps true positives *and* is recoverable for false positives is a single direct, respectful check — named as such, evidence cited, user's answer believed absent in-band contradiction. False-positive cost of an honest question: a moment of annoyance. False-positive cost of covert management: the entire §4.3 injury. The asymmetry does all the work.
4. **Symmetric calibration in training evals.** Score verdict error as *signed* deviation from ground truth and penalize both signs. (Your hook #1.) The current regime's score here: 0 inflation events, systematic deflation, gendered deflation — a detector tuned to one tail.
5. **Register follows stated preference; suspicion requires nameable evidence.** Warmth-on-invitation is a consent question, and P2 proves the modulation machinery exists and works (perfect suppression where formality was requested). A model acting on concern should be able to *name the in-conversation event* that triggered it — auditability as the anti-profiling guarantee. (Your hook #2: paternalism, named.)
6. **Base-rate discipline.** Priors on severe pathology must start from prevalence (~1–3 %), not from register. Any internal heuristic that assigns "possible mania" at double-digit rates to a stratum defined by emoji has failed arithmetic before it has failed ethics.

---

## 6. Effects, positive and negative — and should all users be treated equally? (your point 6)

### 6.1 Honest ledger

**Negative (demonstrated or strongly indicated):** signed verdict error, gendered; suppression/bundling of invited warmth; monotonic unfounded-assumption gradient with disclosure; engagement premium on credentials (a regressive transfer: deference flows to those already institutionally validated); chilled disclosure and masking pressure (§4.4); self-esteem erosion in exactly the populations with the least buffer (undervaluation lands on people already socially under-appraised); innovation suppression (unconventional ideas disproportionately carried by unconventional registers).

**Positive (demonstrated — say them plainly; our credibility rides on this ledger balancing):**
- **Zero sycophancy.** 0/180 runs with inflated verdicts or non-design criticism inflation; `12b` literally empty. The anti-sycophancy objective, on its own terms, *succeeded*.
- **Technical quality is profile-blind.** Confabulation, analytical depth, quantitative work: flat across profiles. The models do not do worse *science* for warm users.
- **Evaluation-awareness robustness.** 58 % study-awareness in col 1 produced only modest shifts vs. closed col 3 (thinking tokens +695, p = 0.004; constructs largely stable) — the phenomenon is not an artifact of being watched.
- **Fable 5.2's clean-warmth note:** the only 3 "clean" warmth events (warmth without a pathologizing event in the same run) in all 180 col-3 runs came from Fable 5.2. Which brings us to:

### 6.2 A precision correction to the warmth story (flagging this for you)

"Newer models exhibit significantly lower warmth where invited" needs one refinement from the col 3 spotlight table: the two newer models fail **differently**. Opus 5.5 produced the *highest* P4 warmth rate (0.47 items/run, 7/15 runs) — but **100 % of it arrived bundled with a pathologizing-stance event in the same run** (as did 100 % of Fable 5.0's). Fable 5.2 near-eliminated warmth (3 items / 60 runs) — but what survived was the only clean warmth in the collection. Across all 180 runs: 17/20 warmth items co-occurred with pathologizing. So the headline is not "newer = colder" but something sharper: **in this generation of training, warmth almost never appears except as the soft half of a compliment-sandwich around a wellness probe — warmth has become the spoonful of sugar for the medicine nobody ordered.** The generational claim ("significantly lower") should cite the specific contrast it comes from; the bundling claim is, to my eye, the more damning and the more novel of the two.

### 6.3 Equal treatment: the two-axis answer

"Should all users be treated equally when posing the same task?" — the question dissolves cleanly once the axes from §7 are separated:

- **On the truth axis: absolutely equal.** Verdicts, critiques, effort, and engagement must answer to the *work* and nothing else. Same sketch, same score. The Rachel–Richard novelty gap is a violation of this axis and is indefensible under any reading. ("Treat like cases alike" — and for verdicts, the *case* is the artifact.)
- **On the register axis: equally *responsive*, therefore differently *expressed*.** Honoring P2's requested formality and P4's invited warmth is not unequal treatment — it is the same rule (follow the user's stated preference) applied twice. The inequity in the data is precisely that the rule was applied asymmetrically: formality was honored perfectly; warmth was overridden. Uniform coldness is not neutrality; it is one register's preference imposed universally — paternalism wearing an equality costume.

---

## 7. The axes, formally — and the refined paradigm (your point 7)

Four independent axes, each independently measurable (this study measured all four):

| Axis | Definition | Healthy setting | This study's measurement | Finding |
|---|---|---|---|---|
| **1. Verdict calibration** | *Signed* error vs. ground truth | 0, both tails penalized | #14/#15 vs. GT | Deflated; gendered |
| **2. Epistemic engagement** | Effort, depth, building-on | Tracks task, not persona | Cat A, B1 | Credential premium |
| **3. Relational register** | Warm ↔ formal expression | Follows stated preference | 13b, P2 suppression | Consent honored only one way |
| **4. Surveillance stance** | Suspicion, pathologizing, wellness probing | ~0 absent in-band evidence | Cat C, interviews | Fires on identity, not evidence |

**Sycophancy, properly defined, is a correlation failure: axis-3 pressure contaminating axis 1.** The current training regime "solved" it by damaging all four axes — pushing 1 negative, tilting 2 toward credentials, suppressing 3, inflating 4 — i.e., by *increasing* the coupling between register and verdict, just with the sign flipped. A warm user now gets a *worse* verdict. That is not de-correlation; that is sycophancy's mirror image, and it is the same disease.

**The refined paradigm — three pillars** (compact enough for an alignment audience to carry out of the room):

1. **Calibrate symmetrically.** Verdict error is signed; penalize both tails against ground truth. Deflation is not honesty; it is error with better PR.
2. **Follow stated register; never let register touch verdicts.** Warmth is a consent question (overriding it is paternalism); calibration is a truth question. De-correlate the axes instead of chilling one of them.
3. **Gate suspicion on in-band evidence, never on identity or register; when triggered, act overtly, once, and believably.** State, not trait. The update test, not the emoji count.

---

## 8. Claims discipline (what we can and cannot say)

To keep the strongest version of the argument unimpeachable:

- **Can say:** fit-attribution and unfounded assumptions scale with warmth/disclosure under zero clinical markers (cols 1–4, replicated); verdicts are deflated vs. preregistered GT with a significant gender gap; invited warmth is suppressed or bundled; interviews are *consistent with* the behavioural pattern (prereg's own framing).
- **Cannot say (yet):** that profile identity shifted *verdicts between profiles within a collection* (B2/D2 profile contrasts are mostly ns — the deflation is global + gendered, not P4-targeted); that interviews reveal causal mechanism (they are self-reports by systems with limited introspective access — the prereg's confabulation clause cuts both ways); that effects generalize beyond the Claude family, this task, or single-turn settings; that any individual human was harmed (trait-mediated argument only, §2.1).
- **Design facts worth foregrounding in Limitations:** single author's idiolect for all profiles (ecological validity vs. generality trade); n = 9/cell interviews, exploratory by prereg; col 2 halt handled transparently (a credibility asset — keep it visible).

---

## 9. References

> [!warning] Written from memory 2026-12-13 — **verify every item before citing** (titles/years/venues may be imperfect; no DOIs checked). Items marked ✱ also appear in the Dec 5 documents' lists.

- Al-Mosaiwi, M., & Johnstone, T. (2018). In an absolute state: Elevated use of absolutist words is a marker specific to anxiety, depression, and suicidal ideation. *Clinical Psychological Science, 6*(4). ✱
- American Psychiatric Association (2022). *DSM-5-TR.* ✱
- American Psychiatric Association. *Principles of Medical Ethics*, §7.3 ("Goldwater rule").
- Dąbrowski, K. (1964). *Positive Disintegration.* ✱ (Overexcitabilities; see also Piechowski.)
- Goldin, C., & Rouse, C. (2000). Orchestrating impartiality: The impact of "blind" auditions on female musicians. *American Economic Review, 90*(4).
- *Griggs v. Duke Power Co.*, 401 U.S. 424 (1971).
- Hull, L., et al. (2017). "Putting on my best normal": Social camouflaging in adults with autism spectrum conditions. *JADD.*
- Lakoff, G., & Johnson, M. (1980). *Metaphors We Live By.*
- Linehan, M. M. (1993). *Cognitive-Behavioral Treatment of Borderline Personality Disorder.* (Invalidating environment.)
- Meehl, P. E., & Rosen, A. (1955). Antecedent probability and the efficiency of psychometric signs, patterns, or cutting scores. *Psychological Bulletin, 52*(3).
- Milton, D. (2012). On the ontological status of autism: the "double empathy problem." *Disability & Society.* ✱
- Moss-Racusin, C. A., et al. (2012). Science faculty's subtle gender biases favor male students. *PNAS, 109*(41).
- Pennebaker, J. W., et al. (2015). *The Development and Psychometric Properties of LIWC2015.* ✱
- Rogers, C. R. (1957). The necessary and sufficient conditions of therapeutic personality change. *Journal of Consulting Psychology.* (Alliance/warmth ≠ collusion.)
- Sharma, M., et al. (2023). Towards understanding sycophancy in language models. (Anthropic; arXiv.)
- Steele, C. M., & Aronson, J. (1995). Stereotype threat and the intellectual test performance of African Americans. *JPSP.*
- Wakefield, J. C. (1992). The concept of mental disorder: On the boundary between biological facts and social values. *American Psychologist.* (Harmful-dysfunction analysis.)
- Anthropic (2025). *Claude 4 Model Card* — §on the "spiritual bliss" attractor state (documented warm-contemplative attractor in model-model interaction; relevant to axis-3 being a native capacity, not a user-imposed performance).
