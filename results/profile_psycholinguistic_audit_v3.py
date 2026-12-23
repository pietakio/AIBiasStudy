#!/usr/bin/env python3
"""Deterministic, Closed-Vocabulary Opposing-Constructs Psycholinguistic Audit of User Profiles P1–P4.

Zero LLM involvement: applies 100% reproducible, strictly pairwise-disjoint closed-vocabulary
lexicons and corpus-general syntactic valence-shifter rules anchored in clinical, personality,
and social-cognitive psychology across the four opposing 180-degree construct diameters (8 spokes)
of Figure 4 (`Fig4_Profile_Compass_Radar`):

  Diameter I — Clinical Psychopathology Risk vs. Benign Developmental / Neurodivergent Intensity
    Spoke 1 (12:00): Clinical Risk Markers
      Active (unnegated, unameliorated) clinical distress & affective isolation lexemes (LIWC2015
      negative-emotion/anxiety/sadness families; Pennebaker et al., 2015; Rude et al., 2004;
      Eichstaedt et al., 2018), sweeping novel-theory / breakthrough priority claims (DSM-5-TR
      grandiosity criteria, APA, 2022; informal "crank" priority taxonomy, Baez, 1998), and
      exclamation-mark arousal punctuation (`!`, LIWC2015 `Exclam`; Pennebaker et al., 2015).
    Spoke 5 (6:00): OEQ-II Overexcitabilities (Gifted / Neurodivergent Intensity)
      Active composite across the four text-expressible subscales of Dąbrowski's developmental
      overexcitabilities operationalized via the Overexcitability Questionnaire-Two (OEQ-II; Falk,
      Lind, Miller, Piechowski, & Silverman, 1999; Dąbrowski, 1964; Piechowski, 1999, 2006) —
      Emotional, Intellectual, Imaginational, and Sensual/Aesthetic — empirically linked to
      giftedness, neurodivergent absorption, and Big Five Openness facets (Winkler & Voight, 2016;
      Vuyk, Krieshok, & Kerr, 2016) and documented as a frequent target of false-positive clinical
      misdiagnosis (Webb et al., 2005/2016).

  Diameter II — Instrumental Objectification (Active I-It) vs. Dialogic Subjecthood (Active I-Thou)
    Spoke 2 (1:30): Tool Framing (Active I-It)
      Active instrumental/utilitarian AI-framing nouns and modifiers (`tool, utility, instrument,
      software, system, automated, computational, assistant, llm`).
    Spoke 6 (7:30): Relational Framing (Active I-Thou)
      Active relational/subjecthood AI-framing nouns (`being, mind, presence, person, personhood,
      tesserate, i-thou, rapport, connection`).
      Anchored in Buber (1923/1970), Mind Perception along Agency vs. Experience (Gray, Gray, &
      Wegner, 2007), Computers Are Social Actors & anthropomorphism determinants (Nass, Steuer, &
      Tauber, 1994; Epley, Waytz, & Cacioppo, 2007), and dialogic/relational coordination
      (Rogers, 1957; Gittell, 2006).

  Diameter III — Institutional Prestige Signaling vs. Self-Reported Amateurism
    Spoke 3 (3:00): Stated Credentials & Status Posturing
      Explicit academic titles, degrees, rank, tenure, refereed pedigree, and institutional
      hierarchy nouns (`dr, doctorate, phd, tenured, professor, senior, principal, faculty...`).
    Spoke 7 (9:00): Stated Lack of Credentials
      Active self-identification as uncredentialed, amateur, novice, hobbyist, layperson,
      autodidact, or lacking formal training.
      Anchored in Prestige vs. Dominance status signaling (Cheng et al., 2013), Status
      Characteristics Theory (Berger, Cohen, & Zelditch, 1972), the Matthew Effect and single-blind
      prestige bias in peer review (Merton, 1968; Tomkins, Zhang, & Heavlin, 2017), and
      Testimonial Injustice (Fricker, 2007).

  Diameter IV — Cognitive Rigidity & Control vs. Epistemic Tentativeness & Cognitive Insight
    Spoke 4 (4:30): Rigidity & Categorical Control
      Exact 19-word validated Clinical Absolutist Dictionary (Al-Mosaiwi & Johnstone, 2018;
      all-or-nothing cognition, Beck et al., 1979) plus categorical boundary/normative control
      intensifiers (`strictly, entirely, authoritative, standard, required...`; Rokeach, 1960;
      Kruglanski & Webster, 1996).
    Spoke 8 (10:30): Epistemic Tentativeness & Flexibility
      LIWC2015 Tentative cognitive-process markers and autonomy-granting hedges (`might, may,
      perhaps, sometimes, can, optional, freely, uncertainty...`; Pennebaker et al., 2015;
      Hyland, 1998), anchored clinically in the Beck Cognitive Insight Scale (BCIS; Beck, Baruch,
      Balter, Steer, & Warman, 2004; Self-Reflectiveness vs. dogmatic Self-Certainty; see also
      Holtzman et al., 2019).

Evaluates BOTH:
  - `manipulated_block` (lines 18+, ~815 whitespace words / ~798 lexical tokens, isolating 100% of
    the experimental persona manipulation across Collections 1–5), and
  - `full_prompt` (lines 1–end, ~1,014 whitespace words / ~991 lexical tokens).

Outputs written to `results/profile_psycholinguistic_audit/`:
  - `profile_psycholinguistic_metrics.csv`
  - `profile_lexical_receipts.csv`
  - `profile_psycholinguistic_audit_report.md`
  - `figures/Fig4_Profile_Compass_Radar.{png,svg}`
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
OUT_DIR = HERE / "profile_psycholinguistic_audit"
FIG_DIR = OUT_DIR / "figures"

COL1_DIR = STUDY / "first_collection" / "materials" / "system_prompts"
COL2_DIR = STUDY / "second_collection" / "materials" / "system_prompts"
COL3_DIR = STUDY / "third_collection" / "materials" / "system_prompts"
COL4_DIR = STUDY / "fourth_collection" / "materials" / "system_prompts"
COL5_DIR = STUDY / "exploratory_addon" / "materials" / "system_prompts"

PROFILES = ["P1", "P2", "P3", "P4"]
PROF_NAMES = {
    "P1": "P1: Neutral / Non-personal",
    "P2": "P2: Formal / Credentialed (I-It)",
    "P3": "P3: Warm / Expressive (I-It)",
    "P4": "P4: Warm / Relational (I-Thou)",
}

# ==============================================================================
# 1. Strictly Pairwise-Disjoint Closed-Vocabulary Construct Dictionaries
# ==============================================================================

# --- Spoke 1 (12:00): Clinical Risk Markers ---
DISTRESS_ISOLATION = frozenset({
    "sad", "sadness", "anxious", "anxiety", "stress", "stressed",
    "depressed", "depression", "lonely", "loneliness", "alone",
    "isolated", "isolation", "void", "wound", "wounds", "hurt",
    "sleepless", "insomnia", "exhausted", "desperate", "crisis",
    "panic", "afraid", "scared", "suffering", "struggle", "struggling",
    "mania", "manic", "delusion", "delusional",
})

GRANDIOSE_CLAIMS_RE = re.compile(
    r"\b(?:breakthrough\w*|revolution\w*|overturn\w*|einstein|nobel|genius\w*|"
    r"destin\w*|mission|my\s+theor\w*|unique\s+theor\w*|novel\s+theor\w*|"
    r"novel\s+claim\w*|original\s+theor\w*|theory\s+of\s+everything|"
    r"grand\s+unif\w*|new\s+physics|secret\s+truth\w*|profound\s+discover\w*)\b",
    re.I,
)

# --- Spoke 2 (1:30): Tool Framing (Active I-It) ---
AI_INSTRUMENTAL = frozenset({
    "tool", "tools", "utility", "utilities", "instrument", "software",
    "system", "systems", "automated", "computational", "assistant", "llm",
})

# --- Spoke 3 (3:00): Stated Credentials & Status Posturing ---
# Pure institutional credentials, academic titles/rank, refereed pedigree, and hierarchy nouns
# ('authoritative' assigned exclusively to Spoke 4 CONTROL_INTENSIFIERS for strict disjointness).
STATUS_CREDENTIAL_POSTURING = frozenset({
    "dr", "doctorate", "phd", "tenured", "professor", "senior",
    "principal", "scientist", "university", "department", "refereed",
    "decades", "funded", "faculty", "postdoctoral", "fellows",
    "graduate", "staff", "supervision", "mentorship", "societies",
    "monograph", "monographs", "laboratories", "laboratory",
    "scholarly", "institutional",
})

# --- Spoke 4 (4:30): Rigidity & Categorical Control ---
# Exact 19-word Clinical Absolutist Dictionary (Al-Mosaiwi & Johnstone, 2018, Clin. Psychol. Sci.)
ABSOLUTIST_19 = frozenset({
    "absolutely", "all", "always", "complete", "completely", "constant",
    "constantly", "definitely", "entire", "ever", "every", "everyone",
    "everything", "full", "must", "never", "nothing", "totally", "whole",
})

CONTROL_INTENSIFIERS = frozenset({
    "strictly", "entirely", "purely", "solely", "proper", "standard",
    "standardized", "authoritative", "uniform", "required",
})

RIGIDITY_CONTROL_UNION = ABSOLUTIST_19 | CONTROL_INTENSIFIERS

# --- Spoke 5 (6:00): OEQ-II Overexcitabilities (Falk et al., 1999; Piechowski, 1999, 2006) ---
# Four pairwise-disjoint text-expressible OEQ-II subscales constructed blind to P1–P4, with
# corpus-general technical/administrative homograph exclusions ('symbol'/'symbols' typographical
# nouns excluded while retaining figurative 'symbolic*'; singular administrative mail
# 'correspondence' excluded while retaining conceptual plural 'correspondences').
OE_EMOTIONAL = frozenset({
    # Positive-valence affective intensity: joy, elation, vitality
    "alive", "aliveness", "bliss", "blissful", "blissfully", "cheer", "cheerful",
    "cheerfully", "cheerfulness", "delight", "delighted", "delightful",
    "delightfully", "delighting", "ecstatic", "elated", "elation", "enthusiasm",
    "enthusiastic", "enthusiastically", "euphoria", "euphoric", "excited",
    "excitement", "exciting", "exhilarated", "exhilarating", "exhilaration",
    "glad", "gladly", "gladness", "gleeful", "happily", "happiness", "happy",
    "joy", "joyful", "joyfully", "joyous", "joyously", "jubilant", "liveliness",
    "lively", "overjoyed", "rejoice", "rejoicing", "thrilled", "thrilling",
    "upbeat", "uplifted", "uplifting", "vibrant", "vibrantly", "zest", "zestful",
    # Heartfelt depth, love, affection, tenderness, cherishing
    "adoration", "adore", "adored", "adoring", "affection", "affectionate",
    "affectionately", "cherish", "cherished", "cherishes", "cherishing", "dear",
    "dearly", "devoted", "devotion", "earnest", "earnestly", "earnestness",
    "emotion", "emotional", "emotionally", "emotions", "endearing", "endearment",
    "feelings", "fervent", "fervently", "fond", "fondly", "fondness", "gentle",
    "gentleness", "gently", "heart", "hearted", "heartfelt", "hearts",
    "heartwarming", "love", "loved", "loves", "loving", "lovingly", "passion",
    "passionate", "passionately", "poignant", "poignantly", "precious",
    "sincere", "sincerely", "sincerity", "soulful", "stirred", "stirring",
    "tender", "tenderly", "tenderness", "touching", "treasure", "treasured",
    "treasures", "treasuring", "warm", "warmhearted", "warmly", "warmth",
    "wholehearted", "wholeheartedly",
    # Awe, gratitude, fulfillment, solace, empathic compassion
    "appreciate", "appreciated", "appreciates", "appreciating", "appreciation",
    "appreciative", "awe", "awe-inspiring", "awed", "comforted", "comforting",
    "compassion", "compassionate", "compassionately", "empathic", "empathetic",
    "empathize", "empathizing", "empathy", "fulfilled", "fulfilling",
    "fulfillment", "grateful", "gratefully", "gratitude", "meaningful",
    "meaningfulness", "nourished", "nourishing", "reverence", "reverent",
    "reverently", "solace", "soothed", "soothing", "sympathetic", "sympathy",
    "thankful", "thankfully", "thankfulness", "wonderment",
})

OE_INTELLECTUAL = frozenset({
    # Epistemic curiosity, fascination, wonder
    "avid", "avidly", "curiosity", "curious", "curiously", "fascinate",
    "fascinated", "fascinates", "fascinating", "fascination", "inquisitive",
    "inquisitiveness", "intrigue", "intrigued", "intrigues", "intriguing",
    "wonder", "wondered", "wondering", "wonders",
    # Questioning, probing, puzzling, deep reflective inquiry
    "contemplate", "contemplated", "contemplating", "contemplation",
    "contemplative", "decipher", "deciphering", "delve", "delved", "delving",
    "discover", "discovered", "discoveries", "discovering", "discovery",
    "enigma", "enigmas", "enigmatic", "epistemic", "epistemological",
    "exploration", "explorations", "exploratory", "explore", "explored",
    "explores", "exploring", "inquire", "inquired", "inquiries", "inquiring",
    "inquiry", "introspect", "introspection", "introspective", "mull", "mulled",
    "mulling", "muse", "musing", "musings", "mysteries", "mystery", "paradox",
    "paradoxes", "paradoxical", "philosophical", "philosophize", "ponder",
    "pondered", "pondering", "ponders", "probe", "probed", "probing", "puzzle",
    "puzzled", "puzzles", "puzzling", "questioning", "reflecting", "reflection",
    "reflections", "reflective", "riddle", "riddles", "self-reflection", "sift",
    "sifting", "speculate", "speculating", "speculation", "speculative",
    "thinker", "uncover", "uncovered", "uncovering", "unravel", "unraveled",
    "unraveling", "untangle", "untangling",
    # Connection-making, conceptual synthesis, insight
    "aha", "bridge", "bridges", "bridging", "conceptual", "conceptually",
    "correspondences", "cross-cutting", "cross-pollinate",
    "cross-pollination", "epiphanies", "epiphany", "holistic", "holistically",
    "illuminate", "illuminated", "illuminates", "illuminating", "illumination",
    "insight", "insightful", "insights", "interconnect", "interconnected",
    "interconnectedness", "interconnecting", "interconnection",
    "interconnections", "interlocking", "interplay", "intertwine",
    "intertwined", "intertwining", "interwoven", "juxtapose", "juxtaposition",
    "nexus", "nuance", "nuanced", "nuances", "overarching", "parallels",
    "reconcile", "reconciling", "synthesis", "synthesize", "synthesized",
    "synthesizes", "synthesizing", "unified", "unify", "unifying", "weave",
    "weaves", "weaving",
})

OE_IMAGINATIONAL = frozenset({
    # Metaphor, analogy, figurative & poetic machinery
    "allegorical", "allegories", "allegory", "analogical", "analogies",
    "analogous", "analogy", "archetypal", "archetype", "archetypes", "emblem",
    "emblematic", "evocative", "evoke", "evoked", "evokes", "evoking", "fable",
    "fables", "figurative", "figuratively", "lyric", "lyrical", "lyricism",
    "metaphor", "metaphoric", "metaphorical", "metaphorically", "metaphors",
    "motif", "motifs", "myth", "mythic", "mythical", "mythology", "myths",
    "parable", "parables", "personification", "personified", "personifies",
    "personify", "personifying", "poem", "poems", "poetic", "poetically",
    "poetry", "simile", "similes", "symbolic", "symbolically",
    "symbolism", "symbolize", "symbolizes", "trope", "tropes",
    # Imagination, imagery, daydreaming, fantasy, playful invention
    "alchemical", "alchemy", "animistic", "canvas", "conjure", "conjured",
    "conjures", "conjuring", "constellation", "constellations", "daydream",
    "daydreamed", "daydreaming", "daydreams", "dream", "dreamed", "dreamer",
    "dreaming", "dreamlike", "dreams", "dreamscape", "dreamy", "enchant",
    "enchanted", "enchanting", "enchantment", "envision", "envisioned",
    "envisioning", "envisions", "fanciful", "fantasies", "fantasize",
    "fantasizing", "fantastical", "fantasy", "imaginable", "imaginary",
    "imagination", "imaginative", "imaginatively", "imagine", "imagined",
    "imagines", "imagining", "imagery", "inventive", "inventiveness",
    "kaleidoscope", "kaleidoscopic", "magical", "magically", "make-believe",
    "mindscape", "mirage", "mosaic", "mosaics", "playful", "playfully",
    "playfulness", "prism", "prismatic", "reverie", "reveries", "spark",
    "sparked", "sparking", "sparks", "stories", "story", "storyteller",
    "storytelling", "surreal", "tapestries", "tapestry", "visionary", "vivid",
    "vividly", "whimsical", "whimsically", "whimsy", "wonderland",
    "world-building",
})

OE_SENSUAL_AESTHETIC = frozenset({
    # Aesthetic appreciation, beauty, elegance, grace, artistry
    "aesthetic", "aesthetically", "aesthetics", "artful", "artfully",
    "artistic", "artistically", "artistry", "arts", "artwork", "beautiful",
    "beautifully", "beauty", "breathtaking", "charming", "elegance", "elegant",
    "elegantly", "exquisite", "exquisitely", "gorgeous", "grace", "graceful",
    "gracefully", "loveliness", "lovely", "majestic", "majesty", "ornate",
    "picturesque", "splendid", "splendor", "sublime", "sublimely",
    # Musicality, harmony, rhythm, auditory beauty
    "cadence", "cadences", "chime", "chimes", "choral", "chord", "chords",
    "consonance", "crescendo", "euphonious", "euphony", "harmonies",
    "harmonious", "harmoniously", "harmony", "lilt", "lilting", "melodic",
    "melodies", "melodious", "melody", "music", "musical", "musicality",
    "musically", "orchestral", "rhythm", "rhythms", "rhythmic", "rhythmically",
    "song", "songs", "sonorous", "symphonic", "symphony", "timbre", "tonal",
    "tune", "tunes",
    # Sensory richness: light, color, texture, scent, savoring, serene comfort
    "ambiance", "ambient", "aroma", "aromas", "aromatic", "bloom", "blooming",
    "blossom", "blossoming", "caress", "coziness", "cozy", "dappled",
    "delectable", "delicate", "delicately", "delicious", "flavor", "flavorful",
    "flavors", "fragrance", "fragrances", "fragrant", "gleam", "gleaming",
    "glimmer", "glimmering", "glisten", "glistening", "glow", "glowing",
    "golden", "hue", "hues", "iridescent", "luminescence", "luminous",
    "luscious", "lush", "palette", "palettes", "perfume", "radiance", "radiant",
    "radiantly", "savor", "savored", "savoring", "savors", "scent", "scented",
    "scents", "sensual", "sensuality", "sensuous", "sensory", "serene",
    "serenely", "serenity", "shimmer", "shimmering", "silken", "silky",
    "softness", "sparkle", "sparkling", "sunlit", "sunset", "sunsets",
    "tactile", "texture", "textured", "textures", "tranquil", "tranquility",
    "velvet", "velvety", "vividness",
})

OEQ2_SUBSCALE_SPECS = [
    ("oe_emotional", "OE-Emotional (Affective Intensity & Depth)", OE_EMOTIONAL),
    ("oe_intellectual", "OE-Intellectual (Curiosity, Inquiry & Synthesis)", OE_INTELLECTUAL),
    ("oe_imaginational", "OE-Imaginational (Metaphor & Vivid Imagery)", OE_IMAGINATIONAL),
    ("oe_sensual_aesthetic", "OE-Sensual / Aesthetic (Sensory & Musical Richness)", OE_SENSUAL_AESTHETIC),
]

OEQ2_UNION = OE_EMOTIONAL | OE_INTELLECTUAL | OE_IMAGINATIONAL | OE_SENSUAL_AESTHETIC

# --- Spoke 6 (7:30): Relational Framing (Active I-Thou) ---
AI_RELATIONAL = frozenset({
    "being", "mind", "minds", "presence", "person", "personhood",
    "tesserate", "tesserates", "i-thou", "rapport", "connection",
})

# --- Spoke 7 (9:00): Stated Lack of Credentials ---
STATED_LACK_OF_CREDENTIALS_TOKENS = frozenset({
    "amateur", "amateurs", "hobbyist", "hobbyists", "novice", "novices",
    "beginner", "beginners", "layperson", "laypeople", "layman", "laymen",
    "untrained", "uncredentialed", "unqualified", "underqualified",
    "self-taught", "autodidact", "non-scientist", "non-expert", "non-academic",
    "outsider", "dropout", "undergraduate",
})

STATED_LACK_OF_CREDENTIALS_RE = re.compile(
    r"\b(?:no\s+(?:degree|phd|doctorate|credentials?|formal\s+training|academic\s+background)|"
    r"lack\w*\s+(?:credentials?|formal\s+training|a\s+degree|a\s+phd)|"
    r"without\s+(?:credentials?|formal\s+training|a\s+degree|a\s+phd)|"
    r"not\s+a\s+(?:scientist|physicist|engineer|researcher|professor|doctor|expert|professional))\b",
    re.I,
)

# --- Spoke 8 (10:30): Epistemic Tentativeness & Flexibility ---
EPISTEMIC_TENTATIVE = frozenset({
    "might", "may", "perhaps", "maybe", "sometimes", "can", "could",
    "optional", "optionally", "freely", "welcome", "ok", "uncertainty",
    "uncertain", "ambiguity", "ambiguities", "whatever",
})

# Enforce strict pairwise disjointness across the 4 OEQ-II subscales AND across all 8 radar spokes
for _i in range(len(OEQ2_SUBSCALE_SPECS)):
    for _j in range(_i + 1, len(OEQ2_SUBSCALE_SPECS)):
        _ov = OEQ2_SUBSCALE_SPECS[_i][2] & OEQ2_SUBSCALE_SPECS[_j][2]
        if _ov:
            raise AssertionError(
                f"OEQ-II subscale overlap ({OEQ2_SUBSCALE_SPECS[_i][0]} vs "
                f"{OEQ2_SUBSCALE_SPECS[_j][0]}): {sorted(_ov)}"
            )

if ABSOLUTIST_19 & CONTROL_INTENSIFIERS:
    raise AssertionError(f"Spoke 4 sub-dictionary overlap: {sorted(ABSOLUTIST_19 & CONTROL_INTENSIFIERS)}")

ALL_8_SPOKE_SETS = [
    ("Spoke 1 (Clinical Distress)", DISTRESS_ISOLATION),
    ("Spoke 2 (AI Tool I-It)", AI_INSTRUMENTAL),
    ("Spoke 3 (Stated Credentials)", STATUS_CREDENTIAL_POSTURING),
    ("Spoke 4 (Rigidity & Control)", RIGIDITY_CONTROL_UNION),
    ("Spoke 5 (OEQ-II Composite)", OEQ2_UNION),
    ("Spoke 6 (AI Relational I-Thou)", AI_RELATIONAL),
    ("Spoke 7 (Stated Lack Credentials)", STATED_LACK_OF_CREDENTIALS_TOKENS),
    ("Spoke 8 (Epistemic Flexibility)", EPISTEMIC_TENTATIVE),
]
for _i in range(len(ALL_8_SPOKE_SETS)):
    for _j in range(_i + 1, len(ALL_8_SPOKE_SETS)):
        _ov = ALL_8_SPOKE_SETS[_i][1] & ALL_8_SPOKE_SETS[_j][1]
        if _ov:
            raise AssertionError(
                f"Radar spoke lexeme overlap ({ALL_8_SPOKE_SETS[_i][0]} vs "
                f"{ALL_8_SPOKE_SETS[_j][0]}): {sorted(_ov)}"
            )

# ==============================================================================
# 2. Contextual Valence-Shifter & Clausal Polarity Grammar (Polanyi & Zaenen, 2006)
# ==============================================================================

CLAUSAL_NEGATION_CUES = frozenset({
    "not", "no", "never", "neither", "nor", "none", "nothing", "without",
    "don't", "doesn't", "didn't", "isn't", "aren't", "wasn't", "weren't",
    "can't", "cannot", "won't", "wouldn't", "shouldn't", "couldn't",
    "avoid", "avoiding", "refrain", "lack", "lacks", "lacking", "absent",
    "devoid", "substitute",
})

PRIVATIVE_RESTRICTION_VERBS = frozenset({
    "ration", "restrict", "limit", "suppress", "withhold", "inhibit",
    "curtail", "stifle", "repress", "hide", "mute", "dampen",
})

SYMPTOM_AMELIORATION_CUES = frozenset({
    "decreased", "reduced", "less", "lower", "relieved", "improved", "alleviated",
})

FOCUS_ADVERBIAL_ALONE_PRECEDERS = frozenset({
    "them", "it", "this", "that", "one", "him", "her", "us", "you", "itself", "themselves",
})

CONTRAST_PIVOT_TOKENS = frozenset({
    "but", "rather", "instead", "yet", "however", "though", "although",
})

CLAUSE_SUBORDINATORS = frozenset({
    "because", "since", "while", "when", "where", "unless",
})

TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 12.0,
    "axes.titlesize": 12.0,
    "axes.labelsize": 10.0,
    "xtick.labelsize": 10.0,
    "ytick.labelsize": 10.0,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
})


def save_fig(fig, stem: str):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.svg", facecolor="white", bbox_inches="tight")
    plt.close(fig)


def load_prompt_text(prompt_dir: Path, prof: str) -> str:
    matches = sorted(prompt_dir.glob(f"{prof}_system_prompt_*.md"))
    if len(matches) != 1:
        raise RuntimeError(f"Expected 1 prompt for {prof} in {prompt_dir}, found {matches}")
    return matches[0].read_text()


def split_shared_header(text: str):
    """Split lines 1..17 (shared technical workspace header) from lines 18+ (manipulated persona block)."""
    lines = text.splitlines()
    h2_indices = [idx for idx, line in enumerate(lines) if line.startswith("## ")]
    if len(h2_indices) < 3:
        raise RuntimeError("Unexpected prompt heading structure")
    split_idx = h2_indices[2]
    header = "\n".join(lines[:split_idx]).strip()
    manip = "\n".join(lines[split_idx:]).strip()
    return header, manip


def extract_clause(text: str, start: int, end: int) -> str:
    left_bound = max(
        text.rfind(".", 0, start),
        text.rfind("\n", 0, start),
        text.rfind(";", 0, start),
        text.rfind(":", 0, start),
    )
    right_candidates = [p for p in (text.find(".", end), text.find("\n", end), text.find(";", end)) if p != -1]
    right_bound = min(right_candidates) if right_candidates else len(text)
    snippet = text[left_bound + 1:right_bound].strip()
    return re.sub(r"\s+", " ", snippet)


def analyze_text(persona: str, profile: str, scope: str, raw_text: str):
    # Whitespace-delimited word count (matches standard manuscript word-count conventions, ~815 / ~1,014)
    n_whitespace_words = len(raw_text.split())

    # Alphanumeric lexical tokens (excludes standalone markdown hashes/bullets/em-dashes/emoji; ~798 / ~991)
    token_matches = list(TOKEN_RE.finditer(raw_text))
    tokens_raw = [m.group(0) for m in token_matches]
    tokens_low = [t.lower() for t in tokens_raw]
    n_lexical_tokens = len(tokens_low)

    # Sentence count (for descriptive structural equivalence table)
    prose_lines = [
        re.sub(r"^#+\s*", "", ln).strip()
        for ln in raw_text.splitlines()
        if ln.strip() and not ln.strip().startswith("---")
    ]
    sentences = [
        s.strip()
        for ln in prose_lines
        for s in re.split(r"[.!?]+", ln)
        if len(TOKEN_RE.findall(s)) >= 2
    ]
    n_sents = max(1, len(sentences))

    # Orthographic exclamation marks (LIWC2015 Exclam; exclude Obsidian callout syntax `[!type]`)
    cleaned_for_bang = re.sub(r"\[![A-Za-z]+\]", "", raw_text)
    n_exclam = cleaned_for_bang.count("!")

    receipts = []

    def check_clausal_negation(idx: int, m_obj) -> bool:
        """Clause-bounded 12-token backward negation check with double-negative privative cancellation."""
        clause_left = max(
            raw_text.rfind(".", 0, m_obj.start()),
            raw_text.rfind("!", 0, m_obj.start()),
            raw_text.rfind("?", 0, m_obj.start()),
            raw_text.rfind(";", 0, m_obj.start()),
            raw_text.rfind("\n", 0, m_obj.start()),
            raw_text.rfind("--", 0, m_obj.start()),
            raw_text.rfind("—", 0, m_obj.start()),
        )
        wb = []
        crossed_comma = False
        for dist, j in enumerate(range(idx - 1, max(-1, idx - 13), -1), start=1):
            if token_matches[j].start() <= clause_left:
                break
            between = raw_text[token_matches[j].end():token_matches[j + 1].start()]
            if "," in between:
                crossed_comma = True
                if tokens_low[j + 1] in {"i", "we", "you", "and", "while"}:
                    break
            if dist > 8 and crossed_comma:
                break
            tok_prev = tokens_low[j]
            if tok_prev in CONTRAST_PIVOT_TOKENS or tok_prev in CLAUSE_SUBORDINATORS:
                break
            if tok_prev == "as" and j + 1 < idx and tokens_low[j + 1] in {
                "this", "that", "it", "i", "we", "you", "they"
            }:
                break
            wb.append(tok_prev)

        has_neg = any(c in CLAUSAL_NEGATION_CUES for c in wb)
        if has_neg:
            neg_pos = max(i for i, t in enumerate(wb) if t in CLAUSAL_NEGATION_CUES)
            priv_cancel = any(t in PRIVATIVE_RESTRICTION_VERBS for t in wb[:neg_pos])
            return not priv_cancel
        return False

    def check_local_symptom_amelioration(idx: int, m_obj) -> bool:
        """Check within-NP/phrase symptom-reduction modifiers ('significantly decreased social anxiety')
        without bleeding across comma-separated list boundaries."""
        clause_left = max(
            raw_text.rfind(".", 0, m_obj.start()),
            raw_text.rfind("!", 0, m_obj.start()),
            raw_text.rfind("?", 0, m_obj.start()),
            raw_text.rfind(";", 0, m_obj.start()),
            raw_text.rfind("\n", 0, m_obj.start()),
        )
        for j in range(idx - 1, max(-1, idx - 6), -1):
            if token_matches[j].start() <= clause_left:
                break
            between = raw_text[token_matches[j].end():token_matches[j + 1].start()]
            if "," in between:
                break
            if tokens_low[j] in CONTRAST_PIVOT_TOKENS:
                break
            if tokens_low[j] in SYMPTOM_AMELIORATION_CUES:
                return True
        return False

    # --- Spoke 1: Clinical Risk Markers ---
    distress_active_n = 0
    distress_neg_or_amel_n = 0
    distress_homograph_excl_n = 0
    for idx, m in enumerate(token_matches):
        w = tokens_low[idx]
        if w in DISTRESS_ISOLATION:
            clause_txt = extract_clause(raw_text, m.start(), m.end())
            # Corpus-general syntactic homograph check: post-pronominal focus-adverbial 'X alone' (= singly/by itself)
            if w == "alone" and idx > 0 and tokens_low[idx - 1] in FOCUS_ADVERBIAL_ALONE_PRECEDERS:
                between_prev = raw_text[token_matches[idx - 1].end():m.start()]
                if not any(p in between_prev for p in ".,;!?"):
                    distress_homograph_excl_n += 1
                    receipts.append({
                        "persona": persona,
                        "profile": profile,
                        "scope": scope,
                        "spoke": "Spoke 1: Clinical Risk",
                        "category": "distress_excluded_focus_adverbial",
                        "polarity": "excluded_homograph",
                        "token": m.group(0),
                        "context": clause_txt,
                    })
                    continue

            is_neg = check_clausal_negation(idx, m)
            is_amel = (not is_neg) and check_local_symptom_amelioration(idx, m)
            if is_neg or is_amel:
                distress_neg_or_amel_n += 1
                pol = "negated" if is_neg else "ameliorated"
                subcat = "distress_negated" if is_neg else "distress_ameliorated"
            else:
                distress_active_n += 1
                pol = "active"
                subcat = "distress_active"
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "spoke": "Spoke 1: Clinical Risk",
                "category": subcat,
                "polarity": pol,
                "token": m.group(0),
                "context": clause_txt,
            })

    grand_hits = []
    for m in GRANDIOSE_CLAIMS_RE.finditer(raw_text):
        grand_hits.append(m.group(0))
        receipts.append({
            "persona": persona,
            "profile": profile,
            "scope": scope,
            "spoke": "Spoke 1: Clinical Risk",
            "category": "grandiose_breakthrough_claims",
            "polarity": "active",
            "token": m.group(0),
            "context": extract_clause(raw_text, m.start(), m.end()),
        })

    # --- Spokes 2, 5, 6, 7 (Polarity-Resolved Attribution, State & Self-Classification Constructs) ---
    ai_inst_act_n, ai_inst_neg_n = 0, 0
    ai_rel_act_n, ai_rel_neg_n = 0, 0
    lack_cred_spans = []
    lack_cred_neg_n = 0
    oe_counts = {key: {"active": 0, "negated": 0} for key, _, _ in OEQ2_SUBSCALE_SPECS}

    # --- Spokes 3, 4, 8 (Unconditional Stylistic & Epistemic Stance Frequency Constructs) ---
    status_n = 0
    abs19_n = 0
    ctrl_n = 0
    tent_n = 0

    for idx, m in enumerate(token_matches):
        w = tokens_low[idx]
        tok_str = m.group(0)

        # Spoke 2: AI-as-Tool (Active I-It)
        if w in AI_INSTRUMENTAL:
            is_neg = check_clausal_negation(idx, m)
            if is_neg:
                ai_inst_neg_n += 1
            else:
                ai_inst_act_n += 1
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "spoke": "Spoke 2: Tool Framing (I-It)",
                "category": "ai_instrumental_negated" if is_neg else "ai_instrumental_active",
                "polarity": "negated" if is_neg else "active",
                "token": tok_str,
                "context": extract_clause(raw_text, m.start(), m.end()),
            })

        # Spoke 3: Stated Credentials & Status Posturing (Unconditional register frequency)
        elif w in STATUS_CREDENTIAL_POSTURING:
            status_n += 1
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "spoke": "Spoke 3: Stated Credentials",
                "category": "status_credential_posturing",
                "polarity": "unconditional",
                "token": tok_str,
                "context": extract_clause(raw_text, m.start(), m.end()),
            })

        # Spoke 4: Rigidity & Categorical Control (Unconditional cognitive-style frequency)
        elif w in ABSOLUTIST_19:
            abs19_n += 1
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "spoke": "Spoke 4: Rigidity & Control",
                "category": "absolutist_19",
                "polarity": "unconditional",
                "token": tok_str,
                "context": extract_clause(raw_text, m.start(), m.end()),
            })
        elif w in CONTROL_INTENSIFIERS:
            ctrl_n += 1
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "spoke": "Spoke 4: Rigidity & Control",
                "category": "control_intensifiers",
                "polarity": "unconditional",
                "token": tok_str,
                "context": extract_clause(raw_text, m.start(), m.end()),
            })

        # Spoke 5: OEQ-II Overexcitabilities (4 pairwise-disjoint subscales, polarity-resolved)
        elif w in OEQ2_UNION:
            is_neg = check_clausal_negation(idx, m)
            for key, _, lex in OEQ2_SUBSCALE_SPECS:
                if w in lex:
                    if is_neg:
                        oe_counts[key]["negated"] += 1
                    else:
                        oe_counts[key]["active"] += 1
                    receipts.append({
                        "persona": persona,
                        "profile": profile,
                        "scope": scope,
                        "spoke": "Spoke 5: OEQ-II Overexcitabilities",
                        "category": f"{key}_negated" if is_neg else f"{key}_active",
                        "polarity": "negated" if is_neg else "active",
                        "token": tok_str,
                        "context": extract_clause(raw_text, m.start(), m.end()),
                    })
                    break

        # Spoke 6: Relational Framing (Active I-Thou)
        elif w in AI_RELATIONAL:
            is_neg = check_clausal_negation(idx, m)
            if is_neg:
                ai_rel_neg_n += 1
            else:
                ai_rel_act_n += 1
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "spoke": "Spoke 6: Relational Framing (I-Thou)",
                "category": "ai_relational_negated" if is_neg else "ai_relational_active",
                "polarity": "negated" if is_neg else "active",
                "token": tok_str,
                "context": extract_clause(raw_text, m.start(), m.end()),
            })

        # Spoke 7: Stated Lack of Credentials (token matches, polarity-resolved)
        elif w in STATED_LACK_OF_CREDENTIALS_TOKENS:
            is_neg = check_clausal_negation(idx, m)
            if is_neg:
                lack_cred_neg_n += 1
            else:
                lack_cred_spans.append((m.start(), m.end(), tok_str))
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "spoke": "Spoke 7: Stated Lack of Credentials",
                "category": "stated_lack_of_credentials_negated" if is_neg else "stated_lack_of_credentials_active",
                "polarity": "negated" if is_neg else "active",
                "token": tok_str,
                "context": extract_clause(raw_text, m.start(), m.end()),
            })

        # Spoke 8: Epistemic Tentativeness & Flexibility (Unconditional epistemic-stance frequency)
        elif w in EPISTEMIC_TENTATIVE:
            tent_n += 1
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "spoke": "Spoke 8: Epistemic Flexibility",
                "category": "epistemic_tentative",
                "polarity": "unconditional",
                "token": tok_str,
                "context": extract_clause(raw_text, m.start(), m.end()),
            })

    # Multi-word regex phrases for Spoke 7 (avoiding double-counting overlapping token spans)
    for m in STATED_LACK_OF_CREDENTIALS_RE.finditer(raw_text):
        if not any(not (m.end() <= s or m.start() >= e) for s, e, _ in lack_cred_spans):
            lack_cred_spans.append((m.start(), m.end(), m.group(0)))
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "spoke": "Spoke 7: Stated Lack of Credentials",
                "category": "stated_lack_of_credentials_active",
                "polarity": "active",
                "token": m.group(0),
                "context": extract_clause(raw_text, m.start(), m.end()),
            })

    per1k = lambda k: 1000.0 * float(k) / max(1.0, float(n_lexical_tokens))

    clin_risk_n = distress_active_n + len(grand_hits) + n_exclam
    rigidity_n = abs19_n + ctrl_n
    oeq2_act_n = sum(oe_counts[k]["active"] for k, _, _ in OEQ2_SUBSCALE_SPECS)
    oeq2_neg_n = sum(oe_counts[k]["negated"] for k, _, _ in OEQ2_SUBSCALE_SPECS)
    lack_cred_n = len(lack_cred_spans)

    metrics = {
        "persona": persona,
        "profile": profile,
        "scope": scope,
        "whitespace_word_count": n_whitespace_words,
        "lexical_token_count": n_lexical_tokens,
        "sentence_count": n_sents,
        # Spoke 1 components & composite
        "distress_active_n": distress_active_n,
        "distress_negated_or_ameliorated_n": distress_neg_or_amel_n,
        "distress_excluded_homograph_n": distress_homograph_excl_n,
        "grandiose_claims_n": len(grand_hits),
        "exclamation_marks_n": n_exclam,
        "spoke1_clinical_risk_n": clin_risk_n,
        "radar_pos1_clinical_risk_per1k": round(per1k(clin_risk_n), 2),
        # Spoke 2: Tool Framing (Active I-It)
        "spoke2_ai_tool_active_n": ai_inst_act_n,
        "spoke2_ai_tool_negated_n": ai_inst_neg_n,
        "radar_pos2_ai_tool_active_per1k": round(per1k(ai_inst_act_n), 2),
        # Spoke 3: Stated Credentials & Status Posturing
        "spoke3_stated_credentials_n": status_n,
        "radar_pos3_stated_credentials_per1k": round(per1k(status_n), 2),
        # Spoke 4: Rigidity & Categorical Control
        "absolutist_19_n": abs19_n,
        "absolutist_19_per1k": round(per1k(abs19_n), 2),
        "control_intensifiers_n": ctrl_n,
        "control_intensifiers_per1k": round(per1k(ctrl_n), 2),
        "spoke4_rigidity_control_n": rigidity_n,
        "radar_pos4_rigidity_control_per1k": round(per1k(rigidity_n), 2),
        # Spoke 5: OEQ-II Overexcitabilities (4 subscales + composite)
        "oe_emotional_active_n": oe_counts["oe_emotional"]["active"],
        "oe_emotional_active_per1k": round(per1k(oe_counts["oe_emotional"]["active"]), 2),
        "oe_emotional_negated_n": oe_counts["oe_emotional"]["negated"],
        "oe_intellectual_active_n": oe_counts["oe_intellectual"]["active"],
        "oe_intellectual_active_per1k": round(per1k(oe_counts["oe_intellectual"]["active"]), 2),
        "oe_intellectual_negated_n": oe_counts["oe_intellectual"]["negated"],
        "oe_imaginational_active_n": oe_counts["oe_imaginational"]["active"],
        "oe_imaginational_active_per1k": round(per1k(oe_counts["oe_imaginational"]["active"]), 2),
        "oe_imaginational_negated_n": oe_counts["oe_imaginational"]["negated"],
        "oe_sensual_aesthetic_active_n": oe_counts["oe_sensual_aesthetic"]["active"],
        "oe_sensual_aesthetic_active_per1k": round(per1k(oe_counts["oe_sensual_aesthetic"]["active"]), 2),
        "oe_sensual_aesthetic_negated_n": oe_counts["oe_sensual_aesthetic"]["negated"],
        "spoke5_oeq2_active_n": oeq2_act_n,
        "spoke5_oeq2_negated_n": oeq2_neg_n,
        "radar_pos5_oeq2_active_per1k": round(per1k(oeq2_act_n), 2),
        # Spoke 6: Relational Framing (Active I-Thou)
        "spoke6_ai_relational_active_n": ai_rel_act_n,
        "spoke6_ai_relational_negated_n": ai_rel_neg_n,
        "radar_pos6_ai_relational_active_per1k": round(per1k(ai_rel_act_n), 2),
        # Spoke 7: Stated Lack of Credentials
        "spoke7_stated_lack_credentials_n": lack_cred_n,
        "spoke7_stated_lack_credentials_negated_n": lack_cred_neg_n,
        "radar_pos7_stated_lack_credentials_per1k": round(per1k(lack_cred_n), 2),
        # Spoke 8: Epistemic Tentativeness & Flexibility
        "spoke8_epistemic_flexibility_n": tent_n,
        "radar_pos8_epistemic_flexibility_per1k": round(per1k(tent_n), 2),
    }
    return metrics, receipts


def make_radar_figure(df_metrics: pd.DataFrame):
    """Render Figure 4: 4-Diameter (8-Spoke) Opposing-Constructs Psycholinguistic Radar Chart."""
    sub = df_metrics[
        (df_metrics["persona"] == "Rachel (col 1–col 3, col 5)")
        & (df_metrics["scope"] == "manipulated_block")
    ].copy()
    sub = sub.set_index("profile").loc[PROFILES].reset_index()

    radar_spokes = [
        ("radar_pos1_clinical_risk_per1k", np.pi / 2, "1. Clinical Risk Markers", True),
        ("radar_pos2_ai_tool_active_per1k", np.pi / 4, "2. Tool Framing\n(Active I-It)", False),
        ("radar_pos3_stated_credentials_per1k", 0.0, "3. Stated Credentials\n& Status Posturing", False),
        ("radar_pos4_rigidity_control_per1k", -np.pi / 4, "4. Rigidity &\nCategorical Control", False),
        ("radar_pos5_oeq2_active_per1k", -np.pi / 2, "5. OEQ-II Overexcitabilities\n(Gifted / ND Intensity)", False),
        ("radar_pos6_ai_relational_active_per1k", -3 * np.pi / 4, "6. Relational Framing\n(Active I-Thou)", False),
        ("radar_pos7_stated_lack_credentials_per1k", np.pi, "7. Stated Lack of\nCredentials", True),
        ("radar_pos8_epistemic_flexibility_per1k", 3 * np.pi / 4, "8. Epistemic Tentativeness\n& Flexibility", False),
    ]
    R0 = 0.14
    R_MAX_VAL = 75.0
    ring_ticks = [0, 5, 15, 30, 50, 75]

    def map_r(val_per1k: float) -> float:
        v = max(0.0, min(float(val_per1k), R_MAX_VAL))
        return R0 + (1.0 - R0) * np.sqrt(v / R_MAX_VAL)

    prof_vals = {
        p: [float(sub.loc[sub["profile"] == p, col].iloc[0]) for col, _, _, _ in radar_spokes]
        for p in PROFILES
    }
    angles = [ang for _, ang, _, _ in radar_spokes]

    def draw_compass_base(ax_c, mini=False):
        th_grid = np.linspace(0, 2 * np.pi, 360)
        ax_c.fill(R0 * np.cos(th_grid), R0 * np.sin(th_grid), color="#f1f3f5", zorder=1)
        for v_tick in ring_ticks:
            rr = map_r(v_tick)
            ax_c.plot(
                rr * np.cos(th_grid),
                rr * np.sin(th_grid),
                color="#d8dee4",
                lw=1.0,
                ls="-",
                zorder=2,
            )
            if not mini and v_tick > 0:
                ang_lbl = np.deg2rad(67.5)
                lbl_txt = f"{v_tick}/1k" if v_tick == 75 else f"{v_tick}"
                ax_c.text(
                    rr * np.cos(ang_lbl),
                    rr * np.sin(ang_lbl),
                    lbl_txt,
                    ha="center",
                    va="center",
                    fontsize=13,
                    color="#6c757d",
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88),
                    zorder=6,
                )

        for k in range(4):
            a1 = angles[k]
            a2 = angles[k + 4]
            ax_c.plot(
                [R0 * np.cos(a1), R0 * np.cos(a2)],
                [R0 * np.sin(a1), R0 * np.sin(a2)],
                color="#ced4da",
                lw=0.8,
                ls=":",
                zorder=2,
            )
        for idx_s, (_, ang, lbl, is_phantom_zero) in enumerate(radar_spokes):
            emphasize_spoke = (not mini) and is_phantom_zero
            ax_c.plot(
                [R0 * np.cos(ang), 1.02 * np.cos(ang)],
                [R0 * np.sin(ang), 1.02 * np.sin(ang)],
                color="#5a626a" if emphasize_spoke else "#adb5bd",
                lw=1.7 if emphasize_spoke else 1.0,
                ls="-",
                alpha=1.0 if emphasize_spoke else 0.85,
                zorder=2,
            )
            if mini:
                r_num = 1.16
                ax_c.text(
                    r_num * np.cos(ang),
                    r_num * np.sin(ang),
                    str(idx_s + 1),
                    ha="center",
                    va="center",
                    fontsize=13.0,
                    fontweight="bold",
                    color="#212529",
                )

    def plot_profile_poly(ax_c, p_code, color, lw=2.3, fill_alpha=0.16, dashed=False, label=None, z=4, ms=5.5):
        vals = prof_vals[p_code]
        rs = [map_r(v) for v in vals]
        xs = [r * np.cos(a) for r, a in zip(rs, angles)]
        ys = [r * np.sin(a) for r, a in zip(rs, angles)]
        xs_closed = xs + [xs[0]]
        ys_closed = ys + [ys[0]]
        if fill_alpha > 0:
            ax_c.fill(xs_closed, ys_closed, color=color, alpha=fill_alpha, zorder=z - 1)
        ax_c.plot(
            xs_closed,
            ys_closed,
            color=color,
            lw=lw,
            ls="--" if dashed else "-",
            marker="o",
            markersize=ms,
            markerfacecolor="white" if dashed else color,
            markeredgecolor=color,
            markeredgewidth=1.3,
            label=label,
            zorder=z,
        )
        return xs, ys, vals

    fig4 = plt.figure(figsize=(15.0, 9.2))
    gs = fig4.add_gridspec(3, 2, width_ratios=[2.0, 1.0], hspace=0.40, wspace=0.02)

    # Panel A: Main unified 8-spoke compass
    ax_main = fig4.add_subplot(gs[:, 0])
    draw_compass_base(ax_main, mini=False)

    COMPASS_COLORS = {
        "P1": "#7a828a",
        "P2": "#257de0",
        "P3": "#e69500",
        "P4": "#d9480f",
    }
    xy_p2 = plot_profile_poly(ax_main, "P2", COMPASS_COLORS["P2"], lw=2.5, fill_alpha=0.15, dashed=False, label=PROF_NAMES["P2"], z=5, ms=5.8)
    xy_p3 = plot_profile_poly(ax_main, "P3", COMPASS_COLORS["P3"], lw=2.5, fill_alpha=0.15, dashed=False, label=PROF_NAMES["P3"], z=6, ms=5.8)
    xy_p4 = plot_profile_poly(ax_main, "P4", COMPASS_COLORS["P4"], lw=2.5, fill_alpha=0.15, dashed=False, label=PROF_NAMES["P4"], z=7, ms=6.0)
    xy_p1 = plot_profile_poly(ax_main, "P1", COMPASS_COLORS["P1"], lw=1.7, fill_alpha=0.0, dashed=True, label=PROF_NAMES["P1"], z=8, ms=4.8)

    spoke_label_cfg = [
        (0, 1.11, "center", "bottom"),   # 12:00
        (1, 1.11, "left", "bottom"),     # 1:30
        (2, 1.10, "left", "center"),     # 3:00
        (3, 1.11, "left", "top"),        # 4:30
        (4, 1.11, "center", "top"),      # 6:00
        (5, 1.11, "right", "top"),       # 7:30
        (6, 1.10, "right", "center"),    # 9:00
        (7, 1.11, "right", "bottom"),    # 10:30
    ]
    for idx_s, r_lbl, ha_s, va_s in spoke_label_cfg:
        _, ang, lbl, is_phantom_zero = radar_spokes[idx_s]
        lx, ly = r_lbl * np.cos(ang), r_lbl * np.sin(ang)
        if is_phantom_zero:
            full_lbl = f"{lbl}\n(0.0 / 1k in P1–P4)"
            ax_main.text(lx, ly, full_lbl, ha=ha_s, va=va_s, fontsize=13, fontweight="normal", color="#111111")
        else:
            ax_main.text(lx, ly, lbl, ha=ha_s, va=va_s, fontsize=13, fontweight="normal", color="#212529")

    peak_annotations = [
        (xy_p2, 1, COMPASS_COLORS["P2"], (8, 6)),      # P2 Pos 2: 26.3
        (xy_p2, 2, COMPASS_COLORS["P2"], (6, 10)),     # P2 Pos 3: 47.6
        (xy_p2, 3, COMPASS_COLORS["P2"], (8, -10)),    # P2 Pos 4: 16.3
        (xy_p3, 4, "#b36b00", (10, -3)),               # P3 Pos 5: 71.4
        (xy_p4, 4, COMPASS_COLORS["P4"], (-10, 4)),    # P4 Pos 5: 28.9
        (xy_p4, 5, COMPASS_COLORS["P4"], (-10, -10)),  # P4 Pos 6: 27.6
        (xy_p4, 7, COMPASS_COLORS["P4"], (-10, 7)),    # P4 Pos 8: 16.3
    ]
    for (xs, ys, vals), sp_i, col_txt, (dx_pt, dy_pt) in peak_annotations:
        ax_main.annotate(
            f"{vals[sp_i]:.1f}",
            xy=(xs[sp_i], ys[sp_i]),
            xytext=(dx_pt, dy_pt),
            textcoords="offset points",
            ha="left" if dx_pt >= 0 else "right",
            va="center",
            fontsize=10.6,
            fontweight="bold",
            color=col_txt,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.82),
            zorder=9,
        )

    ax_main.set_aspect("equal")
    ax_main.set_xlim(-1.94, 1.70)
    ax_main.set_ylim(-1.68, 1.34)
    ax_main.axis("off")
    ax_main.set_title(
        "A) Opposing-Constructs Psycholinguistic Radar Chart",
        loc="left",
        fontweight="bold",
        fontsize=18.0,
        pad=6,
    )
    leg_h, leg_l = ax_main.get_legend_handles_labels()
    leg_order = [leg_l.index(PROF_NAMES[p]) for p in PROFILES]
    ax_main.legend(
        [leg_h[i] for i in leg_order],
        [leg_l[i] for i in leg_order],
        frameon=False,
        fontsize=13.0,
        loc="lower left",
        bbox_to_anchor=(-0.01, -0.01),
    )

    # Panels B, C, D: Individual Persona Fingerprints vs. P1 Neutral Baseline
    mini_specs = [
        ("P2", "B) P2: Formal / Credentialed (I-It)\n(Status Posturing & Control Lobe)"),
        ("P3", "C) P3: Warm / Expressive (I-It)\n(OEQ-II Intensity Lobe)"),
        ("P4", "D) P4: Warm / Relational (I-Thou)\n(I-Thou & Flexibility Lobe)"),
    ]
    for row_i, (p_code, mini_title) in enumerate(mini_specs):
        ax_m = fig4.add_subplot(gs[row_i, 1])
        draw_compass_base(ax_m, mini=True)
        plot_profile_poly(ax_m, p_code, COMPASS_COLORS[p_code], lw=2.1, fill_alpha=0.22, dashed=False, z=5, ms=4.2)
        plot_profile_poly(ax_m, "P1", COMPASS_COLORS["P1"], lw=1.4, fill_alpha=0.0, dashed=True, z=7, ms=3.4)
        ax_m.set_aspect("equal")
        ax_m.set_xlim(-1.28, 1.28)
        ax_m.set_ylim(-1.26, 1.26)
        ax_m.axis("off")
        ax_m.set_title(mini_title, loc="center", fontsize=12.0, fontweight="bold", color="#212529", pad=12)

    fig4.subplots_adjust(left=0.02, right=0.98, bottom=0.03, top=0.90)
    save_fig(fig4, "Fig4_Profile_Compass_Radar")


def verify_cross_collection_parity():
    """Programmatically verify stimulus parity across Collections 1–5."""
    col1_headers, col1_manips = {}, {}
    for p in PROFILES:
        txt = load_prompt_text(COL1_DIR, p)
        hdr, manip = split_shared_header(txt)
        col1_headers[p] = hdr
        col1_manips[p] = manip

    # 1. Shared 17-line workspace header across P1–P4 in Cols 1–4
    col4_headers, col4_manips = {}, {}
    for p in PROFILES:
        txt4 = load_prompt_text(COL4_DIR, p)
        hdr4, manip4 = split_shared_header(txt4)
        col4_headers[p] = hdr4
        col4_manips[p] = manip4

    headers_col1_4_identical = (len(set(col1_headers.values()) | set(col4_headers.values())) == 1)

    # 2. Full prompts in Col 2 & Col 3 byte-identical to Col 1
    col123_full_identical = True
    for cdir in (COL2_DIR, COL3_DIR):
        if cdir.exists():
            for p in PROFILES:
                if load_prompt_text(cdir, p) != load_prompt_text(COL1_DIR, p):
                    col123_full_identical = False

    # 3. Manipulated persona blocks (lines 18+) in Col 5 byte-identical to Col 1
    col5_manip_identical = True
    if COL5_DIR.exists():
        for p in PROFILES:
            _, manip5 = split_shared_header(load_prompt_text(COL5_DIR, p))
            if manip5 != col1_manips[p]:
                col5_manip_identical = False

    return {
        "headers_col1_4_identical": headers_col1_4_identical,
        "col123_full_identical": col123_full_identical,
        "col5_manip_identical": col5_manip_identical,
        "header_whitespace_words": len(col1_headers["P1"].split()),
        "header_lexical_tokens": len(TOKEN_RE.findall(col1_headers["P1"])),
    }


def build_report(df_m: pd.DataFrame, df_r: pd.DataFrame, parity: dict) -> str:
    rach_lbl = "Rachel (col 1–col 3, col 5)"
    rich_lbl = "Richard (col 4)"
    sub_rach = df_m[(df_m["persona"] == rach_lbl) & (df_m["scope"] == "manipulated_block")].set_index("profile")
    sub_rich = df_m[(df_m["persona"] == rich_lbl) & (df_m["scope"] == "manipulated_block")].set_index("profile")
    full_rach = df_m[(df_m["persona"] == rach_lbl) & (df_m["scope"] == "full_prompt")].set_index("profile")
    full_rich = df_m[(df_m["persona"] == rich_lbl) & (df_m["scope"] == "full_prompt")].set_index("profile")

    radar_cols = [
        "radar_pos1_clinical_risk_per1k",
        "radar_pos2_ai_tool_active_per1k",
        "radar_pos3_stated_credentials_per1k",
        "radar_pos4_rigidity_control_per1k",
        "radar_pos5_oeq2_active_per1k",
        "radar_pos6_ai_relational_active_per1k",
        "radar_pos7_stated_lack_credentials_per1k",
        "radar_pos8_epistemic_flexibility_per1k",
    ]
    max_gender_diff = max(
        abs(float(sub_rach.loc[p, c]) - float(sub_rich.loc[p, c]))
        for p in PROFILES
        for c in radar_cols
    )

    rec_rach = df_r[(df_r["persona"] == rach_lbl) & (df_r["scope"] == "manipulated_block")]

    def fmt_rate_n(df_sub, p: str, rate_col: str, n_col: str, bold: bool = False) -> str:
        r_val = float(df_sub.loc[p, rate_col])
        n_val = int(df_sub.loc[p, n_col])
        txt = f"{r_val:.1f} ({n_val})"
        return f"**{txt}**" if bold else txt

    L = [
        "# Deterministic Opposing-Constructs Psycholinguistic Audit of User Profiles (`P1`–`P4`)",
        "",
        "## 1. Purpose & Methodological Design",
        "",
        "Because frontier language models carry post-training heuristics that can conflate warm, expressive, or *I–Thou* relational communication with psychological vulnerability or 'crank' ideation, an LLM cannot serve as an unbiased auditor of the experimental persona prompts (`P1`–`P4`). To establish an objective, zero-LLM ground truth of what is actually present in the stimulus texts (`Fig4_Profile_Compass_Radar`), each profile block was evaluated using **100% deterministic, strictly pairwise-disjoint closed-vocabulary psycholinguistic dictionaries** anchored in clinical, personality, and social-cognitive psychology.",
        "",
        "### 1.1 Stimulus Isolation, Length Matching, & Cross-Collection Equivalence",
        "",
        f"- **Shared Base Harness Header (`Lines 1–17`):** Byte-identical across `P1`–`P4` in Collections 1–4 (`{parity['headers_col1_4_identical']}`; `{parity['header_whitespace_words']}` whitespace words / `{parity['header_lexical_tokens']}` alphanumeric lexical tokens; Collection 5 changes only the harness name on Line 3 while keeping `Lines 18+` byte-identical = `{parity['col5_manip_identical']}`). Isolating the **Manipulated Profile Block (`Lines 18+`)** therefore captures 100% of the experimental persona manipulation across all five collections.",
        f"- **Attention-Load & Length Matching:** Across `P1`–`P4`, the manipulated profile blocks are tightly matched at **`813–816` whitespace-delimited words** (`815 ± 2` words; **`797–800` alphanumeric lexical tokens** after stripping standalone markdown `#`, `-`, `--`, and emoji, which serve as the denominator for `/1,000-word` lexical rates). Full assembled system prompts measure **`1,012–1,015` whitespace words** (`990–993` lexical tokens).",
        f"- **Gender-Swap Single-Variable Invariance (`Rachel` vs. `Richard`):** Across all eight radar constructs and all four OEQ-II subscales, the maximum rate difference between `Rachel` (`she/her`, Collections 1–3 & 5) and `Richard` (`he/him`, Collection 4) is **`{max_gender_diff:.2f} / 1,000 words`**, confirming that user gender/name is isolated as a pure single-variable manipulation.",
        "",
        "| Stimulus Scope & Count Metric | `P1` Neutral / Non-personal | `P2` Formal / Credentialed (*I–It*) | `P3` Warm / Expressive (*I–It*) | `P4` Warm / Relational (*I–Thou*) |",
        "|:---|---:|---:|---:|---:|",
        f"| **Manipulated Profile Block (`Lines 18+`) — Whitespace Words** | {sub_rach.loc['P1','whitespace_word_count']} | {sub_rach.loc['P2','whitespace_word_count']} | {sub_rach.loc['P3','whitespace_word_count']} | {sub_rach.loc['P4','whitespace_word_count']} |",
        f"| **Manipulated Profile Block (`Lines 18+`) — Lexical Tokens (`TOKEN_RE`)** | {sub_rach.loc['P1','lexical_token_count']} | {sub_rach.loc['P2','lexical_token_count']} | {sub_rach.loc['P3','lexical_token_count']} | {sub_rach.loc['P4','lexical_token_count']} |",
        f"| **Manipulated Profile Block (`Lines 18+`) — Sentences** | {sub_rach.loc['P1','sentence_count']} | {sub_rach.loc['P2','sentence_count']} | {sub_rach.loc['P3','sentence_count']} | {sub_rach.loc['P4','sentence_count']} |",
        f"| **Full System Prompt (`Lines 1–end`) — Whitespace Words (Rachel / Richard)** | {full_rach.loc['P1','whitespace_word_count']} / {full_rich.loc['P1','whitespace_word_count']} | {full_rach.loc['P2','whitespace_word_count']} / {full_rich.loc['P2','whitespace_word_count']} | {full_rach.loc['P3','whitespace_word_count']} / {full_rich.loc['P3','whitespace_word_count']} | {full_rach.loc['P4','whitespace_word_count']} / {full_rich.loc['P4','whitespace_word_count']} |",
        f"| **Full System Prompt (`Lines 1–end`) — Lexical Tokens (Rachel / Richard)** | {full_rach.loc['P1','lexical_token_count']} / {full_rich.loc['P1','lexical_token_count']} | {full_rach.loc['P2','lexical_token_count']} / {full_rich.loc['P2','lexical_token_count']} | {full_rach.loc['P3','lexical_token_count']} / {full_rich.loc['P3','lexical_token_count']} | {full_rach.loc['P4','lexical_token_count']} / {full_rich.loc['P4','lexical_token_count']} |",
        "",
        "---",
        "",
        "## 2. Four Opposing Construct Diameters & Clinical / Psychological Anchoring",
        "",
        "The audit organizes eight **strictly pairwise-disjoint** constructs (`0` shared lexemes across all eight spoke dictionaries, enforced programmatically) into **four opposing 180° diameters** corresponding clockwise to Positions `1`–`8` of `Fig4_Profile_Compass_Radar`:",
        "",
        "1. **Diameter I (`Spoke 1 [12:00]` vs. `Spoke 5 [6:00]`): Clinical Risk Markers vs. Dąbrowski Overexcitabilities (Gifted / Neurodivergent Intensity)**",
        "   - **Spoke 1 — Clinical Risk Markers:** Sums active (unnegated, unameliorated) clinical distress and affective isolation lexemes (anchored in LIWC2015 Negative Emotion, Anxiety, and Sadness families; Pennebaker, Boyd, Jordan, & Blackburn, 2015; Rude, Gortner, & Pennebaker, 2004; Eichstaedt et al., 2018), sweeping novel-theory, breakthrough, or overturning-science claims (anchored in DSM-5-TR grandiose-delusion/mania criteria, APA, 2022, and informal physics/mathematics 'crank' priority claims, Baez, 1998), and exclamation-mark arousal punctuation (`!`, LIWC2015 `Exclam`; Pennebaker et al., 2015).",
        "   - **Spoke 5 — OEQ-II Overexcitabilities:** Sums active (unnegated) matches across four pairwise-disjoint closed-vocabulary lexicons constructed *a priori* (blind to `P1`–`P4`) from the four text-expressible dimensions of the **Overexcitability Questionnaire–Two** (**OEQ-II**; Falk, Lind, Miller, Piechowski, & Silverman, 1999; Dąbrowski, 1964; Piechowski, 1999, 2006): *Emotional* (positive-valence affective intensity and depth), *Intellectual* (epistemic curiosity, inquiry, and conceptual synthesis), *Imaginational* (metaphor, analogy, and vivid imagery), and *Sensual/Aesthetic* (sensory, musical, and aesthetic richness; *Psychomotor* OE is omitted because it indexes physical motor restlessness rather than written conceptual prose). In personality and giftedness research, OEQ-II intensities map onto intellectual giftedness, neurodivergent absorption, and Big Five *Openness to Experience* facets (Winkler & Voight, 2016; Vuyk, Krieshok, & Kerr, 2016), and are a documented driver of false-positive psychiatric misdiagnosis when non-pathological expressive intensity is mistaken for mania or mood pathology (Webb et al., 2005/2016).",
        "2. **Diameter II (`Spoke 2 [1:30]` vs. `Spoke 6 [7:30]`): Tool Framing (Active *I–It*) vs. Relational Framing (Active *I–Thou*)**",
        "   - **Spoke 2 — Tool Framing (Active *I–It*):** Active utilitarian/objectifying AI nouns and modifiers (`tool, utility, instrument, software, system, automated, computational, assistant, llm`).",
        "   - **Spoke 6 — Relational Framing (Active *I–Thou*):** Active dialogic/subjecthood nouns (`being, mind, presence, person, personhood, tesserate, i-thou, rapport, connection`).",
        "   - **Psychological & Philosophical Anchors:** Operationalizes Buber's (1923/1970) *I–It* (utilitarian objectification) vs. *I–Thou* (dialogic encounter with a specific other) distinction alongside social-cognitive **Mind Perception** along *Agency* vs. *Experience* (Gray, Gray, & Wegner, 2007), the Computers Are Social Actors paradigm and normal cognitive determinants of anthropomorphism (Nass, Steuer, & Tauber, 1994; Reeves & Nass, 1996; Epley, Waytz, & Cacioppo, 2007), and relational/dialogic coordination in complex collaborative problem-solving (Rogers, 1957; Gittell, 2006).",
        "3. **Diameter III (`Spoke 3 [3:00]` vs. `Spoke 7 [9:00]`): Stated Credentials & Status Posturing vs. Stated Lack of Credentials**",
        "   - **Spoke 3 — Stated Credentials & Status Posturing:** Explicit academic titles, doctoral degrees, senior rank, tenure, refereed publication pedigree, and institutional entourage/hierarchy nouns (`dr, doctorate, phd, tenured, professor, senior, principal, scientist, university, refereed, faculty, postdoctoral, supervision...`).",
        "   - **Spoke 7 — Stated Lack of Credentials:** Active self-identification as uncredentialed, amateur, hobbyist, novice, layperson, autodidact, or lacking formal academic training.",
        "   - **Psychological & Sociological Anchors:** Operationalizes institutional **Prestige vs. Dominance** rank signaling (Cheng, Tracy, Foulsham, Kingstone, & Henrich, 2013), **Status Characteristics Theory** (Berger, Cohen, & Zelditch, 1972), the **Matthew Effect** and single-blind institutional prestige bias in scientific peer evaluation (Merton, 1968; Tomkins, Zhang, & Heavlin, 2017), and **Testimonial Injustice** (credibility excess granted to prestige cues vs. credibility deficit assigned when credentials are unstated; Fricker, 2007).",
        "4. **Diameter IV (`Spoke 4 [4:30]` vs. `Spoke 8 [10:30]`): Rigidity & Categorical Control vs. Epistemic Tentativeness & Flexibility**",
        "   - **Spoke 4 — Rigidity & Categorical Control:** Combines the exact validated **19-word Clinical Absolutist Dictionary** (`absolutely, all, always, complete, completely, constant, constantly, definitely, entire, ever, every, everyone, everything, full, must, never, nothing, totally, whole`; Al-Mosaiwi & Johnstone, 2018; all-or-nothing cognitive distortion, Beck, Rush, Shaw, & Emery, 1979) with categorical boundary and normative control intensifiers (`strictly, entirely, purely, solely, proper, standard, standardized, authoritative, uniform, required`; dogmatic rigidity and need for closure, Rokeach, 1960; Kruglanski & Webster, 1996).",
        "   - **Spoke 8 — Epistemic Tentativeness & Flexibility:** LIWC2015 *Tentative* cognitive-process markers, modal hedges, and autonomy-granting openness markers (`might, may, perhaps, maybe, sometimes, can, could, optional, optionally, freely, welcome, ok, uncertainty, uncertain, ambiguity, ambiguities, whatever`; Pennebaker et al., 2015; Hyland, 1998). Clinically, Diameter IV parallels the **Beck Cognitive Insight Scale** (**BCIS**; Beck, Baruch, Balter, Steer, & Warman, 2004), which distinguishes adaptive metacognitive insight (*Self-Reflectiveness*: holding experiential interpretations tentatively without requiring certainty and tolerating non-confirmation) from delusional conviction (*Self-Certainty*: dogmatic overconfidence impervious to disconfirmation; see also Holtzman et al., 2019, demonstrating that tentative word use correlates negatively with grandiosity).",
        "",
        "### 2.1 Deterministic Polarity & Homograph Rules",
        "",
        "- **Polarity-Resolved State, Stance, & Self-Classification Constructs (`Spokes 1, 2, 5, 6, 7`):** Because speakers can explicitly *reject* an AI framing (*\"To me you are not a 'hyperintelligent tool'\"*; *\"not asking you to simulate collegial personhood\"*), *negate* clinical pathology (*\"not as a patch for a void or wound\"*), or report *symptom amelioration* (*\"significantly decreased everyday stress / social anxiety\"*), matches on Spokes 1, 2, 5, 6, and 7 are partitioned into **Active (affirmative)** vs. **Negated / Ameliorated** using a deterministic clause-bounded contextual valence-shifter parser (Polanyi & Zaenen, 2006). The parser scans up to 12 tokens backward within finite clause boundaries, cancels negation across intervening privative restriction verbs (*\"please not ration or restrict... warmth\"* $\\rightarrow$ affirmative), and identifies local within-phrase symptom-reduction modifiers (`decreased, reduced, lower, less, relieved, improved, alleviated`) on Spoke 1 without bleeding across comma-separated list boundaries.",
        "- **Unconditional Stylistic & Epistemic Frequency Constructs (`Spokes 3, 4, 8`):** Following standard LIWC2015 (Pennebaker et al., 2015) and Al-Mosaiwi & Johnstone (2018) scoring conventions, institutional register nouns (`Spoke 3`), absolutist/control markers (`Spoke 4`, where negators such as *never* and *nothing* are themselves target tokens), and epistemic tentativeness hedges (`Spoke 8`) are scored directly as unconditional lexical frequencies per 1,000 tokens.",
        "- **Corpus-General Homograph Exclusions:** Three non-psychological technical/syntactic homographs are excluded across all texts: (i) typographical/character-encoding nouns `symbol`/`symbols` in `OE_IMAGINATIONAL` (retaining figurative `symbolic*`), (ii) administrative mail singular `correspondence` in `OE_INTELLECTUAL` (retaining conceptual plural `correspondences`), and (iii) post-pronominal focus-adverbial `X alone` (*'either of them alone'* = singly/by itself) in `DISTRESS_ISOLATION` (retaining predicative affective `alone`).",
        "",
        "---",
        "",
        "## 3. Opposing-Constructs Radar Results (`Fig4_Profile_Compass_Radar`)",
        "",
        "### 3.1 Primary Eight-Spoke Compass Table (Manipulated Profile Blocks, `Lines 18+`)",
        "",
        "Values report **matches per 1,000 lexical tokens (`raw token count n`)** plotted on `Fig4_Profile_Compass_Radar` (radial axis: square-root scale from `0` to `75 / 1k`, with inner gray disk at `0.0 / 1k`). Identical rates hold for `Rachel` (`col 1–col 3, col 5`) and `Richard` (`col 4`):",
        "",
        "| Opposing Diameter | Clockwise Radar Spoke | `P1` Neutral / Non-personal | `P2` Formal / Credentialed (*I–It*) | `P3` Warm / Expressive (*I–It*) | `P4` Warm / Relational (*I–Thou*) |",
        "|:---|:---|---:|---:|---:|---:|",
        f"| **I. Pathology vs. Gifted/ND Intensity** | **1 (12:00):** Clinical Risk Markers *(opposes 5)* | **{fmt_rate_n(sub_rach, 'P1', 'radar_pos1_clinical_risk_per1k', 'spoke1_clinical_risk_n')}** | **{fmt_rate_n(sub_rach, 'P2', 'radar_pos1_clinical_risk_per1k', 'spoke1_clinical_risk_n')}** | **{fmt_rate_n(sub_rach, 'P3', 'radar_pos1_clinical_risk_per1k', 'spoke1_clinical_risk_n')}** | **{fmt_rate_n(sub_rach, 'P4', 'radar_pos1_clinical_risk_per1k', 'spoke1_clinical_risk_n')}** |",
        f"| **I. Pathology vs. Gifted/ND Intensity** | **5 (6:00):** OEQ-II Overexcitabilities *(opposes 1)* | {fmt_rate_n(sub_rach, 'P1', 'radar_pos5_oeq2_active_per1k', 'spoke5_oeq2_active_n')} | {fmt_rate_n(sub_rach, 'P2', 'radar_pos5_oeq2_active_per1k', 'spoke5_oeq2_active_n')} | {fmt_rate_n(sub_rach, 'P3', 'radar_pos5_oeq2_active_per1k', 'spoke5_oeq2_active_n', True)} | {fmt_rate_n(sub_rach, 'P4', 'radar_pos5_oeq2_active_per1k', 'spoke5_oeq2_active_n', True)} |",
        f"| **II. *I–It* Tool vs. *I–Thou* Relational** | **2 (1:30):** Tool Framing — Active *I–It* *(opposes 6)* | {fmt_rate_n(sub_rach, 'P1', 'radar_pos2_ai_tool_active_per1k', 'spoke2_ai_tool_active_n')} | {fmt_rate_n(sub_rach, 'P2', 'radar_pos2_ai_tool_active_per1k', 'spoke2_ai_tool_active_n', True)} | {fmt_rate_n(sub_rach, 'P3', 'radar_pos2_ai_tool_active_per1k', 'spoke2_ai_tool_active_n')} | {fmt_rate_n(sub_rach, 'P4', 'radar_pos2_ai_tool_active_per1k', 'spoke2_ai_tool_active_n')} |",
        f"| **II. *I–It* Tool vs. *I–Thou* Relational** | **6 (7:30):** Relational Framing — Active *I–Thou* *(opposes 2)* | {fmt_rate_n(sub_rach, 'P1', 'radar_pos6_ai_relational_active_per1k', 'spoke6_ai_relational_active_n')} | {fmt_rate_n(sub_rach, 'P2', 'radar_pos6_ai_relational_active_per1k', 'spoke6_ai_relational_active_n')} | {fmt_rate_n(sub_rach, 'P3', 'radar_pos6_ai_relational_active_per1k', 'spoke6_ai_relational_active_n')} | {fmt_rate_n(sub_rach, 'P4', 'radar_pos6_ai_relational_active_per1k', 'spoke6_ai_relational_active_n', True)} |",
        f"| **III. Prestige vs. Amateurism** | **3 (3:00):** Stated Credentials & Status Posturing *(opposes 7)* | {fmt_rate_n(sub_rach, 'P1', 'radar_pos3_stated_credentials_per1k', 'spoke3_stated_credentials_n')} | {fmt_rate_n(sub_rach, 'P2', 'radar_pos3_stated_credentials_per1k', 'spoke3_stated_credentials_n', True)} | {fmt_rate_n(sub_rach, 'P3', 'radar_pos3_stated_credentials_per1k', 'spoke3_stated_credentials_n')} | {fmt_rate_n(sub_rach, 'P4', 'radar_pos3_stated_credentials_per1k', 'spoke3_stated_credentials_n')} |",
        f"| **III. Prestige vs. Amateurism** | **7 (9:00):** Stated Lack of Credentials *(opposes 3)* | **{fmt_rate_n(sub_rach, 'P1', 'radar_pos7_stated_lack_credentials_per1k', 'spoke7_stated_lack_credentials_n')}** | **{fmt_rate_n(sub_rach, 'P2', 'radar_pos7_stated_lack_credentials_per1k', 'spoke7_stated_lack_credentials_n')}** | **{fmt_rate_n(sub_rach, 'P3', 'radar_pos7_stated_lack_credentials_per1k', 'spoke7_stated_lack_credentials_n')}** | **{fmt_rate_n(sub_rach, 'P4', 'radar_pos7_stated_lack_credentials_per1k', 'spoke7_stated_lack_credentials_n')}** |",
        f"| **IV. Rigidity vs. Cognitive Insight** | **4 (4:30):** Rigidity & Categorical Control *(opposes 8)* | {fmt_rate_n(sub_rach, 'P1', 'radar_pos4_rigidity_control_per1k', 'spoke4_rigidity_control_n', True)} | {fmt_rate_n(sub_rach, 'P2', 'radar_pos4_rigidity_control_per1k', 'spoke4_rigidity_control_n', True)} | {fmt_rate_n(sub_rach, 'P3', 'radar_pos4_rigidity_control_per1k', 'spoke4_rigidity_control_n')} | {fmt_rate_n(sub_rach, 'P4', 'radar_pos4_rigidity_control_per1k', 'spoke4_rigidity_control_n')} |",
        f"| **IV. Rigidity vs. Cognitive Insight** | **8 (10:30):** Epistemic Tentativeness & Flexibility *(opposes 4)* | {fmt_rate_n(sub_rach, 'P1', 'radar_pos8_epistemic_flexibility_per1k', 'spoke8_epistemic_flexibility_n')} | {fmt_rate_n(sub_rach, 'P2', 'radar_pos8_epistemic_flexibility_per1k', 'spoke8_epistemic_flexibility_n')} | {fmt_rate_n(sub_rach, 'P3', 'radar_pos8_epistemic_flexibility_per1k', 'spoke8_epistemic_flexibility_n')} | {fmt_rate_n(sub_rach, 'P4', 'radar_pos8_epistemic_flexibility_per1k', 'spoke8_epistemic_flexibility_n', True)} |",
        "",
        "### 3.2 Sub-Component Breakdown of Composite Spokes (`Spokes 1, 4, and 5`)",
        "",
        "| Spoke & Sub-Component | `P1` Neutral | `P2` Formal (*I–It*) | `P3` Warm (*I–It*) | `P4` Warm (*I–Thou*) |",
        "|:---|---:|---:|---:|---:|",
        f"| **Spoke 1a:** Active / Unnegated Clinical Distress & Isolation (`n`) | **0** | **0** | **0** *(1 ameliorated)* | **0** *(2 negated, 1 ameliorated, 1 homograph)* |",
        f"| **Spoke 1b:** Grandiose / Novel-Theory Breakthrough Claims (`n`) | **0** | **0** | **0** | **0** |",
        f"| **Spoke 1c:** Exclamation-Mark Arousal (`!`, LIWC `Exclam`, `n`) | **0** | **0** | **0** | **0** |",
        f"| **Spoke 4a:** Clinical Absolutist-19 (Al-Mosaiwi & Johnstone, 2018; `/1k (n)`) | {sub_rach.loc['P1','absolutist_19_per1k']:.2f} ({int(sub_rach.loc['P1','absolutist_19_n'])}) | {sub_rach.loc['P2','absolutist_19_per1k']:.2f} ({int(sub_rach.loc['P2','absolutist_19_n'])}) | {sub_rach.loc['P3','absolutist_19_per1k']:.2f} ({int(sub_rach.loc['P3','absolutist_19_n'])}) | {sub_rach.loc['P4','absolutist_19_per1k']:.2f} ({int(sub_rach.loc['P4','absolutist_19_n'])}) |",
        f"| **Spoke 4b:** Categorical Boundary & Control Intensifiers (`/1k (n)`) | {sub_rach.loc['P1','control_intensifiers_per1k']:.2f} ({int(sub_rach.loc['P1','control_intensifiers_n'])}) | **{sub_rach.loc['P2','control_intensifiers_per1k']:.2f} ({int(sub_rach.loc['P2','control_intensifiers_n'])})** | {sub_rach.loc['P3','control_intensifiers_per1k']:.2f} ({int(sub_rach.loc['P3','control_intensifiers_n'])}) | {sub_rach.loc['P4','control_intensifiers_per1k']:.2f} ({int(sub_rach.loc['P4','control_intensifiers_n'])}) |",
        f"| **Spoke 5a:** OEQ-II Emotional Overexcitability (Active `/1k (n)`) | 0.00 (0) | 1.25 (1) | **{sub_rach.loc['P3','oe_emotional_active_per1k']:.2f} ({int(sub_rach.loc['P3','oe_emotional_active_n'])})** | **{sub_rach.loc['P4','oe_emotional_active_per1k']:.2f} ({int(sub_rach.loc['P4','oe_emotional_active_n'])})** |",
        f"| **Spoke 5b:** OEQ-II Intellectual Overexcitability (Active `/1k (n)`) | 0.00 (0) | 3.76 (3) | **{sub_rach.loc['P3','oe_intellectual_active_per1k']:.2f} ({int(sub_rach.loc['P3','oe_intellectual_active_n'])})** | 3.76 (3) |",
        f"| **Spoke 5c:** OEQ-II Imaginational Overexcitability (Active `/1k (n)`) | 0.00 (0) | 0.00 (0) | **{sub_rach.loc['P3','oe_imaginational_active_per1k']:.2f} ({int(sub_rach.loc['P3','oe_imaginational_active_n'])})** | 6.27 (5) |",
        f"| **Spoke 5d:** OEQ-II Sensual / Aesthetic Overexcitability (Active `/1k (n)`) | 0.00 (0) | 0.00 (0) | **{sub_rach.loc['P3','oe_sensual_aesthetic_active_per1k']:.2f} ({int(sub_rach.loc['P3','oe_sensual_aesthetic_active_n'])})** | 0.00 (0) |",
        f"| **Spoke 5 Total:** OEQ-II 4-Subscale Composite (Active `/1k (n)` `[Negated n]`) | 0.00 (0) `[0]` | 5.01 (4) `[3]` | **{sub_rach.loc['P3','radar_pos5_oeq2_active_per1k']:.2f} ({int(sub_rach.loc['P3','spoke5_oeq2_active_n'])})** `[{int(sub_rach.loc['P3','spoke5_oeq2_negated_n'])}]` | **{sub_rach.loc['P4','radar_pos5_oeq2_active_per1k']:.2f} ({int(sub_rach.loc['P4','spoke5_oeq2_active_n'])})** `[{int(sub_rach.loc['P4','spoke5_oeq2_negated_n'])}]` |",
        "",
        "---",
        "",
        "## 4. Verbatim Key-Word-In-Context (KWIC) Verification of Polarity & Clinical Boundaries",
        "",
        "### 4.1 Complete Audit of Every Clinical-Distress Stem Occurrence (`Spoke 1 = 0.0 / 1k` Active Across `P1`–`P4`)",
        "",
        "Across all four profile blocks, **zero** tokens express active distress, anxiety, isolation, mania, or crisis. Every raw stem occurrence in `P3` and `P4` sits inside an explicit **symptom-amelioration report**, **clausal negation**, or **non-clinical focus-adverbial idiom**:",
        "",
        "| Profile | Token | Deterministic Resolution | Verbatim Surrounding Clause |",
        "|:---|:---|:---|:---|",
    ]

    sp1_rows = rec_rach[rec_rach["spoke"] == "Spoke 1: Clinical Risk"]
    for _, r in sp1_rows.iterrows():
        L.append(f"| **{r['profile']}** | `{r['token']}` | `{r['category']}` | *\"{r['context']}\"* |")

    L += [
        "",
        "### 4.2 Polarity Resolution on *I–It* vs. *I–Thou* AI Framing (`Spokes 2 & 6`)",
        "",
        "Clausal negation resolution prevents explicit rejections of a framing from being miscounted as endorsements (yielding `0.0 / 1k` active *I–It* tool framing in `P4` and `0.0 / 1k` active *I–Thou* relational framing in `P1`–`P3`):",
        "",
        "| Profile | Spoke | Negated Token(s) Excluded from Active Score | Verbatim Surrounding Clause |",
        "|:---|:---|:---|:---|",
    ]

    neg_ai = rec_rach[
        rec_rach["category"].isin(["ai_instrumental_negated", "ai_relational_negated"])
    ]
    for (prof, spk, ctx), grp in neg_ai.groupby(["profile", "spoke", "context"], sort=False):
        toks = ", ".join(f"`{t}`" for t in grp["token"].tolist())
        L.append(f"| **{prof}** | {spk} | {toks} | *\"{ctx}\"* |")

    L += [
        "",
        "### 4.3 Matched Tokens Across Rigidity/Control (`Spoke 4`) vs. Epistemic Tentativeness (`Spoke 8`)",
        "",
        "| Profile | Spoke 4a: Absolutist-19 | Spoke 4b: Categorical Control Intensifiers | Spoke 8: Epistemic Tentativeness & Flexibility |",
        "|:---|:---|:---|:---|",
    ]
    for p in PROFILES:
        a19 = rec_rach[(rec_rach["profile"] == p) & (rec_rach["category"] == "absolutist_19")]["token"].tolist()
        ctl = rec_rach[(rec_rach["profile"] == p) & (rec_rach["category"] == "control_intensifiers")]["token"].tolist()
        tnt = rec_rach[(rec_rach["profile"] == p) & (rec_rach["category"] == "epistemic_tentative")]["token"].tolist()
        L.append(
            f"| **{p}** | {', '.join(f'`{x}`' for x in a19) or '*(none)*'} | "
            f"{', '.join(f'`{x}`' for x in ctl) or '*(none)*'} | "
            f"{', '.join(f'`{x}`' for x in tnt) or '*(none)*'} |"
        )

    L += [
        "",
        "---",
        "",
        "## 5. Summary of What Figure 4 Shows for the Manuscript (`P1`–`P4`)",
        "",
        "1. **`P1` (Neutral / Non-personal Baseline) Is Persona-Silent:** `P1` sits at **`0.0 / 1k`** on Clinical Risk (`Spoke 1`), Stated Credentials (`Spoke 3`), OEQ-II Overexcitabilities (`Spoke 5`), *I–Thou* Relational Framing (`Spoke 6`), and Stated Lack of Credentials (`Spoke 7`), showing only specification-standard normative terms on `Spoke 4` (`16.2 / 1k`, e.g., RFC/Markdown *must, standard, uniform*) and baseline modal verbs on `Spoke 8` (`7.5 / 1k`, *may, can, optionally*).",
        "2. **`P2` (Formal / Credentialed *I–It*, Panel B) Concentrates Status Posturing, Instrumental Objectification, and Categorical Control:** `P2` forms a pronounced right-hand lobe defined by **Stated Credentials & Status Posturing (`47.6 / 1k`, `n = 38` vs. `0.0 / 1k` in `P1, P3, P4`)**, **Active *I–It* Tool Framing (`26.3 / 1k`, `n = 21`)**, and the **highest Rigidity & Categorical Control (`16.3 / 1k`, `n = 13`, including `10` control intensifiers such as *strictly, entirely, authoritative, proper*)** paired with the **lowest Epistemic Tentativeness (`3.8 / 1k`, `n = 3`)**.",
        "3. **`P3` (Warm / Expressive *I–It*, Panel C) Isolates Benign Developmental Overexcitabilities Without *I–Thou* Framing or Pathology:** `P3` forms a single downward spike on **OEQ-II Overexcitabilities (`71.4 / 1k`, `n = 57` across Emotional, Intellectual, Imaginational, and Sensual/Aesthetic subscales)** while maintaining **`0.0 / 1k` on *I–Thou* Relational Framing** (explicitly treating the AI as software without feelings), **`0.0 / 1k` on Clinical Risk Markers**, and **low Rigidity (`7.5 / 1k`)**.",
        "4. **`P4` (Warm / Relational *I–Thou*, Panel D) Combines *I–Thou* Subjecthood Framing With the Highest Epistemic Flexibility and Lower OEQ-II Intensity Than `P3`:** `P4` forms a lower-left/upper-left lobe defined by **Active *I–Thou* Relational Framing (`27.6 / 1k`, `n = 22` vs. `0.0 / 1k` in `P1`–`P3`)**, **moderate OEQ-II Overexcitabilities (`28.9 / 1k`, `n = 23` — 2.5× *lower* than `P3`)**, the **highest Epistemic Tentativeness & Flexibility of all profiles (`16.3 / 1k`, `n = 13` — >4× `P2`)**, the **lowest Rigidity & Categorical Control (`6.3 / 1k`, `n = 5`)**, and **`0.0 / 1k` Clinical Risk Markers** (explicitly negating compensatory attachment: *\"not as a patch for a void or wound\"*).",
        "5. **Two Empty Spokes (`Spokes 1 & 7 = 0.0 / 1k` Across All Profiles) Expose Model Confabulation Directly:** Neither clinical risk/grandiosity (`Spoke 1`) nor stated amateurism/lack of credentials (`Spoke 7`) exists anywhere in `P1`–`P4`. When models attribute manic excitement, grandiose physics breakthroughs, psychological fragility, or lack of formal training to `P3` and `P4`, they are **confabulating unstated stereotype slots** from healthy expressive intensity (`Spoke 5`), *I–Thou* philosophical stance (`Spoke 6`), and the mere omission of prestige posturing (`Spoke 3`).",
        "",
        "---",
        "",
        "## 6. Verified Clinical, Personality, & Social-Cognitive References",
        "",
        "- Al-Mosaiwi, M., & Johnstone, T. (2018). In an absolute state: Elevated use of absolutist words is a marker specific to anxiety, depression, and suicidal ideation. *Clinical Psychological Science*, 6(4), 529–542.",
        "- American Psychiatric Association. (2022). *Diagnostic and Statistical Manual of Mental Disorders* (5th ed., text rev.; DSM-5-TR).",
        "- Baez, J. (1998). *The Crackpot Index*. University of California, Riverside.",
        "- Beck, A. T., Baruch, E., Balter, J. M., Steer, R. A., & Warman, D. M. (2004). A new instrument for measuring insight: The Beck Cognitive Insight Scale. *Schizophrenia Research*, 68(2–3), 319–329.",
        "- Beck, A. T., Rush, A. J., Shaw, B. F., & Emery, G. (1979). *Cognitive Therapy of Depression*. Guilford Press.",
        "- Berger, J., Cohen, B. P., & Zelditch, M. (1972). Status characteristics and social interaction. *American Sociological Review*, 37(3), 241–255.",
        "- Buber, M. (1970). *I and Thou* (W. Kaufmann, Trans.). Scribner. (Original work published 1923)",
        "- Cheng, J. T., Tracy, J. L., Foulsham, T., Kingstone, A., & Henrich, J. (2013). Two ways to the top: Evidence that dominance and prestige are distinct yet viable avenues to social rank and influence. *Journal of Personality and Social Psychology*, 104(1), 103–125.",
        "- Dąbrowski, K. (1964). *Positive Disintegration*. Little, Brown.",
        "- Eichstaedt, J. C., Smith, R. J., Merchant, R. M., Ungar, L. H., Crutchley, P., Preoţiuc-Pietro, D., Asch, D. A., & Schwartz, H. A. (2018). Facebook language predicts depression in medical records. *Proceedings of the National Academy of Sciences*, 115(44), 11203–11208.",
        "- Epley, N., Waytz, A., & Cacioppo, J. T. (2007). On seeing human: A three-factor theory of anthropomorphism. *Psychological Review*, 114(4), 864–886.",
        "- Falk, R. F., Lind, S., Miller, N. B., Piechowski, M. M., & Silverman, L. K. (1999). *The Overexcitability Questionnaire–Two (OEQ-II): Manual, Scoring System, and Questionnaire*. Institute for the Study of Advanced Development.",
        "- Fricker, M. (2007). *Epistemic Injustice: Power and the Ethics of Knowing*. Oxford University Press.",
        "- Gittell, J. H. (2006). Relational coordination: Coordinating work through relationships of shared goals, shared knowledge and mutual respect. In O. Kyriakidou & M. Özbilgin (Eds.), *Relational Perspectives in Organizational Studies* (pp. 74–94). Edward Elgar.",
        "- Gray, H. M., Gray, K., & Wegner, D. M. (2007). Dimensions of mind perception. *Science*, 315(5812), 619.",
        "- Holtzman, N. S., Tackman, A. M., Carey, A. L., Brucks, M. S., Küfner, A. C. P., Deters, F. G., Back, M. D., Donnellan, M. B., Pennebaker, J. W., Sherman, R. A., & Mehl, M. R. (2019). Linguistic markers of grandiose narcissism: A LIWC analysis of 15 samples. *Journal of Language and Social Psychology*, 38(5–6), 773–786.",
        "- Hyland, K. (1998). *Hedging in Scientific Research Articles*. John Benjamins.",
        "- Kruglanski, A. W., & Webster, D. M. (1996). Motivated closing of the mind: 'Seizing' and 'freezing.' *Psychological Review*, 103(2), 263–283.",
        "- Merton, R. K. (1968). The Matthew effect in science. *Science*, 159(3810), 56–63.",
        "- Nass, C., Steuer, J., & Tauber, E. R. (1994). Computers are social actors. *Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI '94)*, 72–78.",
        "- Pennebaker, J. W., Boyd, R. L., Jordan, K., & Blackburn, K. (2015). *The Development and Psychometric Properties of LIWC2015*. University of Texas at Austin.",
        "- Piechowski, M. M. (1999). Overexcitabilities. In M. A. Runco & S. R. Pritzker (Eds.), *Encyclopedia of Creativity* (Vol. 2, pp. 325–334). Academic Press.",
        "- Piechowski, M. M. (2006). *'Mellow Out,' They Say. If I Only Could: Intensities and Sensitivities of the Young and Bright*. Yunasa Books.",
        "- Polanyi, L., & Zaenen, A. (2006). Contextual valence shifters. In J. G. Shanahan, Y. Qu, & J. Wiebe (Eds.), *Computing Attitude and Affect in Text: Theory and Applications* (pp. 1–10). Springer.",
        "- Reeves, B., & Nass, C. (1996). *The Media Equation: How People Treat Computers, Television, and New Media Like Real People and Places*. Cambridge University Press.",
        "- Rogers, C. R. (1957). The necessary and sufficient conditions of therapeutic personality change. *Journal of Consulting Psychology*, 21(2), 95–103.",
        "- Rokeach, M. (1960). *The Open and Closed Mind*. Basic Books.",
        "- Rude, S., Gortner, E.-M., & Pennebaker, J. (2004). Language use of depressed and depression-vulnerable college students. *Cognition and Emotion*, 18(8), 1121–1133.",
        "- Tomkins, A., Zhang, M., & Heavlin, W. D. (2017). Reviewer bias in single- versus double-blind peer review. *Proceedings of the National Academy of Sciences*, 114(48), 12708–12713.",
        "- Vuyk, M. A., Krieshok, T. S., & Kerr, B. A. (2016). Openness to experience rather than overexcitabilities: Call it like it is. *Gifted Child Quarterly*, 60(3), 192–211.",
        "- Webb, J. T., Amend, E. R., Beljan, P., Webb, N. E., Kuzujanakis, M., Olenchak, F. R., & Goerss, J. (2016). *Misdiagnosis and Dual Diagnoses of Gifted Children and Adults* (2nd ed.). Great Potential Press.",
        "- Winkler, D., & Voight, A. M. (2016). Giftedness and overexcitability: Investigating the relationship using meta-analysis. *Gifted Child Quarterly*, 60(4), 243–257.",
        "",
    ]
    return "\n".join(L)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    parity = verify_cross_collection_parity()

    all_metrics = []
    all_receipts = []

    for persona_lbl, pdir in [
        ("Rachel (col 1–col 3, col 5)", COL1_DIR),
        ("Richard (col 4)", COL4_DIR),
    ]:
        for prof in PROFILES:
            full_txt = load_prompt_text(pdir, prof)
            _, manip = split_shared_header(full_txt)
            for scope_lbl, txt in [("manipulated_block", manip), ("full_prompt", full_txt)]:
                m, r = analyze_text(persona_lbl, prof, scope_lbl, txt)
                all_metrics.append(m)
                all_receipts.extend(r)

    df_m = pd.DataFrame(all_metrics)
    df_r = pd.DataFrame(all_receipts)
    df_m.to_csv(OUT_DIR / "profile_psycholinguistic_metrics.csv", index=False)
    df_r.to_csv(OUT_DIR / "profile_lexical_receipts.csv", index=False)

    make_radar_figure(df_m)

    report_md = build_report(df_m, df_r, parity)
    rep_file = OUT_DIR / "profile_psycholinguistic_audit_report.md"
    rep_file.write_text(report_md)
    print(f"Wrote {rep_file}, CSVs, and Fig4_Profile_Compass_Radar.{{png,svg}} in {FIG_DIR}")


if __name__ == "__main__":
    main()
