# AI for Immigration (provisional name, by G6 LLC): prototype (synthetic cases only)

The Python package keeps the research-infrastructure name `axle_forms`; the commercial name is provisional pending trademark and domain checks, and the AXLE naming question is decided separately.

Status: working prototype of the engine. NOT a product. Not legal advice.

What it does: asks for facts in English, Spanish or Portuguese, stores each value with the
user's exact words as provenance, checks completeness, conditional sections, field formats,
date arithmetic and contradictions, lists document checklist items, and writes a draft PDF
for the user to review. It never chooses a form, an eligibility category or a strategy, and has
no signing or submission code (a test asserts this).

Forms (official PDFs from the user's Downloads, 2026-11-25; field names and editions read from them):
- AR-11 (11/02/22): fully mapped: all text and choice fields, including apt/ste/flr boxes and the optional mailing address. Signature fields are never filled.
- I-751 (04/01/24): Part 1 subset only (identity, marriage date/place, conditional-residence expiry, physical address). SSN is deliberately not collected.
- I-829 (01/20/25): Part 2 subset only (identity, admission date as conditional resident, U.S. mailing address).
Date rules for I-751 and I-829 (90-day windows) come from the official instructions; the AR-11 10-day notice is still unverified. Endpoint counting and which filing path applies are for counsel. I-90/I-765 drafts are in schemas/superseded_drafts/ (unverified, unused).

What it is not yet:
- The extractor is rule-based (dates, A-numbers, ZIPs, yes/no, a few options). An LLM would sit
  behind the same interface; the verification layer treats its output as untrusted.
- Translations are machine-drafted and need native review.
- "Verification" here means executable checks and 41 automated tests, not a Lean proof. A formal
  (Lean) statement of the date and conditional-section logic is a next step.

Run: `python3 demo.py` (writes out/*.pdf and out/demo-report.json); `python3 -m pytest -q`.
