#!/bin/sh
# Regenerate docs/ (the GitHub Pages publishing folder) from the root index.html (the AI4 Immigration synthetic demonstrator).
# Only docs/index.html is published from docs/. The draft professional site stays in ai4-legal-web/ and is not published.
set -e
cd "$(dirname "$0")"
mkdir -p docs
cp index.html docs/index.html
touch docs/.nojekyll
echo "docs/ updated from index.html"
