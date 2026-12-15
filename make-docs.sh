#!/bin/sh
# Regenerate docs/ (the GitHub Pages publishing folder) from ai4-legal-web/. Only these three files are public.
set -e
cd "$(dirname "$0")"
mkdir -p docs
cp ai4-legal-web/index.html ai4-legal-web/ai4-core.js ai4-legal-web/config.json docs/
touch docs/.nojekyll
echo "docs/ updated from ai4-legal-web/"
