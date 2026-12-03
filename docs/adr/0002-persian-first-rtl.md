# ADR-0002: Persian-First RTL with Bilingual Support

## Status
Accepted

## Context
The product speaks to users in Persian and English. The specification requires:
- Persian RTL UI with language switch
- Plain language by default, technical detail on demand
- Finglish (Persian in Latin letters) support
- Arabic/Persian digits, bidi punctuation, ZWNJ variants handling
- Interpretation echo always in Persian showing what will/will not happen

## Decision
**Persian-first, RTL-by-default** architecture:
1. All user-facing strings stored in bilingual format (fa/en)
2. UI built with React + RTL support (RTL CSS logical properties, `dir="rtl"` on root)
3. NL Intelligence Service normalizes Persian/Finglish/English → canonical English Task Spec
4. Glossary (`glossary/security_terms.yaml`) maps Persian/Finglish/English terms to canonical concept IDs
5. Two text copies preserved: display copy (verbatim) + parsing copy (normalized)
6. Report rendering: embedded Persian-capable font, RTL paragraph direction, LTR isolates for code/IPs/hashes, Persian digits in prose, ZWNJ-aware line breaking, mirrored tables

## Consequences

### Positive
- Native UX for primary user base
- Deterministic normalization before LLM semantic parse
- Glossary-driven disambiguation reduces LLM hallucination
- Interpretation echo builds trust (explicit will/will-not-do)

### Negative
- Extra complexity in text processing pipeline
- Need bilingual test corpus (600+ utterances at launch)
- Font licensing for Persian rendering in PDF/DOCX
- RTL CSS testing matrix (browsers, mobile)

## Alternatives Considered
1. **English-first, translate at end** — Rejected: Loses nuance; Finglish/bidi issues not caught early; interpretation echo less trustworthy.
2. **Separate Persian/English pipelines** — Rejected: Duplication; drift risk; glossary sync problems.

## References
- Spec: Section 5 (Natural-Language Intelligence Layer), Section 13 (User Experience), Section 14.3 (Rendering Requirements)
- Glossary: `glossary/security_terms.yaml`
- NLU Corpus: `tests/nlu_corpus/` (600+ labelled utterances)