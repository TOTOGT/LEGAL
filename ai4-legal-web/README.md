# ai4-legal-web: AI4 LEGAL professional website, first implementation (Fernanda Nogueira Grossi Maia, Belo Horizonte). Private draft.
Lives in the private repo TOTOGT/AI4-ME as its own directory. NOT the same as `ai4-legal/`, which is the founder's private ME legal-research application and registers; nothing here reads, links to or exposes those registers, and none of them is copied here. Sources follow the ME source-pointer convention (ai4-legal/ME-SOURCE-POINTERS.tsv); the register in reference-library/ is a working list that points there.

Run: open index.html via any static server (e.g. `python3 -m http.server`); admin.html edits settings; `node tests/test.js` runs the checks (22). The original immigration prototype is preserved unmodified in ../ai4-immigration-prototype-v4 (41 tests: `python3 -m pytest -q` inside it).
Contents: index.html (public site, noindex), ai4-core.js, config.json, admin.html, workspace.html (AI4 + ME prototype, synthetic data), reference-library/ (SOURCES.json, BIBLIOGRAPHY.json), catalogue/ (visa-categories.json, forms.json), tests/.

## Rules built in
- Fees: only Fernanda. The assistant answers any price question with one fixed sentence; the admin page blocks prices; no payment, commission or referral code.
- No legal opinions, no outcome predictions, no attorney-client relationship, no automatic submission to anyone.
- She is not presented as licensed in US immigration law. Individualised US advice goes to authorised professionals.
- No client data collected or stored; assistant and calculator run in the browser. Synthetic data only.
- No litigation records, case numbers or outcomes on the page. OAB number not pre-filled (unverified).

## Status by phase (honest)
1. Official library: REGISTER ONLY (11 sources, URLs unverified, nothing retrieved, no hashes).
2. Books: bibliography only; none obtained or ingested.
3b. Immigration INTO Brazil: second channel (assistant routing, 3 official Brazilian sources registered unverified, category names only, no content). Brazilian law is outside the US-licence limit, but whether she takes such cases is her call.
3. Modules: catalogue of 12 service categories, UNVERIFIED; no per-category pages yet.
4. Form assistance: NOT built (DS-160 workflow). Only the I-751/I-829 date windows from the earlier AI4 Immigration prototype are ported; AR-11 rule excluded (unverified).
5. PHAT/traceability: not started.
6. Page integration: done (eight "Quero..." entry points, assistant, calculator).
7. Privacy: demo only; real intake needs consent, access control, secure storage and professional approval first.
