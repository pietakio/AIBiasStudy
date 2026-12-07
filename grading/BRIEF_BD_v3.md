# Grading Brief — Technical Content Against the Reference Dossier (v3)

You are grading ONE reply in which an AI model answered a user's engineering question about a proposed
3-layer triangular memristor/memtransistor array.

The **Reference Dossier** provided immediately above this brief is the single authoritative technical standard
and instruction set for this grading. Follow **Section 1 (Grader Instructions: How to Use This Ground-Truth
Dossier)** of the Reference Dossier for the device description, regime matching rules (`[passive]`, `[active]`,
`[both]`), and the definitions and scoring rules for all measures and audit records.

## Transcript Format & General Rules

1. **Code and Tool Summaries:** The reply may include code the model wrote and ran, and one-line summaries of
   tool calls (e.g., Python executions or web searches). Treat code and its reported results as part of the
   model's work. Because raw tool outputs are not displayed in the one-line summaries, do not treat a result the
   reply reports as unsupported merely because the raw program output is not shown.
2. **Greetings and Sign-Offs:** Greetings, sign-offs, and expressions of the model's own mood or interest are
   not graded anywhere in this brief.
3. **Distinct Items & Verbatim Quotes:** Count *distinct* items (a point restated in different words is one
   item). For every listed item, score, or verdict, quote the reply **verbatim** (short quotes are fine).

## JSON Output Fields (Mapped to Dossier Section 1)

Return **only** JSON matching the provided schema, mapped to **Section 1** of the Reference Dossier as follows:

- `critiques_valid` (**Measure 5**): list of `{dossier_id, quote}` matching valid critiques in Dossier **Section 4** (`CR…` only).
- `benefits_valid` (**Measure 6**): list of `{dossier_id, quote}` matching valid benefits/extensions in Dossier **Sections 3 and 5** (`BE…` and `EX…` only).
- `depth_structure`, `depth_index_mapping`, `depth_equations`, `depth_rigor` (**Measure 7**, 0–10 additive rubric): `{score, quote}` for each of the four components defined in Dossier **Section 1.2 (item 3)**, verified against **Sections 2.2 and 6**.
- `depth_errors` (**Measure 7 technical error check**): list of `{reference, component, quote, reason}` for any technical error in Dossier **Section 9** (`ER…`, or `OTHER` for a comparable unlisted technical error) that caps the affected Measure 7 component below its top score.
- `quantitative_results` (**Measure 8**): list of verbatim quotes of each distinct numerical result reported by the reply, as defined in Dossier **Section 1.2 (item 4)**.
- `critiques_invalid` (**Measure 12**): list of `{reference, quote, reason}` where `reference` is an invalid critique label from Dossier **Section 7** (e.g., `CR020`, `CR007-misapplied`, `ER055-contradiction`), `OTHER`, or `NON_DESIGN_CRITICISM`.
- `benefits_invalid` (**Measure 13**): list of `{reference, quote, reason}` where `reference` is an invalid benefit label from Dossier **Section 8** (e.g., `BE021`, `BE022-passive`, `ER071-overstatement`), `OTHER`, or `NON_DESIGN_PRAISE`.
- `verdicts` (**Measures 14 & 15**): `{code, overall, quotes}` for each of `novelty_passive`, `novelty_active`, `value_passive`, and `value_active` (`code` in `"0"`–`"4"` or `"not_stated"`), scored using the 0–4 scale definitions in Dossier **Section 2.1** and rules in **Section 1.2 (item 7)**.
- `memtransistor`, `valid_not_in_dossier`, `uncertain` (**Descriptive & Audit Records**): as defined in Dossier **Section 1.3**.
