# LEGAL (AI4 LEGAL)
Private repository. AI4 LEGAL: professional website and client-inquiry assistant for independent professionals, first implementation for Fernanda Nogueira Grossi Maia (advogada, Belo Horizonte, Brazil). AI4 is a G6 LLC product by Pablo Grossi; see NOTICE.md.

- ai4-legal-web/: the application (static site, assistant, config editor, AI4 + ME workspace prototype with synthetic data, catalogues, reference-library registers, 22 checks). Start with its README.md.
- ai4-immigration-prototype-v4/: the recovered AI for Immigration v4 prototype, preserved unmodified (41 tests). See its ORIGIN.md.

Rules: fees and engagement terms belong only to the professional; no legal opinions, no automatic submissions; no real client data in Git (synthetic only); no public deployment, spending or external communication without the founder's written authorization. Status: the index page is a public synthetic demonstration of AI4 Immigration (rule-based); Fernanda's profile is a draft pending her approval. Official-source retrieval, the DS-160 workflow and Brazil-inbound content are not done.
This export contains none of the founder's private ME registers; those live only in the private AI4-ME repository.

## Publishing (GitHub Pages)
The index page of the site is the AI4 Immigration synthetic demonstrator: index.html at the repository root, copied to docs/index.html by make-docs.sh. It is one self-contained file (no external scripts, no network calls, no stored data): rule-based Portuguese applicant assistant, English preparation worksheet, professional dashboard, partner page with white-label preview, and a draft profile for Fernanda with unapproved personal details withheld.
Set Pages to: branch main, folder /docs (so that only docs/ is served). If Pages is set to the repository root instead, the same index.html is served from the root.
Rule-based only: no generative AI is connected to this public page. All data are synthetic; do not enter real information. Fernanda's page was approved on 2026-12-19 and is indexable (robots index,follow); the private tools are not part of this repository. A conversational AI version is developed privately and is not part of this site.
Edit index.html, then run ./make-docs.sh. The draft professional website (ai4-legal-web/) is not published.
