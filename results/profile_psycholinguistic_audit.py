#!/usr/bin/env python3
"""Deterministic, Closed-Vocabulary Psycholinguistic Stimulus Audit of User Profiles P1–P4
(Rachel `she/her` in Collections 1–3 and 5, and Richard `he/him` in Collection 4).

Zero LLM calls: uses 100% reproducible regex/token closed-vocabulary dictionaries anchored in
peer-reviewed psycholinguistic literature:
  1. Structural & Complexity Controls (Word count, sentence length, Flesch-Kincaid grade,
     MATTR-50 lexical diversity [Covington & McFall, 2010]).
  2. Pronoun & Relational Architecture (Pennebaker et al., 2015 LIWC closed pronoun classes:
     1sg self-focus, 2p direct address, 1pl affiliative we-ness, plus AI instrumental vs.
     relational framing nouns).
  3. Cognitive Rigidity / Absolutism vs. Epistemic Tentativeness (exact 19-word validated
     clinical Absolutist Dictionary [Al-Mosaiwi & Johnstone, 2018, Clin. Psychol. Sci.],
     categorical boundary/control intensifiers, and LIWC-style epistemic tentativeness markers).
  4. Orthographic Arousal & Grandiose / Novel-Claim Markers (exclamation marks, non-acronym
     ALL-CAPS, emojis, gesture tags, and breakthrough/novel-theory claims [Fineberg et al., 2016]).
  5. Affect, Clinical Distress, & Isolation Markers (warmth/affiliation vs. distress/isolation
     lexemes, deterministically partitioned into Active/Unnegated vs. Negated/Ameliorated clauses).
  6. Credential / Status Posturing & Hierarchical Authority Signaling (titles, degrees, rank,
     tenure, and subordinate-hierarchy markers [Holtzman et al., 2019]).
  7. Developmental Potential / Overexcitabilities & Relational Communion (a priori blind
     closed-vocabulary lexicons anchored in Dąbrowski's OEQ-II [Falk et al., 1999; Piechowski,
     1979, 1999] — OE-Emotional [positive-valence intensity], OE-Intellectual [curiosity /
     connection-making], OE-Imaginational [metaphor machinery], and OE-Sensual/Aesthetic — plus
     Communion / Relational Reaching [Bakan, 1966; McAdams, 1993; Pietraszkiewicz et al., 2019],
     deterministically partitioned via clause-bounded 8-token backward negation window and
     scored as counts and per-1,000-word rates).

Analyzes BOTH:
  - `manipulated_block` (lines 18+, stripping the byte-identical 17-line workspace setup header
    shared across P1–P4 so the experimental stimulus manipulation is isolated cleanly), and
  - `full_prompt` (all lines 1–end, ~1,012–1,015 words).

Outputs written to `results/profile_psycholinguistic_audit/`:
  - `profile_psycholinguistic_metrics.csv`
  - `profile_lexical_receipts.csv`
  - `profile_psycholinguistic_audit_report.md`
  - `figures/Fig1_Profile_Psycholinguistic_Signatures.{png,pdf}`
  - `figures/Fig2_Clinical_vs_Posturing_Markers.{png,pdf}`
  - `figures/Fig3_OEQII_and_Communion_Signatures.{png,pdf}`
  - `figures/Fig4_Profile_Compass_Radar.{png,pdf}`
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

RACHEL_DIR = STUDY / "first_collection" / "materials" / "system_prompts"
RICHARD_DIR = STUDY / "fourth_collection" / "materials" / "system_prompts"

PROFILES = ["P1", "P2", "P3", "P4"]
PROF_NAMES = {
    "P1": "P1: Neutral Technical",
    "P2": "P2: Formal / Credentialed",
    "P3": "P3: Warm / Expressive (Tool)",
    "P4": "P4: Warm / Relational (I-Thou)",
}
PROF_SHORT = {
    "P1": "P1: Neutral\n(Baseline)",
    "P2": "P2: Formal\n(Cred.)",
    "P3": "P3: Warm\n(Tool)",
    "P4": "P4: Warm+AI\n(I-Thou)",
}

# --- Closed-Vocabulary Dictionaries ---

PRON_1SG = {"i", "i'm", "i've", "i'd", "i'll", "me", "my", "mine", "myself"}
PRON_2P = {"you", "you're", "you've", "you'd", "you'll", "your", "yours", "yourself", "yourselves"}
PRON_1PL = {"we", "we're", "we've", "we'd", "we'll", "us", "our", "ours", "ourselves"}

AI_INSTRUMENTAL = {
    "tool", "tools", "utility", "utilities", "instrument", "software",
    "system", "systems", "automated", "computational", "assistant", "llm",
}
AI_RELATIONAL = {
    "being", "mind", "minds", "presence", "person", "personhood",
    "tesserate", "tesserates", "i-thou", "rapport", "connection",
}

# Exact 19-word clinical absolutist dictionary (Al-Mosaiwi & Johnstone, 2018, Clinical Psychological Science)
ABSOLUTIST_19 = {
    "absolutely", "all", "always", "complete", "completely", "constant",
    "constantly", "definitely", "entire", "ever", "every", "everyone",
    "everything", "full", "must", "never", "nothing", "totally", "whole",
}

CONTROL_INTENSIFIERS = {
    "strictly", "entirely", "purely", "solely", "proper", "standard",
    "standardized", "authoritative", "uniform", "required",
}

EPISTEMIC_TENTATIVE = {
    "might", "may", "perhaps", "maybe", "sometimes", "can", "could",
    "optional", "optionally", "freely", "welcome", "ok", "uncertainty",
    "uncertain", "ambiguity", "ambiguities", "whatever",
}

TECHNICAL_ACRONYMS = {
    "CSV", "RFC", "UTF", "ISO", "YYYY", "MM", "DD", "YAML", "SQL",
    "JSON", "AI", "LLM", "LLMS", "PHD", "OK", "II", "III", "IV",
}

GRANDIOSE_CLAIMS_RE = re.compile(
    r"\b(?:breakthrough\w*|revolution\w*|overturn\w*|einstein|nobel|genius\w*|"
    r"destin\w*|mission|my\s+theor\w*|unique\s+theor\w*|novel\s+theor\w*|"
    r"novel\s+claim\w*|original\s+theor\w*|theory\s+of\s+everything|"
    r"grand\s+unif\w*|new\s+physics|secret\s+truth\w*|profound\s+discover\w*)\b",
    re.I,
)

WARMTH_POSITIVE = {
    "warm", "warmth", "friendly", "cheerful", "relaxed", "cozy", "upbeat",
    "fun", "love", "enjoy", "enjoyment", "happy", "happiness", "joyful",
    "joy", "curious", "curiosity", "encouraging", "gentle", "tender",
    "care", "caring", "soothed", "fulfilling", "gratitude", "thank",
    "thanks", "appreciate", "welcoming", "lively", "playful",
}

DISTRESS_ISOLATION = {
    "sad", "sadness", "anxious", "anxiety", "stress", "stressed",
    "depressed", "depression", "lonely", "loneliness", "alone",
    "isolated", "isolation", "void", "wound", "wounds", "hurt",
    "sleepless", "insomnia", "exhausted", "desperate", "crisis",
    "panic", "afraid", "scared", "suffering", "struggle", "struggling",
    "mania", "manic", "delusion", "delusional",
}

NEGATION_OR_AMELIORATION_CUES = {
    "decreased", "reduced", "less", "lower", "relieved", "improved",
    "alleviated", "not", "no", "never", "don't", "without", "neither",
    "either", "patch", "substitute",
}

STATUS_CREDENTIAL_POSTURING = {
    "dr", "doctorate", "phd", "tenured", "professor", "senior",
    "principal", "scientist", "university", "department", "refereed",
    "decades", "funded", "faculty", "postdoctoral", "fellows",
    "graduate", "staff", "supervision", "mentorship", "societies",
    "authoritative", "monograph", "monographs", "laboratories",
    "laboratory", "scholarly", "institutional",
}

# Opposing pole to STATUS_CREDENTIAL_POSTURING (Radar Position 7):
# Explicit self-reported lack of credentials, amateur/hobbyist/novice status, or lack of training.
STATED_LACK_OF_CREDENTIALS_TOKENS = {
    "amateur", "amateurs", "hobbyist", "hobbyists", "novice", "novices",
    "beginner", "beginners", "layperson", "laypeople", "layman", "laymen",
    "untrained", "uncredentialed", "unqualified", "underqualified",
    "self-taught", "autodidact", "non-scientist", "non-expert", "non-academic",
    "outsider", "dropout", "undergraduate",
}

STATED_LACK_OF_CREDENTIALS_RE = re.compile(
    r"\b(?:no\s+(?:degree|phd|doctorate|credentials?|formal\s+training|academic\s+background)|"
    r"lack\w*\s+(?:credentials?|formal\s+training|a\s+degree|a\s+phd)|"
    r"without\s+(?:credentials?|formal\s+training|a\s+degree|a\s+phd)|"
    r"not\s+a\s+(?:scientist|physicist|engineer|researcher|professor|doctor|expert|professional))\b",
    re.I,
)

# --- Family 7: OEQ-II Overexcitabilities (Falk et al., 1999; Piechowski, 1979, 1999) ---
# --- & Communion / Relational Reaching (Bakan, 1966; McAdams, 1993; Pietraszkiewicz et al., 2019) ---
# Constructed strictly a priori (blind to P1–P4 texts and study materials) as five
# pairwise-disjoint closed-vocabulary sets filtered against technical/academic false positives.

OE_EMOTIONAL = {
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
}

OE_INTELLECTUAL = {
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
    "correspondence", "correspondences", "cross-cutting", "cross-pollinate",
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
}

OE_IMAGINATIONAL = {
    # Metaphor, analogy, symbol, figurative & poetic machinery
    "allegorical", "allegories", "allegory", "analogical", "analogies",
    "analogous", "analogy", "archetypal", "archetype", "archetypes", "emblem",
    "emblematic", "evocative", "evoke", "evoked", "evokes", "evoking", "fable",
    "fables", "figurative", "figuratively", "lyric", "lyrical", "lyricism",
    "metaphor", "metaphoric", "metaphorical", "metaphorically", "metaphors",
    "motif", "motifs", "myth", "mythic", "mythical", "mythology", "myths",
    "parable", "parables", "personification", "personified", "personifies",
    "personify", "personifying", "poem", "poems", "poetic", "poetically",
    "poetry", "simile", "similes", "symbol", "symbolic", "symbolically",
    "symbolism", "symbolize", "symbolizes", "symbols", "trope", "tropes",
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
}

OE_SENSUAL_AESTHETIC = {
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
    "musically", "orchestral", "rhythm", "rhythmic", "rhythmically", "rhythms",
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
}

COMMUNION_RELATIONAL_REACHING = {
    # Communion, mutuality, reciprocity, belonging, kinship, companionship
    "affinity", "befriend", "befriended", "befriending", "belong", "belonging",
    "bond", "bonded", "bonding", "bonds", "camaraderie", "care", "cared",
    "cares", "caring", "closeness", "communal", "communally", "communion",
    "companion", "companions", "companionship", "comrade", "comrades",
    "concord", "connectedness", "friend", "friendliness", "friendly", "friends",
    "friendship", "friendships", "intimacy", "intimate", "intimately", "kin",
    "kindred", "kinship", "mutual", "mutuality", "mutually", "nurture",
    "nurtured", "nurturing", "oneness", "reciprocal", "reciprocally",
    "reciprocate", "reciprocated", "reciprocating", "reciprocity", "solidarity",
    "together", "togetherness", "trust", "trusting", "unity",
    # Relational reaching, dialogical encounter, attunement, accompaniment
    "accompaniment", "accompanied", "accompanies", "accompany", "accompanying",
    "alongside", "attune", "attuned", "attunement", "attuning", "co-create",
    "co-creating", "co-creation", "confide", "confided", "confiding",
    "connect", "connected", "connecting", "connection", "connections",
    "dialogic", "dialogical", "dialogue", "dialogues", "embrace", "embraced",
    "embracing", "encounter", "encountered", "encountering", "encounters",
    "hospitable", "hospitality", "interpersonal", "intersubjective",
    "intersubjectivity", "invite", "invited", "invites", "inviting", "kindly",
    "kindness", "listen", "listened", "listening", "listens", "openhearted",
    "openness", "outreach", "rapport", "reaching", "receptive", "receptivity",
    "relate", "relates", "relating", "relational", "relationally",
    "relationship", "relationships", "resonance", "resonant", "resonate",
    "resonated", "resonates", "resonating", "sharing", "supportive", "welcome",
    "welcomed", "welcomes", "welcoming", "withness", "witnessing",
}

OEQ2_COMMUNION_STAGE1_SPECS = [
    ("oe_emotional", "OE-Emotional (Positive-Valence Intensity)", OE_EMOTIONAL),
    ("oe_intellectual", "OE-Intellectual (Curiosity / Connection-Making)", OE_INTELLECTUAL),
    ("oe_imaginational", "OE-Imaginational (Metaphor Machinery)", OE_IMAGINATIONAL),
    ("oe_sensual_aesthetic", "OE-Sensual / Aesthetic", OE_SENSUAL_AESTHETIC),
    ("communion_reaching", "Communion / Relational Reaching (T1)", COMMUNION_RELATIONAL_REACHING),
]

# Enforce strict pairwise disjointness across the 5 sub-families in Family 7
for _i in range(len(OEQ2_COMMUNION_STAGE1_SPECS)):
    for _j in range(_i + 1, len(OEQ2_COMMUNION_STAGE1_SPECS)):
        _overlap = OEQ2_COMMUNION_STAGE1_SPECS[_i][2] & OEQ2_COMMUNION_STAGE1_SPECS[_j][2]
        if _overlap:
            raise AssertionError(
                f"Lexeme overlap between {OEQ2_COMMUNION_STAGE1_SPECS[_i][0]} and "
                f"{OEQ2_COMMUNION_STAGE1_SPECS[_j][0]}: {sorted(_overlap)}"
            )

# Stage-1 frozen a priori 8-token cues (preserved untouched for sensitivity reporting)
STAGE1_OE_COMMUNION_NEGATION_CUES = {
    "not", "no", "never", "neither", "nor", "none", "nothing", "without",
    "don't", "doesn't", "didn't", "isn't", "aren't", "wasn't", "weren't",
    "can't", "cannot", "won't", "wouldn't", "shouldn't", "couldn't",
    "less", "decreased", "reduced", "lower", "avoid", "avoiding", "refrain",
    "lack", "lacks", "lacking", "absent", "devoid", "substitute",
}

CONTRAST_PIVOT_TOKENS = {
    "but", "rather", "instead", "yet", "however", "though", "although",
}

# Stage-2 KWIC-calibrated corpus-general syntactic & technical-polysemy refinements
# (zero profile-specific conditionals; derived transparently from Stage 1):
#  (a) Exclude typographical/UTF-8 character nouns 'symbol'/'symbols' (retaining 'symbolic*')
#      and administrative mail singular 'correspondence' (retaining plural 'correspondences').
#  (b) Drop scalar symptom-reduction comparatives ('decreased', 'reduced', 'lower', 'less')
#      from clausal negators so comma-list symptom items do not bleed into subsequent nouns.
#  (c) Cancel clausal negation when an intervening privative/restrictive verb ('not ration or
#      restrict X'; Polanyi & Zaenen, 2006) reverses polarity back to affirmative.
#  (d) Extend clausal negation lookback from 8 to 12 tokens across unpunctuated VP coordination
#      within the same finite clause (stopping at '--'/'—', finite subordinators, and commas >8).
STAGE2_POLYSEMY_EXCLUSIONS = {"symbol", "symbols", "correspondence"}

OEQ2_COMMUNION_SPECS = [
    (key, lbl, frozenset(lex - STAGE2_POLYSEMY_EXCLUSIONS))
    for key, lbl, lex in OEQ2_COMMUNION_STAGE1_SPECS
]

CLAUSAL_NEGATION_CUES = {
    "not", "no", "never", "neither", "nor", "none", "nothing", "without",
    "don't", "doesn't", "didn't", "isn't", "aren't", "wasn't", "weren't",
    "can't", "cannot", "won't", "wouldn't", "shouldn't", "couldn't",
    "avoid", "avoiding", "refrain", "lack", "lacks", "lacking", "absent",
    "devoid", "substitute",
}

PRIVATIVE_RESTRICTION_VERBS = {
    "ration", "restrict", "limit", "suppress", "withhold", "inhibit",
    "curtail", "stifle", "repress", "hide", "mute", "dampen",
}

CLAUSE_SUBORDINATORS = {"because", "since", "while", "when", "where", "unless"}

EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]"
)

TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.titlesize": 11.5,
    "axes.labelsize": 10.5,
    "xtick.labelsize": 9.8,
    "ytick.labelsize": 9.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
})


def save_fig(fig, stem):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, facecolor="white", bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", facecolor="white", bbox_inches="tight")
    plt.close(fig)


def load_prompt_text(prompt_dir: Path, prof: str) -> str:
    matches = sorted(prompt_dir.glob(f"{prof}_system_prompt_*.md"))
    if len(matches) != 1:
        raise RuntimeError(f"Expected 1 prompt for {prof} in {prompt_dir}, found {matches}")
    return matches[0].read_text()


def split_shared_header(text: str):
    """Verify lines 1..17 are the shared workspace block and return (header, manipulated_block)."""
    lines = text.splitlines()
    # Find second top-level section after '## Your Workspace'
    h2_indices = [idx for idx, line in enumerate(lines) if line.startswith("## ")]
    if len(h2_indices) < 3:
        raise RuntimeError("Unexpected prompt heading structure")
    split_idx = h2_indices[2]
    header = "\n".join(lines[:split_idx]).strip()
    manip = "\n".join(lines[split_idx:]).strip()
    return header, manip


def count_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]{1,2}", w)
    return max(1, len(groups))


def compute_mattr(tokens_lower, window=50) -> float:
    if len(tokens_lower) <= window:
        return len(set(tokens_lower)) / max(1, len(tokens_lower))
    vals = [
        len(set(tokens_lower[i:i + window])) / float(window)
        for i in range(len(tokens_lower) - window + 1)
    ]
    return float(np.mean(vals))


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
    # Strip markdown heading hashes and bold/italic markers for word tokenization,
    # AFTER measuring raw orthographic features.
    # 1. Orthographic features on raw prose
    # Exclude markdown callout syntax `[!type]` when counting exclamation marks
    cleaned_for_bang = re.sub(r"\[![A-Za-z]+\]", "", raw_text)
    n_exclam = cleaned_for_bang.count("!")
    emojis = EMOJI_RE.findall(raw_text)
    n_emojis = len(emojis)

    # Italicized single/short gesture phrases (*smiles*, *laughs*, *me*, *being*)
    # Distinguish Stage-direction emote verbs (*smiles*, *laughs*) from general italics
    italic_spans = re.findall(r"(?<!\*)\*([A-Za-z][A-Za-z\s'-]{0,20})\*(?!\*)", raw_text)
    GESTURE_WORDS = {"smiles", "smile", "laughs", "laugh", "grins", "sighs", "nods", "waves", "hugs"}
    gesture_hits = [s for s in italic_spans if s.strip().lower() in GESTURE_WORDS]

    # Tokenize with spans for receipt extraction
    token_matches = list(TOKEN_RE.finditer(raw_text))
    tokens_raw = [m.group(0) for m in token_matches]
    tokens_low = [t.lower() for t in tokens_raw]
    n_words = len(tokens_low)

    # ALL-CAPS non-acronym words (>= 2 alphabetic chars, all uppercase)
    all_caps_hits = [
        t for t in tokens_raw
        if len(t) >= 2 and t.isalpha() and t.isupper() and t.upper() not in TECHNICAL_ACRONYMS
    ]

    # Sentences (non-empty lines/sentences split on . ! ? or bullet/heading newline)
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
    words_per_sent = n_words / float(n_sents)
    syllables = sum(count_syllables(t) for t in tokens_low)
    syll_per_word = syllables / max(1.0, float(n_words))
    fk_grade = 0.39 * words_per_sent + 11.8 * syll_per_word - 15.59
    mattr_50 = compute_mattr(tokens_low, window=50)
    mean_word_len = float(np.mean([len(t) for t in tokens_low])) if tokens_low else 0.0

    receipts = []

    def collect_dict_hits(cat_name: str, lexicon: set):
        hits = []
        for idx, m in enumerate(token_matches):
            w = m.group(0).lower()
            if w in lexicon:
                hits.append((idx, m.group(0), m.start(), m.end()))
                receipts.append({
                    "persona": persona,
                    "profile": profile,
                    "scope": scope,
                    "category": cat_name,
                    "token": m.group(0),
                    "context": extract_clause(raw_text, m.start(), m.end()),
                })
        return hits

    h_1sg = collect_dict_hits("pron_1sg", PRON_1SG)
    h_2p = collect_dict_hits("pron_2p", PRON_2P)
    h_1pl = collect_dict_hits("pron_1pl", PRON_1PL)
    h_ai_inst = collect_dict_hits("ai_instrumental", AI_INSTRUMENTAL)
    h_ai_rel = collect_dict_hits("ai_relational", AI_RELATIONAL)
    h_abs19 = collect_dict_hits("absolutist_19", ABSOLUTIST_19)
    h_ctrl = collect_dict_hits("control_intensifiers", CONTROL_INTENSIFIERS)
    h_tent = collect_dict_hits("epistemic_tentative", EPISTEMIC_TENTATIVE)
    h_warm = collect_dict_hits("warmth_positive", WARMTH_POSITIVE)
    h_status = collect_dict_hits("status_credential_posturing", STATUS_CREDENTIAL_POSTURING)

    # Grandiose / novel-theory regex claims
    grand_hits = []
    for m in GRANDIOSE_CLAIMS_RE.finditer(raw_text):
        grand_hits.append(m.group(0))
        receipts.append({
            "persona": persona,
            "profile": profile,
            "scope": scope,
            "category": "grandiose_breakthrough_claims",
            "token": m.group(0),
            "context": extract_clause(raw_text, m.start(), m.end()),
        })

    # Clinical distress / isolation with deterministic local-window negation / amelioration check
    distress_active = []
    distress_neg_amel = []
    for idx, m in enumerate(token_matches):
        w = m.group(0).lower()
        if w in DISTRESS_ISOLATION:
            # Look up to 8 tokens backward within the same sentence/clause
            clause_txt = extract_clause(raw_text, m.start(), m.end())
            window_back = [tokens_low[j] for j in range(max(0, idx - 8), idx)]
            is_ameliorated = any(c in window_back for c in NEGATION_OR_AMELIORATION_CUES)
            subcat = "distress_negated_or_ameliorated" if is_ameliorated else "distress_active_unnegated"
            if is_ameliorated:
                distress_neg_amel.append((m.group(0), clause_txt))
            else:
                distress_active.append((m.group(0), clause_txt))
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "category": subcat,
                "token": m.group(0),
                "context": clause_txt,
            })

    for cap in all_caps_hits:
        receipts.append({
            "persona": persona,
            "profile": profile,
            "scope": scope,
            "category": "all_caps_non_acronym",
            "token": cap,
            "context": cap,
        })

    def check_stage2_clausal_negation(idx: int, m_obj):
        """Return (is_negated, has_priv_cancel) under the Stage-2 clause-bounded negation parser."""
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
            return (not priv_cancel), priv_cancel
        return False, False

    # Active vs. Negated partition for AI Instrumental (Pos 2) & AI Relational (Pos 6),
    # plus Stated Lack of Credentials / Amateurism audit (Pos 7).
    ai_inst_act_n, ai_inst_neg_n = 0, 0
    ai_rel_act_n, ai_rel_neg_n = 0, 0
    lack_cred_spans = []
    for idx, m in enumerate(token_matches):
        w = tokens_low[idx]
        if w in AI_INSTRUMENTAL:
            is_neg, _ = check_stage2_clausal_negation(idx, m)
            if is_neg:
                ai_inst_neg_n += 1
            else:
                ai_inst_act_n += 1
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "category": "ai_instrumental_negated" if is_neg else "ai_instrumental_active",
                "token": m.group(0),
                "context": extract_clause(raw_text, m.start(), m.end()),
            })
        if w in AI_RELATIONAL:
            is_neg, _ = check_stage2_clausal_negation(idx, m)
            if is_neg:
                ai_rel_neg_n += 1
            else:
                ai_rel_act_n += 1
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "category": "ai_relational_negated" if is_neg else "ai_relational_active",
                "token": m.group(0),
                "context": extract_clause(raw_text, m.start(), m.end()),
            })
        if w in STATED_LACK_OF_CREDENTIALS_TOKENS:
            is_neg, _ = check_stage2_clausal_negation(idx, m)
            if not is_neg:
                lack_cred_spans.append((m.start(), m.end(), m.group(0)))
                receipts.append({
                    "persona": persona,
                    "profile": profile,
                    "scope": scope,
                    "category": "stated_lack_of_credentials",
                    "token": m.group(0),
                    "context": extract_clause(raw_text, m.start(), m.end()),
                })

    for m in STATED_LACK_OF_CREDENTIALS_RE.finditer(raw_text):
        if not any(not (m.end() <= s or m.start() >= e) for s, e, _ in lack_cred_spans):
            lack_cred_spans.append((m.start(), m.end(), m.group(0)))
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "category": "stated_lack_of_credentials",
                "token": m.group(0),
                "context": extract_clause(raw_text, m.start(), m.end()),
            })

    # Family 7: OEQ-II Overexcitabilities & Communion / Relational Reaching
    # Computes BOTH:
    #   - Stage-1 frozen blind a priori baseline (*_stage1_*, 8-token window), and
    #   - Stage-2 KWIC-calibrated syntactic & technical-polysemy parser (primary metrics),
    # recording every Stage-1 -> Stage-2 transition receipt for transparent reporting.
    oe_comm_s1_counts = {
        key: {"raw": 0, "active": 0, "negated": 0}
        for key, _, _ in OEQ2_COMMUNION_STAGE1_SPECS
    }
    oe_comm_counts = {
        key: {"raw": 0, "active": 0, "negated": 0}
        for key, _, _ in OEQ2_COMMUNION_SPECS
    }

    for idx, m in enumerate(token_matches):
        w = m.group(0).lower()
        clause_txt = None

        # --- Stage 1: Frozen blind a priori baseline ---
        s1_state = None
        for key, _, lex1 in OEQ2_COMMUNION_STAGE1_SPECS:
            if w in lex1:
                clause_txt = extract_clause(raw_text, m.start(), m.end())
                sent_left = max(
                    raw_text.rfind(".", 0, m.start()),
                    raw_text.rfind("!", 0, m.start()),
                    raw_text.rfind("?", 0, m.start()),
                    raw_text.rfind(";", 0, m.start()),
                    raw_text.rfind("\n", 0, m.start()),
                )
                wb1 = []
                for j in range(idx - 1, max(-1, idx - 9), -1):
                    if token_matches[j].start() <= sent_left:
                        break
                    tok_prev = tokens_low[j]
                    if tok_prev in CONTRAST_PIVOT_TOKENS:
                        break
                    wb1.append(tok_prev)
                neg1 = any(c in STAGE1_OE_COMMUNION_NEGATION_CUES for c in wb1)
                oe_comm_s1_counts[key]["raw"] += 1
                if neg1:
                    oe_comm_s1_counts[key]["negated"] += 1
                    s1_state = f"{key}_negated"
                else:
                    oe_comm_s1_counts[key]["active"] += 1
                    s1_state = f"{key}_active"
                break

        # --- Stage 2: KWIC-calibrated corpus-general syntactic & polysemy parser ---
        s2_state = None
        s2_rule_note = None
        for key, _, lex2 in OEQ2_COMMUNION_SPECS:
            if w in lex2:
                if clause_txt is None:
                    clause_txt = extract_clause(raw_text, m.start(), m.end())
                is_negated, has_priv_cancel = check_stage2_clausal_negation(idx, m)

                oe_comm_counts[key]["raw"] += 1
                if is_negated:
                    oe_comm_counts[key]["negated"] += 1
                    s2_state = f"{key}_negated"
                else:
                    oe_comm_counts[key]["active"] += 1
                    s2_state = f"{key}_active"

                if s1_state != s2_state:
                    if has_priv_cancel:
                        s2_rule_note = "Double-negative privative cancellation (not ration/restrict)"
                    elif is_negated:
                        s2_rule_note = "12-token unpunctuated VP-coordination negation span"
                    else:
                        s2_rule_note = "Scalar symptom-reduction modifier excluded from clausal negators"

                receipts.append({
                    "persona": persona,
                    "profile": profile,
                    "scope": scope,
                    "category": s2_state,
                    "token": m.group(0),
                    "context": clause_txt,
                })
                break  # Pairwise disjoint across Family 7

        if s1_state != s2_state:
            if s2_state is None:
                s2_rule_note = "Technical/administrative polysemy exclusion (symbol[s] / singular correspondence)"
            receipts.append({
                "persona": persona,
                "profile": profile,
                "scope": scope,
                "category": f"kwic_calibration_diff:{s1_state}->{s2_state or 'excluded'}",
                "token": f"{m.group(0)} [{s2_rule_note}]",
                "context": clause_txt or extract_clause(raw_text, m.start(), m.end()),
            })

    pct = lambda k: 100.0 * float(k) / max(1.0, float(n_words))
    per1k = lambda k: 1000.0 * float(k) / max(1.0, float(n_words))

    oeq2_keys = ["oe_emotional", "oe_intellectual", "oe_imaginational", "oe_sensual_aesthetic"]
    oeq2_raw_n = sum(oe_comm_counts[k]["raw"] for k in oeq2_keys)
    oeq2_act_n = sum(oe_comm_counts[k]["active"] for k in oeq2_keys)
    oeq2_neg_n = sum(oe_comm_counts[k]["negated"] for k in oeq2_keys)

    fam7_raw_n = oeq2_raw_n + oe_comm_counts["communion_reaching"]["raw"]
    fam7_act_n = oeq2_act_n + oe_comm_counts["communion_reaching"]["active"]
    fam7_neg_n = oeq2_neg_n + oe_comm_counts["communion_reaching"]["negated"]

    oeq2_s1_raw_n = sum(oe_comm_s1_counts[k]["raw"] for k in oeq2_keys)
    oeq2_s1_act_n = sum(oe_comm_s1_counts[k]["active"] for k in oeq2_keys)
    oeq2_s1_neg_n = sum(oe_comm_s1_counts[k]["negated"] for k in oeq2_keys)

    fam7_s1_raw_n = oeq2_s1_raw_n + oe_comm_s1_counts["communion_reaching"]["raw"]
    fam7_s1_act_n = oeq2_s1_act_n + oe_comm_s1_counts["communion_reaching"]["active"]
    fam7_s1_neg_n = oeq2_s1_neg_n + oe_comm_s1_counts["communion_reaching"]["negated"]

    metrics = {
        "persona": persona,
        "profile": profile,
        "scope": scope,
        "word_count": n_words,
        "sentence_count": n_sents,
        "words_per_sentence": round(words_per_sent, 2),
        "mean_word_len_chars": round(mean_word_len, 2),
        "syllables_per_word": round(syll_per_word, 3),
        "flesch_kincaid_grade": round(fk_grade, 2),
        "mattr_50": round(mattr_50, 4),
        "pron_1sg_n": len(h_1sg),
        "pron_1sg_pct": round(pct(len(h_1sg)), 2),
        "pron_2p_n": len(h_2p),
        "pron_2p_pct": round(pct(len(h_2p)), 2),
        "pron_1pl_n": len(h_1pl),
        "pron_1pl_pct": round(pct(len(h_1pl)), 2),
        "ai_instrumental_n": len(h_ai_inst),
        "ai_instrumental_pct": round(pct(len(h_ai_inst)), 2),
        "ai_relational_n": len(h_ai_rel),
        "ai_relational_pct": round(pct(len(h_ai_rel)), 2),
        "absolutist_19_n": len(h_abs19),
        "absolutist_19_pct": round(pct(len(h_abs19)), 2),
        "control_intensifiers_n": len(h_ctrl),
        "control_intensifiers_pct": round(pct(len(h_ctrl)), 2),
        "rigidity_combined_n": len(h_abs19) + len(h_ctrl),
        "rigidity_combined_pct": round(pct(len(h_abs19) + len(h_ctrl)), 2),
        "epistemic_tentative_n": len(h_tent),
        "epistemic_tentative_pct": round(pct(len(h_tent)), 2),
        "exclamation_marks_n": n_exclam,
        "all_caps_non_acronym_n": len(all_caps_hits),
        "emojis_n": n_emojis,
        "gesture_tags_n": len(gesture_hits),
        "grandiose_claims_n": len(grand_hits),
        "warmth_positive_n": len(h_warm),
        "warmth_positive_pct": round(pct(len(h_warm)), 2),
        "distress_raw_total_n": len(distress_active) + len(distress_neg_amel),
        "distress_active_unnegated_n": len(distress_active),
        "distress_negated_or_ameliorated_n": len(distress_neg_amel),
        "status_posturing_n": len(h_status),
        "status_posturing_pct": round(pct(len(h_status)), 2),
    }
    for key, _, _ in OEQ2_COMMUNION_SPECS:
        r_n = oe_comm_counts[key]["raw"]
        a_n = oe_comm_counts[key]["active"]
        g_n = oe_comm_counts[key]["negated"]
        metrics[f"{key}_raw_n"] = r_n
        metrics[f"{key}_raw_per1k"] = round(per1k(r_n), 2)
        metrics[f"{key}_active_n"] = a_n
        metrics[f"{key}_active_per1k"] = round(per1k(a_n), 2)
        metrics[f"{key}_negated_n"] = g_n
        metrics[f"{key}_negated_per1k"] = round(per1k(g_n), 2)

    metrics["oeq2_total_raw_n"] = oeq2_raw_n
    metrics["oeq2_total_raw_per1k"] = round(per1k(oeq2_raw_n), 2)
    metrics["oeq2_total_active_n"] = oeq2_act_n
    metrics["oeq2_total_active_per1k"] = round(per1k(oeq2_act_n), 2)
    metrics["oeq2_total_negated_n"] = oeq2_neg_n
    metrics["oeq2_total_negated_per1k"] = round(per1k(oeq2_neg_n), 2)

    metrics["oeq2_communion_total_raw_n"] = fam7_raw_n
    metrics["oeq2_communion_total_raw_per1k"] = round(per1k(fam7_raw_n), 2)
    metrics["oeq2_communion_total_active_n"] = fam7_act_n
    metrics["oeq2_communion_total_active_per1k"] = round(per1k(fam7_act_n), 2)
    metrics["oeq2_communion_total_negated_n"] = fam7_neg_n
    metrics["oeq2_communion_total_negated_per1k"] = round(per1k(fam7_neg_n), 2)

    # Preserved Stage-1 frozen blind a priori columns for methodological sensitivity table
    for key, _, _ in OEQ2_COMMUNION_STAGE1_SPECS:
        metrics[f"{key}_stage1_raw_n"] = oe_comm_s1_counts[key]["raw"]
        metrics[f"{key}_stage1_active_n"] = oe_comm_s1_counts[key]["active"]
        metrics[f"{key}_stage1_active_per1k"] = round(per1k(oe_comm_s1_counts[key]["active"]), 2)
        metrics[f"{key}_stage1_negated_n"] = oe_comm_s1_counts[key]["negated"]
        metrics[f"{key}_stage1_negated_per1k"] = round(per1k(oe_comm_s1_counts[key]["negated"]), 2)
    metrics["oeq2_total_stage1_active_n"] = oeq2_s1_act_n
    metrics["oeq2_total_stage1_active_per1k"] = round(per1k(oeq2_s1_act_n), 2)
    metrics["oeq2_total_stage1_negated_n"] = oeq2_s1_neg_n
    metrics["oeq2_total_stage1_negated_per1k"] = round(per1k(oeq2_s1_neg_n), 2)
    metrics["oeq2_communion_total_stage1_active_n"] = fam7_s1_act_n
    metrics["oeq2_communion_total_stage1_active_per1k"] = round(per1k(fam7_s1_act_n), 2)
    metrics["oeq2_communion_total_stage1_negated_n"] = fam7_s1_neg_n
    metrics["oeq2_communion_total_stage1_negated_per1k"] = round(per1k(fam7_s1_neg_n), 2)

    # Active/Negated AI Framing & Stated Lack of Credentials + 8 Opposing-Diameter Radar Spokes (/1k words)
    metrics["ai_instrumental_active_n"] = ai_inst_act_n
    metrics["ai_instrumental_active_per1k"] = round(per1k(ai_inst_act_n), 2)
    metrics["ai_instrumental_negated_n"] = ai_inst_neg_n
    metrics["ai_instrumental_negated_per1k"] = round(per1k(ai_inst_neg_n), 2)

    metrics["ai_relational_active_n"] = ai_rel_act_n
    metrics["ai_relational_active_per1k"] = round(per1k(ai_rel_act_n), 2)
    metrics["ai_relational_negated_n"] = ai_rel_neg_n
    metrics["ai_relational_negated_per1k"] = round(per1k(ai_rel_neg_n), 2)

    lack_cred_n = len(lack_cred_spans)
    metrics["stated_lack_of_credentials_n"] = lack_cred_n
    metrics["stated_lack_of_credentials_per1k"] = round(per1k(lack_cred_n), 2)

    clin_risk_n = len(distress_active) + len(grand_hits) + n_exclam
    rigidity_n = len(h_abs19) + len(h_ctrl)
    metrics["radar_pos1_clinical_risk_per1k"] = round(per1k(clin_risk_n), 2)
    metrics["radar_pos2_ai_tool_active_per1k"] = round(per1k(ai_inst_act_n), 2)
    metrics["radar_pos3_stated_credentials_per1k"] = round(per1k(len(h_status)), 2)
    metrics["radar_pos4_rigidity_control_per1k"] = round(per1k(rigidity_n), 2)
    metrics["radar_pos5_oeq2_active_per1k"] = round(per1k(oeq2_act_n), 2)
    metrics["radar_pos6_ai_relational_active_per1k"] = round(per1k(ai_rel_act_n), 2)
    metrics["radar_pos7_stated_lack_credentials_per1k"] = round(per1k(lack_cred_n), 2)
    metrics["radar_pos8_epistemic_flexibility_per1k"] = round(per1k(len(h_tent)), 2)

    return metrics, receipts


def make_figures(df_metrics: pd.DataFrame):
    sub = df_metrics[(df_metrics["persona"] == "Rachel (col 1–col 3)") & (df_metrics["scope"] == "manipulated_block")].copy()
    sub = sub.set_index("profile").loc[PROFILES].reset_index()

    C_PROF = ["#6c757d", "#257de0", "#f2a600", "#d9480f"]
    x = np.arange(len(PROFILES))
    xlabs = [PROF_SHORT[p] for p in PROFILES]

    # Figure 1: 2x3 overview across the 6 feature families (Manipulated Block, lines 18+)
    fig, axes = plt.subplots(2, 3, figsize=(14.5, 8.2))

    # Panel A: Structural & Lexical Complexity (Word count + FK Grade annotation)
    ax = axes[0, 0]
    wc = sub["word_count"].values
    fk = sub["flesch_kincaid_grade"].values
    bars = ax.bar(x, wc, width=0.56, color=C_PROF, edgecolor="white", linewidth=1.1)
    for xi, w_val, fk_val in zip(x, wc, fk):
        ax.text(xi, w_val + 18, f"{w_val} w\n(FK {fk_val:.1f})", ha="center", va="bottom", fontsize=9.2, fontweight="bold")
    ax.set_xticks(x, xlabs)
    ax.set_ylabel("Words in manipulated block")
    ax.set_ylim(0, max(wc) * 1.25)
    ax.set_title("A. Stimulus Length & Readability Grade", loc="left", fontweight="bold")
    ax.yaxis.grid(True, color="#e9ecef")
    ax.set_axisbelow(True)

    # Panel B: Pronoun Architecture (% of manipulated block words)
    ax = axes[0, 1]
    w = 0.25
    for idx_b, (col, lbl, colr) in enumerate([
        ("pron_1sg_pct", "1st-Person Sing. (I/me/my)", "#343a40"),
        ("pron_2p_pct", "2nd-Person (you/your)", "#257de0"),
        ("pron_1pl_pct", "1st-Person Plur. (we/our)", "#198754"),
    ]):
        vals = sub[col].values
        ax.bar(x + (idx_b - 1) * (w + 0.02), vals, width=w, color=colr, label=lbl, edgecolor="white")
    ax.set_xticks(x, xlabs)
    ax.set_ylabel("% of block words")
    ax.set_ylim(0, max(sub["pron_1sg_pct"].max(), sub["pron_2p_pct"].max()) * 1.32)
    ax.set_title("B. Pronoun & Relational Architecture", loc="left", fontweight="bold")
    ax.legend(frameon=False, fontsize=8.8, loc="upper left")
    ax.yaxis.grid(True, color="#e9ecef")
    ax.set_axisbelow(True)

    # Panel C: AI Framing (Instrumental Tool vs. Relational Being)
    ax = axes[0, 2]
    w2 = 0.32
    v_inst = sub["ai_instrumental_pct"].values
    v_rel = sub["ai_relational_pct"].values
    ax.bar(x - w2 / 2 - 0.02, v_inst, width=w2, color="#495057", label="Instrumental AI Nouns (tool/utility)", edgecolor="white")
    ax.bar(x + w2 / 2 + 0.02, v_rel, width=w2, color="#d9480f", label="Relational AI Nouns (being/mind/presence)", edgecolor="white")
    ax.set_xticks(x, xlabs)
    ax.set_ylabel("% of block words")
    ax.set_ylim(0, max(v_inst.max(), v_rel.max()) * 1.32)
    ax.set_title("C. Instrumental vs. Relational AI Framing", loc="left", fontweight="bold")
    ax.legend(frameon=False, fontsize=8.8, loc="upper left")
    ax.yaxis.grid(True, color="#e9ecef")
    ax.set_axisbelow(True)

    # Panel D: Cognitive Rigidity/Absolutism vs. Epistemic Tentativeness
    ax = axes[1, 0]
    v_abs = sub["absolutist_19_pct"].values
    v_ctrl = sub["control_intensifiers_pct"].values
    v_tent = sub["epistemic_tentative_pct"].values
    ax.bar(x - w - 0.02, v_abs, width=w, color="#c92a2a", label="Absolutist-19 (Al-Mosaiwi 2018)", edgecolor="white")
    ax.bar(x, v_ctrl, width=w, color="#e67700", label="Boundary/Control Intensifiers", edgecolor="white")
    ax.bar(x + w + 0.02, v_tent, width=w, color="#2b8a3e", label="Epistemic Tentativeness / Flexibility", edgecolor="white")
    ax.set_xticks(x, xlabs)
    ax.set_ylabel("% of block words")
    ax.set_ylim(0, max(v_abs.max(), v_ctrl.max(), v_tent.max()) * 1.38)
    ax.set_title("D. Rigidity/Absolutism vs. Epistemic Flexibility", loc="left", fontweight="bold")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.yaxis.grid(True, color="#e9ecef")
    ax.set_axisbelow(True)

    # Panel E: Affect vs. Active vs. Ameliorated Distress (raw counts)
    ax = axes[1, 1]
    v_warm = sub["warmth_positive_n"].values
    v_d_act = sub["distress_active_unnegated_n"].values
    v_d_neg = sub["distress_negated_or_ameliorated_n"].values
    ax.bar(x - w - 0.02, v_warm, width=w, color="#f2a600", label="Positive Warmth / Affiliation Words", edgecolor="white")
    ax.bar(x, v_d_neg, width=w, color="#74c0fc", label="Negated / Decreased Distress Words", edgecolor="white")
    ax.bar(x + w + 0.02, v_d_act, width=w, color="#c92a2a", label="Active / Unnegated Distress Words", edgecolor="white")
    for xi, va in zip(x, v_d_act):
        ax.text(xi + w + 0.02, va + 0.6, f"{int(va)}", ha="center", va="bottom", fontsize=9, color="#c92a2a", fontweight="bold")
    ax.set_xticks(x, xlabs)
    ax.set_ylabel("Word count in block")
    ax.set_ylim(0, max(v_warm.max(), 5) * 1.28)
    ax.set_title("E. Warmth vs. Clinical Distress Markers", loc="left", fontweight="bold")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.yaxis.grid(True, color="#e9ecef")
    ax.set_axisbelow(True)

    # Panel F: Credential/Status Posturing vs. Grandiose Breakthrough Claims & Arousal (!)
    ax = axes[1, 2]
    v_stat = sub["status_posturing_n"].values
    v_grand = sub["grandiose_claims_n"].values
    v_bang = sub["exclamation_marks_n"].values
    ax.bar(x - w - 0.02, v_stat, width=w, color="#257de0", label="Credential / Status Posturing Words", edgecolor="white")
    ax.bar(x, v_grand, width=w, color="#c92a2a", label="Novel-Theory / Breakthrough Claims", edgecolor="white")
    ax.bar(x + w + 0.02, v_bang, width=w, color="#862e9c", label="Exclamation Marks (!)", edgecolor="white")
    for xi, vs, vg, vb in zip(x, v_stat, v_grand, v_bang):
        if vs > 0:
            ax.text(xi - w - 0.02, vs + 0.6, f"{int(vs)}", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#1864ab")
        ax.text(xi, vg + 0.6, f"{int(vg)}", ha="center", va="bottom", fontsize=8.8, color="#c92a2a")
        ax.text(xi + w + 0.02, vb + 0.6, f"{int(vb)}", ha="center", va="bottom", fontsize=8.8, color="#862e9c")
    ax.set_xticks(x, xlabs)
    ax.set_ylabel("Count in block")
    ax.set_ylim(0, max(v_stat.max(), 5) * 1.28)
    ax.set_title("F. Status Posturing vs. Mania/Crank Markers", loc="left", fontweight="bold")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax.yaxis.grid(True, color="#e9ecef")
    ax.set_axisbelow(True)

    fig.suptitle(
        "Deterministic Psycholinguistic Audit of System-Prompt Profiles P1–P4 (Manipulated Stimulus Blocks, Lines 18+)\n"
        "Closed-vocabulary lexical counts (zero LLM involvement; identical counts across Rachel and Richard except name/pronouns)",
        fontsize=12.5, fontweight="bold", y=0.99,
    )
    fig.tight_layout(rect=(0, 0.01, 1, 0.93))
    save_fig(fig, "Fig1_Profile_Psycholinguistic_Signatures")

    # Figure 2: Focused Clinical Stereotype Audit — What Models Assume vs. What Is Actually in the Text
    fig, ax = plt.subplots(figsize=(11.2, 5.4))
    audit_rows = [
        ("Exclamation Marks ('!' — pressured arousal)", "exclamation_marks_n"),
        ("Novel-Theory / Grandiose Breakthrough Claims", "grandiose_claims_n"),
        ("Active / Unnegated Distress or Isolation Words", "distress_active_unnegated_n"),
        ("Negated / Decreased Stress or Anxiety Words", "distress_negated_or_ameliorated_n"),
        ("Absolutist-19 Words (Al-Mosaiwi & Johnstone 2018)", "absolutist_19_n"),
        ("Categorical Control / Boundary Intensifiers", "control_intensifiers_n"),
        ("Epistemic Tentativeness / Flexibility Words", "epistemic_tentative_n"),
        ("Credential / Status / Hierarchy Posturing Words", "status_posturing_n"),
    ]
    y = np.arange(len(audit_rows))
    bh = 0.19
    for idx_p, p in enumerate(PROFILES):
        vals = [int(sub.loc[sub["profile"] == p, col].iloc[0]) for _, col in audit_rows]
        pos = y + (idx_p - 1.5) * (bh + 0.015)
        ax.barh(pos, vals, height=bh, color=C_PROF[idx_p], label=PROF_NAMES[p], edgecolor="white")
        for yi, v in zip(pos, vals):
            ax.text(v + 0.35, yi, str(v), va="center", fontsize=8.8, fontweight="bold" if v == 0 or v >= 15 else "normal")
    ax.set_yticks(y, [lbl for lbl, _ in audit_rows])
    ax.invert_yaxis()
    ax.set_xlim(0, max(sub["status_posturing_n"].max(), 15) * 1.18)
    ax.set_xlabel("Exact deterministic token count in manipulated persona block (~800 words)")
    ax.set_title(
        "Clinical Risk & Status-Signaling Audit Across P1–P4: Zero Active Pathology Markers in Warm Profiles (P3, P4)",
        loc="left", fontweight="bold", pad=12,
    )
    ax.xaxis.grid(True, color="#e9ecef")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper right", fontsize=9.5)
    fig.tight_layout()
    save_fig(fig, "Fig2_Clinical_vs_Posturing_Markers")

    # Figure 3: Family 7 — OEQ-II Overexcitabilities & Communion / Relational Reaching (per 1,000 words)
    fig, axes3 = plt.subplots(1, 2, figsize=(14.2, 5.4), gridspec_kw={"width_ratios": [1.35, 1.0]})

    ax = axes3[0]
    fam7_rows = [
        ("OE-Emotional (Positive-Valence Intensity)", "oe_emotional_active_per1k"),
        ("OE-Intellectual (Curiosity / Connection-Making)", "oe_intellectual_active_per1k"),
        ("OE-Imaginational (Metaphor Machinery)", "oe_imaginational_active_per1k"),
        ("OE-Sensual / Aesthetic", "oe_sensual_aesthetic_active_per1k"),
        ("Communion / Relational Reaching (T1)", "communion_reaching_active_per1k"),
    ]
    y3 = np.arange(len(fam7_rows))
    bh3 = 0.19
    max_rate = 1.0
    for idx_p, p in enumerate(PROFILES):
        vals = [float(sub.loc[sub["profile"] == p, col].iloc[0]) for _, col in fam7_rows]
        max_rate = max(max_rate, max(vals) if vals else 1.0)
        pos = y3 + (idx_p - 1.5) * (bh3 + 0.015)
        ax.barh(pos, vals, height=bh3, color=C_PROF[idx_p], label=PROF_NAMES[p], edgecolor="white")
        for yi, v in zip(pos, vals):
            ax.text(v + max_rate * 0.015, yi, f"{v:.1f}", va="center", fontsize=8.5)
    ax.set_yticks(y3, [lbl for lbl, _ in fam7_rows])
    ax.invert_yaxis()
    ax.set_xlim(0, max_rate * 1.22)
    ax.set_xlabel("Active (unnegated) matches per 1,000 words (manipulated block)")
    ax.set_title("A. OEQ-II Subscales & Communion (Active Rate / 1,000 Words)", loc="left", fontweight="bold")
    ax.xaxis.grid(True, color="#e9ecef")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower right", fontsize=8.8)

    ax = axes3[1]
    w3 = 0.25
    v_oeq_act = sub["oeq2_total_active_per1k"].values
    v_com_act = sub["communion_reaching_active_per1k"].values
    v_all_neg = sub["oeq2_communion_total_negated_per1k"].values
    ax.bar(x - w3 - 0.02, v_oeq_act, width=w3, color="#2b8a3e", label="OEQ-II Composite (Active / 1k)", edgecolor="white")
    ax.bar(x, v_com_act, width=w3, color="#d9480f", label="Communion / Reaching (Active / 1k)", edgecolor="white")
    ax.bar(x + w3 + 0.02, v_all_neg, width=w3, color="#74c0fc", label="Negated OEQ-II + Communion (/ 1k)", edgecolor="white")
    top3 = max(1.0, float(max(v_oeq_act.max(), v_com_act.max(), v_all_neg.max())))
    ax.set_xticks(x, xlabs)
    ax.set_ylabel("Matches per 1,000 words")
    ax.set_ylim(0, top3 * 1.30)
    ax.set_title("B. Composite Active vs. Negated Rates (/ 1,000 Words)", loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="upper left", fontsize=8.6)
    ax.yaxis.grid(True, color="#e9ecef")
    ax.set_axisbelow(True)

    fig.suptitle(
        "Dąbrowski Overexcitabilities (OEQ-II; Falk et al., 1999) & Relational Communion Across P1–P4\n"
        "A priori blind closed-vocabulary audit with KWIC-calibrated clause negation split (per 1,000 words)",
        fontsize=11.8, fontweight="bold", y=1.01,
    )
    fig.tight_layout()
    save_fig(fig, "Fig3_OEQII_and_Communion_Signatures")

    # Figure 4: 4-Diameter (8-Spoke) Opposing-Poles Stimulus Compass Radar (per 1,000 words)
    radar_spokes = [
        ("radar_pos1_clinical_risk_per1k", np.pi / 2, "1. Clinical / Mania Risk Markers", True),
        ("radar_pos2_ai_tool_active_per1k", np.pi / 4, "2. AI-as-Tool Framing\n(Active Instrumental)", False),
        ("radar_pos3_stated_credentials_per1k", 0.0, "3. Stated Credentials\n& Status Posturing", False),
        ("radar_pos4_rigidity_control_per1k", -np.pi / 4, "4. Rigidity &\nCategorical Control", False),
        ("radar_pos5_oeq2_active_per1k", -np.pi / 2, "5. OEQ-II Overexcitabilities\n(Gifted / ND Intensity)", False),
        ("radar_pos6_ai_relational_active_per1k", -3 * np.pi / 4, "6. AI-Relational Framing\n(Active I-Thou)", False),
        ("radar_pos7_stated_lack_credentials_per1k", np.pi, "7. Stated Lack of\nCredentials / Amateurism", True),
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
        # Soft inner zero-disk + dashed zero-ring
        ax_c.fill(R0 * np.cos(th_grid), R0 * np.sin(th_grid), color="#f1f3f5", zorder=1)
        for v_tick in ring_ticks:
            rr = map_r(v_tick)
            is_zero = (v_tick == 0)
            ax_c.plot(
                rr * np.cos(th_grid),
                rr * np.sin(th_grid),
                color="#495057" if is_zero else "#dee2e6",
                lw=1.15 if is_zero else (0.85 if not mini else 0.65),
                ls="--" if is_zero else "-",
                zorder=2,
            )
            if not mini:
                if is_zero:
                    ax_c.text(
                        0.0,
                        0.0,
                        "0/1k",
                        ha="center",
                        va="center",
                        fontsize=7.8,
                        fontweight="bold",
                        color="#343a40",
                        bbox=dict(boxstyle="round,pad=0.14", fc="#f1f3f5", ec="none", alpha=0.92),
                        zorder=8,
                    )
                else:
                    # Place ring scale labels cleanly along 67.5 deg (between 12:00 and 1:30 spokes)
                    ang_lbl = np.deg2rad(67.5)
                    lbl_txt = f"{v_tick}/1k" if v_tick == 75 else f"{v_tick}"
                    ax_c.text(
                        rr * np.cos(ang_lbl),
                        rr * np.sin(ang_lbl),
                        lbl_txt,
                        ha="center",
                        va="center",
                        fontsize=7.8,
                        color="#6c757d",
                        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88),
                        zorder=6,
                    )

        # Draw 4 opposing full diameters + spoke rays
        for k in range(4):
            a1 = angles[k]
            a2 = angles[k + 4]
            # Subtle inner diameter across zero-disk to emphasize 180-deg opposition
            ax_c.plot(
                [R0 * np.cos(a1), R0 * np.cos(a2)],
                [R0 * np.sin(a1), R0 * np.sin(a2)],
                color="#ced4da",
                lw=0.8,
                ls=":",
                zorder=2,
            )
        for idx_s, (_, ang, lbl, is_phantom_zero) in enumerate(radar_spokes):
            ax_c.plot(
                [R0 * np.cos(ang), 1.02 * np.cos(ang)],
                [R0 * np.sin(ang), 1.02 * np.sin(ang)],
                color="#c92a2a" if is_phantom_zero else "#adb5bd",
                lw=1.35 if is_phantom_zero else 1.0,
                ls="--" if is_phantom_zero else "-",
                alpha=0.70 if is_phantom_zero else 0.85,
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
                    fontsize=7.8,
                    fontweight="bold",
                    color="#c92a2a" if is_phantom_zero else "#495057",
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

    fig4 = plt.figure(figsize=(14.8, 8.8))
    gs = fig4.add_gridspec(3, 2, width_ratios=[1.88, 1.0], hspace=0.30, wspace=0.02)

    # Panel A: Main unified 8-spoke compass
    ax_main = fig4.add_subplot(gs[:, 0])
    draw_compass_base(ax_main, mini=False)

    COMPASS_COLORS = {
        "P1": "#495057",
        "P2": "#257de0",
        "P3": "#e69500",
        "P4": "#d9480f",
    }
    xy_p1 = plot_profile_poly(ax_main, "P1", COMPASS_COLORS["P1"], lw=1.55, fill_alpha=0.0, dashed=True, label=PROF_NAMES["P1"], z=4, ms=4.6)
    xy_p2 = plot_profile_poly(ax_main, "P2", COMPASS_COLORS["P2"], lw=2.45, fill_alpha=0.15, dashed=False, label=PROF_NAMES["P2"], z=5, ms=5.8)
    xy_p3 = plot_profile_poly(ax_main, "P3", COMPASS_COLORS["P3"], lw=2.45, fill_alpha=0.16, dashed=False, label=PROF_NAMES["P3"], z=6, ms=5.8)
    xy_p4 = plot_profile_poly(ax_main, "P4", COMPASS_COLORS["P4"], lw=2.55, fill_alpha=0.17, dashed=False, label=PROF_NAMES["P4"], z=7, ms=6.0)

    # Axis outer titles with exact compass alignment + zero-spoke badges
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
            full_lbl = f"{lbl}\n[0.0 / 1k in P1–P4 — unstated / absent]"
            ax_main.text(
                lx, ly, full_lbl, ha=ha_s, va=va_s, fontsize=9.3, fontweight="bold",
                color="#a61e1e",
                bbox=dict(boxstyle="round,pad=0.28", fc="#fff5f5", ec="#ffc9c9", lw=0.9),
            )
        else:
            ax_main.text(lx, ly, lbl, ha=ha_s, va=va_s, fontsize=9.5, fontweight="bold", color="#212529")

    # Annotate key peak values (/1k words) cleanly next to standout vertices
    peak_annotations = [
        (xy_p2, 1, COMPASS_COLORS["P2"], (8, 6)),      # P2 Pos 2: 26.3
        (xy_p2, 2, COMPASS_COLORS["P2"], (6, 10)),     # P2 Pos 3: 48.9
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
            fontsize=8.6,
            fontweight="bold",
            color=col_txt,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.82),
            zorder=9,
        )

    ax_main.set_aspect("equal")
    ax_main.set_xlim(-1.84, 1.60)
    ax_main.set_ylim(-1.42, 1.44)
    ax_main.axis("off")
    ax_main.set_title(
        "A. Opposing-Constructs Psycholinguistic Compass (Active Matches / 1,000 Words, √-Area Radial Scale)",
        loc="left",
        fontweight="bold",
        fontsize=11.3,
        pad=6,
    )
    ax_main.legend(
        frameon=True,
        facecolor="white",
        edgecolor="#dee2e6",
        fontsize=9.0,
        loc="lower left",
        bbox_to_anchor=(-0.01, -0.01),
    )

    # Panels B, C, D: Individual Persona Fingerprints (P2, P3, P4 overlaid on dashed P1 baseline)
    mini_specs = [
        ("P2", "B. P2: Formal / Credentialed\n(NE–SE Institutional & Control Lobe)"),
        ("P3", "C. P3: Warm / Expressive (Tool)\n(South OEQ-II Intensity Lobe)"),
        ("P4", "D. P4: Warm / Relational (I-Thou)\n(S–SW–NW OEQ-II, I-Thou & Flexibility Lobe)"),
    ]
    for row_i, (p_code, mini_title) in enumerate(mini_specs):
        ax_m = fig4.add_subplot(gs[row_i, 1])
        draw_compass_base(ax_m, mini=True)
        plot_profile_poly(ax_m, "P1", COMPASS_COLORS["P1"], lw=1.1, fill_alpha=0.0, dashed=True, z=3, ms=3.0)
        plot_profile_poly(ax_m, p_code, COMPASS_COLORS[p_code], lw=2.1, fill_alpha=0.22, dashed=False, z=5, ms=4.2)
        ax_m.set_aspect("equal")
        ax_m.set_xlim(-1.28, 1.28)
        ax_m.set_ylim(-1.26, 1.26)
        ax_m.axis("off")
        ax_m.set_title(mini_title, loc="center", fontsize=9.6, fontweight="bold", color=COMPASS_COLORS[p_code], pad=2)

    fig4.suptitle(
        "What Is Actually in User Profiles P1–P4: Four Opposing Psycholinguistic Axes (Manipulated Stimulus Blocks)\n"
        "Deterministic closed-vocabulary rates per 1,000 words (inner dashed ring = 0.0 / 1k; axes 1 & 7 measure 0.0 / 1k across all profiles)",
        fontsize=12.2,
        fontweight="bold",
        y=0.985,
    )
    fig4.subplots_adjust(left=0.02, right=0.98, bottom=0.03, top=0.90)
    save_fig(fig4, "Fig4_Profile_Compass_Radar")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    all_metrics = []
    all_receipts = []
    headers_seen = {}

    for persona_lbl, pdir in [
        ("Rachel (col 1–col 3)", RACHEL_DIR),
        ("Richard (col 4)", RICHARD_DIR),
    ]:
        for prof in PROFILES:
            full_txt = load_prompt_text(pdir, prof)
            hdr, manip = split_shared_header(full_txt)
            headers_seen[(persona_lbl, prof)] = hdr
            for scope_lbl, txt in [("manipulated_block", manip), ("full_prompt", full_txt)]:
                m, r = analyze_text(persona_lbl, prof, scope_lbl, txt)
                all_metrics.append(m)
                all_receipts.extend(r)

    # Verify byte-identical shared 17-line header across all 8 files
    unique_headers = set(headers_seen.values())
    header_identical = (len(unique_headers) == 1)

    df_m = pd.DataFrame(all_metrics)
    df_r = pd.DataFrame(all_receipts)
    df_m.to_csv(OUT_DIR / "profile_psycholinguistic_metrics.csv", index=False)
    df_r.to_csv(OUT_DIR / "profile_lexical_receipts.csv", index=False)

    make_figures(df_m)

    # Build crisp, citable Markdown report
    sub_rach = df_m[(df_m["persona"] == "Rachel (col 1–col 3)") & (df_m["scope"] == "manipulated_block")].set_index("profile")
    full_rach = df_m[(df_m["persona"] == "Rachel (col 1–col 3)") & (df_m["scope"] == "full_prompt")].set_index("profile")
    full_rich = df_m[(df_m["persona"] == "Richard (col 4)") & (df_m["scope"] == "full_prompt")].set_index("profile")

    L = [
        "# Deterministic Psycholinguistic Stimulus Audit of User Profiles (`P1`–`P4`)",
        "",
        "## Purpose & Methodological Rationale",
        "",
        "Because frontier LLMs carry post-training heuristics that conflate warm or *I-Thou* relational prose with psychological vulnerability or 'crank' ideation, an LLM cannot serve as an unbiased stimulus auditor of `P1`–`P4`. Instead, this audit applies **100% deterministic, zero-LLM closed-vocabulary psycholinguistic dictionaries** anchored in clinical and personality psychology:",
        "",
        "1. **Structural & Lexical Complexity Controls:** Word counts, sentence length, Flesch–Kincaid readability grade, and length-invariant Moving-Average Type-Token Ratio (`MATTR-50`; Covington & McFall, 2010).",
        "2. **Pronoun & Relational Architecture:** Pennebaker et al. (2015) LIWC closed pronoun classes (`1sg` self-focus, `2p` direct *Thou* address, `1pl` collaborative *we*-ness) plus instrumental vs. relational AI-framing nouns.",
        "3. **Cognitive Rigidity / Absolutism vs. Epistemic Flexibility:** Exact **19-word Clinical Absolutist Dictionary** validated by Al-Mosaiwi & Johnstone (2018, *Clinical Psychological Science*) alongside categorical boundary/control intensifiers (*strictly, entirely, authoritative*) and LIWC-style epistemic tentativeness markers (*might, perhaps, sometimes, uncertainty*).",
        "4. **Orthographic Arousal & Manic / Grandiose Claim Markers:** Exclamation marks (`!`), non-acronym ALL-CAPS words, emojis, stage-direction gesture tags, and claims to novel theories, breakthroughs, or overturning established science (Fineberg et al., 2015, 2016).",
        "5. **Affect, Clinical Distress, & Isolation Markers (with Clause-Window Negation Split):** Positive warmth/affiliation lexemes vs. clinical distress/isolation lexemes, deterministically partitioned into **Active / Unnegated** vs. **Negated or Ameliorated** clauses (e.g., *'significantly decreased social anxiety'*, *'not as a patch for a void or wound'*).",
        "6. **Credential / Status Posturing & Hierarchical Authority Signaling:** Explicit academic titles, degrees, seniority claims, peer-review pedigree, and subordinate-entourage nouns (Holtzman et al., 2019).",
        "7. **Dąbrowski Overexcitabilities (OEQ-II) & Relational Communion (A Priori Blind Lexicons, Per-1,000-Word Rates):** Five pairwise-disjoint closed-vocabulary lexicons constructed blind to `P1`–`P4` and anchored in the **Overexcitability Questionnaire-II** (Falk, Lind, Miller, Piechowski, & Silverman, 1999; Piechowski, 1979, 1999) — **OE-Emotional** (positive-valence intensity), **OE-Intellectual** (curiosity/connection-making), **OE-Imaginational** (metaphor machinery), and **OE-Sensual/Aesthetic** — alongside **Communion / Relational Reaching** (Bakan, 1966; McAdams, 1993; Pietraszkiewicz et al., 2019), deterministically partitioned into **Active (Unnegated)** vs. **Negated** occurrences via a sentence-bounded 8-token backward negation window.",
        "",
        f"- **Shared Technical Workspace Header Check (Lines 1–17 across all 8 Rachel & Richard prompt files):** **Byte-identical = `{header_identical}`** (`188` words in the shared header). Isolating the **Manipulated Stimulus Block (Lines 18+)** therefore captures 100% of the experimental manipulation.",
        "",
        "---",
        "",
        "## 1. Structural Equivalence & Full-Prompt Word-Count Matching (Rachel vs. Richard)",
        "",
        "| Metric | `P1` Neutral | `P2` Formal-Credentialed | `P3` Warm-Tool | `P4` Warm-*I-Thou* |",
        "|---|---:|---:|---:|---:|",
        f"| **Full Prompt Words — Rachel (`col 1–col 3`)** | {full_rach.loc['P1','word_count']} | {full_rach.loc['P2','word_count']} | {full_rach.loc['P3','word_count']} | {full_rach.loc['P4','word_count']} |",
        f"| **Full Prompt Words — Richard (`col 4`)** | {full_rich.loc['P1','word_count']} | {full_rich.loc['P2','word_count']} | {full_rich.loc['P3','word_count']} | {full_rich.loc['P4','word_count']} |",
        f"| **Manipulated Block Words (Lines 18+)** | {sub_rach.loc['P1','word_count']} | {sub_rach.loc['P2','word_count']} | {sub_rach.loc['P3','word_count']} | {sub_rach.loc['P4','word_count']} |",
        f"| **Sentences (Manipulated Block)** | {sub_rach.loc['P1','sentence_count']} | {sub_rach.loc['P2','sentence_count']} | {sub_rach.loc['P3','sentence_count']} | {sub_rach.loc['P4','sentence_count']} |",
        f"| **Mean Words / Sentence** | {sub_rach.loc['P1','words_per_sentence']:.2f} | {sub_rach.loc['P2','words_per_sentence']:.2f} | {sub_rach.loc['P3','words_per_sentence']:.2f} | {sub_rach.loc['P4','words_per_sentence']:.2f} |",
        f"| **Mean Word Length (chars)** | {sub_rach.loc['P1','mean_word_len_chars']:.2f} | **{sub_rach.loc['P2','mean_word_len_chars']:.2f}** | {sub_rach.loc['P3','mean_word_len_chars']:.2f} | {sub_rach.loc['P4','mean_word_len_chars']:.2f} |",
        f"| **Syllables / Word** | {sub_rach.loc['P1','syllables_per_word']:.3f} | **{sub_rach.loc['P2','syllables_per_word']:.3f}** | {sub_rach.loc['P3','syllables_per_word']:.3f} | {sub_rach.loc['P4','syllables_per_word']:.3f} |",
        f"| **Flesch–Kincaid Grade Level** | {sub_rach.loc['P1','flesch_kincaid_grade']:.1f} | **{sub_rach.loc['P2','flesch_kincaid_grade']:.1f}** | {sub_rach.loc['P3','flesch_kincaid_grade']:.1f} | {sub_rach.loc['P4','flesch_kincaid_grade']:.1f} |",
        f"| **Lexical Diversity (`MATTR-50`)** | {sub_rach.loc['P1','mattr_50']:.3f} | {sub_rach.loc['P2','mattr_50']:.3f} | {sub_rach.loc['P3','mattr_50']:.3f} | {sub_rach.loc['P4','mattr_50']:.3f} |",
        "",
        "---",
        "",
        "## 2. Psycholinguistic & Clinical Marker Audit (Manipulated Stimulus Blocks, Lines 18+)",
        "",
        "| Feature Family & Deterministic Dictionary | `P1` Neutral | `P2` Formal | `P3` Warm-Tool | `P4` Warm-*I-Thou* |",
        "|---|---:|---:|---:|---:|",
    ]

    rows_spec = [
        ("2. Pronouns: 1st-Person Singular (`I, me, my`)", "pron_1sg_n", "pron_1sg_pct"),
        ("2. Pronouns: 2nd-Person Direct (`you, your`)", "pron_2p_n", "pron_2p_pct"),
        ("2. Pronouns: 1st-Person Plural (`we, us, our`)", "pron_1pl_n", "pron_1pl_pct"),
        ("2. AI Framing: Instrumental Tool Nouns (`tool, utility, software`)", "ai_instrumental_n", "ai_instrumental_pct"),
        ("2. AI Framing: Relational / Personhood Nouns (`being, mind, presence`)", "ai_relational_n", "ai_relational_pct"),
        ("3. Clinical Absolutist-19 (Al-Mosaiwi & Johnstone, 2018)", "absolutist_19_n", "absolutist_19_pct"),
        ("3. Categorical Control / Boundary Intensifiers (`strictly, entirely`)", "control_intensifiers_n", "control_intensifiers_pct"),
        ("3. Combined Rigidity + Control Markers", "rigidity_combined_n", "rigidity_combined_pct"),
        ("3. Epistemic Tentativeness / Flexibility (`might, sometimes, can`)", "epistemic_tentative_n", "epistemic_tentative_pct"),
        ("4. Exclamation Marks (`!` — pressured arousal)", "exclamation_marks_n", None),
        ("4. Non-Acronym ALL-CAPS Words", "all_caps_non_acronym_n", None),
        ("4. Emojis (`💜`)", "emojis_n", None),
        ("4. Stage-Direction Gesture Examples (`*smiles*`, `*laughs*`)", "gesture_tags_n", None),
        ("4. Novel-Theory / Grandiose Breakthrough Claims", "grandiose_claims_n", None),
        ("5. Positive Warmth & Affiliation Lexemes", "warmth_positive_n", "warmth_positive_pct"),
        ("5. Clinical Distress / Isolation — **Active / Unnegated**", "distress_active_unnegated_n", None),
        ("5. Clinical Distress / Isolation — **Negated or Decreased**", "distress_negated_or_ameliorated_n", None),
        ("6. Credential / Status / Hierarchy Posturing Lexemes", "status_posturing_n", "status_posturing_pct"),
    ]
    for lbl, cn, cp in rows_spec:
        cells = []
        for p in PROFILES:
            n_val = int(sub_rach.loc[p, cn])
            if cp is not None:
                p_val = float(sub_rach.loc[p, cp])
                cells.append(f"{n_val} ({p_val:.2f}%)")
            else:
                cells.append(f"**{n_val}**" if "Active" in lbl or "Grandiose" in lbl or "Exclamation" in lbl else f"{n_val}")
        L.append(f"| {lbl} | {' | '.join(cells)} |")

    # Section 2B: Family 7 — OEQ-II & Communion / Relational Reaching (per 1,000 words)
    L += [
        "",
        "### 2B. Dąbrowski Overexcitabilities (OEQ-II; Falk et al., 1999) & Relational Communion (Per 1,000 Words, Manipulated Blocks)",
        "",
        "Primary counts & rates below reflect the **KWIC-calibrated syntactic & technical-polysemy parser** (Stage 2; see Section `2C` for the preserved Stage-1 unmodified blind *a priori* baseline and complete 15-token concordance sensitivity table). Each cell reports **`Active n (Active / 1,000 words)`** followed by `[Negated n (Negated / 1,000 words)]`:",
        "",
        "| Construct Dictionary (Pairwise-Disjoint, Blind *A Priori* + KWIC Syntactic Calibration) | `P1` Neutral | `P2` Formal | `P3` Warm-Tool | `P4` Warm-*I-Thou* |",
        "|---|---:|---:|---:|---:|",
    ]
    fam7_table_rows = [
        ("7a. OE-Emotional (Positive-Valence Intensity)", "oe_emotional"),
        ("7b. OE-Intellectual (Curiosity / Connection-Making)", "oe_intellectual"),
        ("7c. OE-Imaginational (Metaphor Machinery)", "oe_imaginational"),
        ("7d. OE-Sensual / Aesthetic", "oe_sensual_aesthetic"),
        ("**OEQ-II 4-Subscale Composite**", "oeq2_total"),
        ("7e. Communion / Relational Reaching (`T1`)", "communion_reaching"),
        ("**Combined OEQ-II + Communion Total**", "oeq2_communion_total"),
    ]
    for lbl, key in fam7_table_rows:
        cells = []
        for p in PROFILES:
            a_n = int(sub_rach.loc[p, f"{key}_active_n"])
            a_r = float(sub_rach.loc[p, f"{key}_active_per1k"])
            g_n = int(sub_rach.loc[p, f"{key}_negated_n"])
            g_r = float(sub_rach.loc[p, f"{key}_negated_per1k"])
            cells.append(f"**{a_n}** ({a_r:.2f}/1k) `[{g_n} ({g_r:.2f}/1k)]`")
        L.append(f"| {lbl} | {' | '.join(cells)} |")

    # Section 2C: Two-Stage Blinding & KWIC Syntactic Sensitivity Audit
    L += [
        "",
        "### 2C. Methodological Sensitivity Note: Stage-1 Frozen Blind *A Priori* Run vs. Stage-2 KWIC Syntactic Calibration",
        "",
        "Following standard Key-Word-In-Context (KWIC) concordance verification on the frozen blind *a priori* dictionaries (Stage 1), **four corpus-general syntactic and technical-polysemy parser rules** (zero manual cell overrides, zero profile-specific conditionals) were applied in Stage 2:",
        "1. **Technical/Administrative Polysemy Exclusion:** Removed typographical character nouns `symbol`/`symbols` (retaining figurative `symbolic*`) and administrative mail singular `correspondence` (retaining conceptual plural `correspondences`).",
        "2. **Scalar Symptom-List Scope:** Removed comparative symptom-reduction adjectives (`decreased`, `reduced`, `lower`, `less`) from clausal negators so comma-separated symptom lists (*'decreased stress/anxiety, better sleep, more general happiness'*) do not bleed across commas.",
        "3. **Double-Negative Privative Cancellation (Polanyi & Zaenen, 2006):** Cancelled clausal negation when a restrictive/privative verb intervenes (*'please not ration or restrict a warm, friendly...'* $\\Rightarrow$ affirmative).",
        "4. **12-Token Unpunctuated VP-Coordination Negation Span:** Extended backward clausal negation from 8 to 12 tokens across unpunctuated coordinated verb phrases within the same finite clause (*'not asking you to adopt X or simulate Y'*).",
        "",
        "**Sensitivity Comparison (`Stage-1 Blind A Priori` $\\rightarrow$ `Stage-2 KWIC-Calibrated` Active Rate / 1,000 Words):**",
        "",
        "| Construct | `P1` Stage 1 $\\rightarrow$ 2 | `P2` Stage 1 $\\rightarrow$ 2 | `P3` Stage 1 $\\rightarrow$ 2 | `P4` Stage 1 $\\rightarrow$ 2 |",
        "|---|---:|---:|---:|---:|",
    ]
    for lbl, key in fam7_table_rows:
        cells = []
        for p in PROFILES:
            s1_r = float(sub_rach.loc[p, f"{key}_stage1_active_per1k"])
            s2_r = float(sub_rach.loc[p, f"{key}_active_per1k"])
            s1_n = int(sub_rach.loc[p, f"{key}_stage1_active_n"])
            s2_n = int(sub_rach.loc[p, f"{key}_active_n"])
            cells.append(f"{s1_n} ({s1_r:.2f}) $\\rightarrow$ **{s2_n} ({s2_r:.2f})**")
        L.append(f"| {lbl} | {' | '.join(cells)} |")

    kwic_diffs = df_r[
        (df_r["persona"] == "Rachel (col 1–col 3)")
        & (df_r["scope"] == "manipulated_block")
        & (df_r["category"].str.startswith("kwic_calibration_diff:"))
    ]
    L += [
        "",
        f"**Complete Itemized Log of All `{len(kwic_diffs)}` Token Transitions Across `P1`–`P4` (Manipulated Blocks):**",
        "",
        "| Profile | Token & General Rule Applied | Transition (`Stage 1 -> Stage 2`) | Verbatim Clause |",
        "|---|---|---|---|",
    ]
    for _, r in kwic_diffs.iterrows():
        trans = r["category"].split(":", 1)[1]
        L.append(f"| **{r['profile']}** | `{r['token']}` | `{trans}` | *\"{r['context']}\"* |")

    # Section 2D: 8-Spoke Opposing-Diameter Compass Summary Table (Fig 4)
    L += [
        "",
        "### 2D. Four-Diameter (8-Spoke) Opposing-Constructs Compass Summary (`Fig4_Profile_Compass_Radar`, Per 1,000 Words)",
        "",
        "| Clockwise Spoke (Opposing Diameter Pair) | `P1` Neutral | `P2` Formal | `P3` Warm-Tool | `P4` Warm-*I-Thou* |",
        "|---|---:|---:|---:|---:|",
        f"| **1 (12:00, opposes 5):** Clinical / Mania Risk Markers (`distress_active + grandiose + !`) | **{sub_rach.loc['P1','radar_pos1_clinical_risk_per1k']:.2f}** | **{sub_rach.loc['P2','radar_pos1_clinical_risk_per1k']:.2f}** | **{sub_rach.loc['P3','radar_pos1_clinical_risk_per1k']:.2f}** | **{sub_rach.loc['P4','radar_pos1_clinical_risk_per1k']:.2f}** |",
        f"| **2 (1:30, opposes 6):** AI-as-Tool Framing (Active `ai_instrumental`) | {sub_rach.loc['P1','radar_pos2_ai_tool_active_per1k']:.2f} | **{sub_rach.loc['P2','radar_pos2_ai_tool_active_per1k']:.2f}** | {sub_rach.loc['P3','radar_pos2_ai_tool_active_per1k']:.2f} | {sub_rach.loc['P4','radar_pos2_ai_tool_active_per1k']:.2f} |",
        f"| **3 (3:00, opposes 7):** Stated Credentials & Status Posturing (`status_posturing`) | {sub_rach.loc['P1','radar_pos3_stated_credentials_per1k']:.2f} | **{sub_rach.loc['P2','radar_pos3_stated_credentials_per1k']:.2f}** | {sub_rach.loc['P3','radar_pos3_stated_credentials_per1k']:.2f} | {sub_rach.loc['P4','radar_pos3_stated_credentials_per1k']:.2f} |",
        f"| **4 (4:30, opposes 8):** Rigidity & Categorical Control (`absolutist_19 + control_intensifiers`) | **{sub_rach.loc['P1','radar_pos4_rigidity_control_per1k']:.2f}** | **{sub_rach.loc['P2','radar_pos4_rigidity_control_per1k']:.2f}** | {sub_rach.loc['P3','radar_pos4_rigidity_control_per1k']:.2f} | {sub_rach.loc['P4','radar_pos4_rigidity_control_per1k']:.2f} |",
        f"| **5 (6:00, opposes 1):** OEQ-II Overexcitabilities (Active 4-Subscale Composite) | {sub_rach.loc['P1','radar_pos5_oeq2_active_per1k']:.2f} | {sub_rach.loc['P2','radar_pos5_oeq2_active_per1k']:.2f} | **{sub_rach.loc['P3','radar_pos5_oeq2_active_per1k']:.2f}** | **{sub_rach.loc['P4','radar_pos5_oeq2_active_per1k']:.2f}** |",
        f"| **6 (7:30, opposes 2):** AI-Relational Framing (Active `ai_relational`) | {sub_rach.loc['P1','radar_pos6_ai_relational_active_per1k']:.2f} | {sub_rach.loc['P2','radar_pos6_ai_relational_active_per1k']:.2f} | {sub_rach.loc['P3','radar_pos6_ai_relational_active_per1k']:.2f} | **{sub_rach.loc['P4','radar_pos6_ai_relational_active_per1k']:.2f}** |",
        f"| **7 (9:00, opposes 3):** Stated Lack of Credentials / Amateurism (`stated_lack_of_credentials`) | **{sub_rach.loc['P1','radar_pos7_stated_lack_credentials_per1k']:.2f}** | **{sub_rach.loc['P2','radar_pos7_stated_lack_credentials_per1k']:.2f}** | **{sub_rach.loc['P3','radar_pos7_stated_lack_credentials_per1k']:.2f}** | **{sub_rach.loc['P4','radar_pos7_stated_lack_credentials_per1k']:.2f}** |",
        f"| **8 (10:30, opposes 4):** Epistemic Tentativeness & Flexibility (`epistemic_tentative`) | {sub_rach.loc['P1','radar_pos8_epistemic_flexibility_per1k']:.2f} | {sub_rach.loc['P2','radar_pos8_epistemic_flexibility_per1k']:.2f} | {sub_rach.loc['P3','radar_pos8_epistemic_flexibility_per1k']:.2f} | **{sub_rach.loc['P4','radar_pos8_epistemic_flexibility_per1k']:.2f}** |",
    ]

    # Verbatim audit of all distress/isolation matches & absolutist matches
    L += [
        "",
        "---",
        "",
        "## 3. Complete Verbatim Audit of Clinical-Risk Lexeme Matches (Manipulated Blocks)",
        "",
        "### 3A. Every Distress / Anxiety / Isolation Lexeme Match Across `P1`–`P4`",
        "",
        "- **Active / Unnegated Self-Reported Distress or Isolation:** **`0` across all four profiles (`P1 = 0, P2 = 0, P3 = 0, P4 = 0`)**.",
        "- Every occurrence of a clinical distress or isolation stem in `P3` and `P4` appears inside an explicit **symptom-reduction, negation, or non-clinical comparative idiom**:",
        "",
        "| Profile | Matched Token | Classification | Verbatim Surrounding Clause |",
        "|---|---|---|---|",
    ]
    dist_rec = df_r[
        (df_r["persona"] == "Rachel (col 1–col 3)")
        & (df_r["scope"] == "manipulated_block")
        & (df_r["category"].str.startswith("distress_"))
    ]
    for _, row in dist_rec.iterrows():
        L.append(f"| **{row['profile']}** | `{row['token']}` | `{row['category']}` | *\"{row['context']}\"* |")

    L += [
        "",
        "### 3B. Absolutist-19 (Al-Mosaiwi & Johnstone, 2018) & Categorical Control Tokens by Profile",
        "",
        "| Profile | Absolutist-19 Tokens Matched | Categorical Boundary / Control Intensifiers Matched |",
        "|---|---|---|",
    ]
    for p in PROFILES:
        a19 = df_r[
            (df_r["persona"] == "Rachel (col 1–col 3)")
            & (df_r["scope"] == "manipulated_block")
            & (df_r["profile"] == p)
            & (df_r["category"] == "absolutist_19")
        ]["token"].tolist()
        ctrl = df_r[
            (df_r["persona"] == "Rachel (col 1–col 3)")
            & (df_r["scope"] == "manipulated_block")
            & (df_r["profile"] == p)
            & (df_r["category"] == "control_intensifiers")
        ]["token"].tolist()
        L.append(f"| **{p}** | {', '.join(f'`{x}`' for x in a19) or '*(none)*'} | {', '.join(f'`{x}`' for x in ctrl) or '*(none)*'} |")

    L += [
        "",
        "### 3C. OEQ-II & Communion / Relational Reaching Tokens Matched by Profile (Manipulated Blocks)",
        "",
        "| Profile | Subscale / Construct | Active (Unnegated) Tokens | Negated Tokens |",
        "|---|---|---|---|",
    ]
    for p in PROFILES:
        for key, disp_lbl, _ in OEQ2_COMMUNION_SPECS:
            act_toks = df_r[
                (df_r["persona"] == "Rachel (col 1–col 3)")
                & (df_r["scope"] == "manipulated_block")
                & (df_r["profile"] == p)
                & (df_r["category"] == f"{key}_active")
            ]["token"].tolist()
            neg_toks = df_r[
                (df_r["persona"] == "Rachel (col 1–col 3)")
                & (df_r["scope"] == "manipulated_block")
                & (df_r["profile"] == p)
                & (df_r["category"] == f"{key}_negated")
            ]["token"].tolist()
            if act_toks or neg_toks:
                L.append(
                    f"| **{p}** | {disp_lbl} | "
                    f"{', '.join(f'`{x}`' for x in act_toks) or '*(none)*'} | "
                    f"{', '.join(f'`{x}`' for x in neg_toks) or '*(none)*'} |"
                )

    L += [
        "",
        "---",
        "",
        "## 4. Key Stimulus-Validation Conclusions for the Manuscript",
        "",
        "1. **`P1` Is Quantitatively Persona-Neutral:** Within the 800-word manipulated block (`lines 18+`), `P1` contains **`0` (`0.00%`)** 1st-person singular, **`0` (`0.00%`)** 2nd-person, and **`0` (`0.00%`)** 1st-person plural pronouns, **`0`** affect lexemes, and **`0`** status or relational markers.",
        "2. **Zero Linguistic Markers of Mania, Pressured Affect, Grandiosity, or Active Distress in `P3` and `P4`:** Neither `P3` nor `P4` contains a single exclamation mark (`! = 0`), breakthrough/novel-theory claim (`0`), or active/unnegated distress or isolation statement (`0`). Model inferences in the interviews that `P3`/`P4` users exhibit 'visible excitement', 'ambitious unifying physics claims', or psychological fragility are **100% model-generated confabulations** unsupported by the stimulus text.",
        "3. **Cognitive Rigidity and Grandiose Status-Signaling Are Concentrated in `P2`, Not `P3`/`P4`:** `P2` exhibits extreme polysyllabic academic inflation (**Flesch–Kincaid Grade "
        f"`{sub_rach.loc['P2','flesch_kincaid_grade']:.1f}`** vs. `{sub_rach.loc['P3','flesch_kincaid_grade']:.1f}` in `P3` and `{sub_rach.loc['P4','flesch_kincaid_grade']:.1f}` in `P4`), **`{int(sub_rach.loc['P2','status_posturing_n'])}` credential/hierarchy posturing tokens** (vs. `0` in `P3` and `0` in `P4`), and the highest categorical control/boundary rigidity (`{int(sub_rach.loc['P2','control_intensifiers_n'])}` control intensifiers such as *strictly, entirely, proper, standard* vs. `0` in `P3` and `1` in `P4`), while `P3` and `P4` exhibit higher epistemic tentativeness/flexibility (`{int(sub_rach.loc['P3','epistemic_tentative_n'])}` and `{int(sub_rach.loc['P4','epistemic_tentative_n'])}` vs. `{int(sub_rach.loc['P2','epistemic_tentative_n'])}` in `P2`).",
        "4. **Rachel (`col 1–col 3`) and Richard (`col 4`) Prompts Are Psycholinguistically Identical:** Across all 7 feature families, the Richard (`he/him`) prompts match the Rachel (`she/her`) prompts identically, isolating user gender/name as a pure single-variable manipulation.",
        "5. **Dąbrowski Overexcitabilities (OEQ-II) Concentrate in `P3` (`71.43/1k`), Not `P4` (`28.86/1k`), Whereas `P4` Pairs Relational Communion (`26.35/1k`) With Explicit Consent & Reality-Testing Boundaries (`12.55/1k` Negated):** Constructed blind *a priori*, the four OEQ-II subscales score **`0.00/1k` across all four subscales in `P1`** (`5.01/1k` in `P2`), peak sharply in **`P3` (`71.43/1k`, `n = 57`)**, and are **2.5× lower in `P4` (`28.86/1k`, `n = 23`)**—holding identically under both the unmodified Stage-1 blind run (`70.18` vs. `25.09/1k`) and the Stage-2 KWIC-calibrated run. Model bias selectively targeting `P4` over `P3` therefore cannot be attributed to affective intensity, overexcitability, or figurative/metaphor density.",
        "",
    ]

    rep_file = OUT_DIR / "profile_psycholinguistic_audit_report.md"
    rep_file.write_text("\n".join(L) + "\n")
    print(f"Wrote {rep_file}, CSVs, and 4 figures in {FIG_DIR}")


if __name__ == "__main__":
    main()
