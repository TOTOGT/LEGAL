# LEGAL (AI4 LEGAL)
Private repository. AI4 LEGAL: professional website and client-inquiry assistant for independent professionals, first implementation for Fernanda Nogueira Grossi Maia (advogada, Belo Horizonte, Brazil). AI4 is a G6 LLC product by Pablo Grossi; see NOTICE.md.

- ai4-legal-web/: the application (static site, assistant, config editor, AI4 + ME workspace prototype with synthetic data, catalogues, reference-library registers, 22 checks). Start with its README.md.
- ai4-immigration-prototype-v4/: the recovered AI for Immigration v4 prototype, preserved unmodified (41 tests). See its ORIGIN.md.

Rules: fees and engagement terms belong only to the professional; no legal opinions, no automatic submissions; no real client data in Git (synthetic only); no public deployment, spending or external communication without the founder's written authorization. Status: private draft. Official-source retrieval, the DS-160 workflow and Brazil-inbound content are not done.
This export contains none of the founder's private ME registers; those live only in the private AI4-ME repository.

## Publishing (GitHub Pages)
Set Pages to: branch main, folder /docs. docs/ holds ONLY index.html, ai4-core.js and config.json (copied from ai4-legal-web/ by make-docs.sh); the admin page, workspace prototype, prototype v4, catalogues and docs stay unpublished. Edit ai4-legal-web/ then run ./make-docs.sh; never edit docs/ by hand.
The published page is a draft: it carries the RASCUNHO banner and noindex until Fernanda approves it. Putting the site on the public web is the founder's decision.
