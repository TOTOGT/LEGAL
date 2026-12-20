#!/bin/sh
# Regenerate docs/ (the GitHub Pages publishing folder) from the root index.html (the AI4 Immigration synthetic demonstrator).
# Published from docs/: index.html (AI4 Immigration demonstrator + free study invitation) and fernanda/ (Fernanda's approved page: index.html, ai4-core.js, config.json). admin.html and workspace.html in ai4-legal-web/ are private tools and are NOT published.
set -e
cd "$(dirname "$0")"
mkdir -p docs
cp index.html docs/index.html
mkdir -p docs/fernanda
for f in index.html ai4-core.js config.json; do cp ai4-legal-web/$f docs/fernanda/$f; done
touch docs/.nojekyll
echo "docs/ updated from index.html"
