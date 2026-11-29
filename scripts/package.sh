#!/usr/bin/env bash
# Build one upload-ready .zip per skill (plus one with everything) into dist/.
# Each zip holds a single skill folder, which is what Claude's skill upload expects.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist && mkdir -p dist
for skill in plugins/*/skills/*/; do
  name=$(basename "$skill")
  (cd "$(dirname "$skill")" && zip -qr "../../../dist/$name.zip" "$name" -x '*/__pycache__/*' '*.pyc')
done
(cd dist && zip -q all-marketing-ops-skills.zip ./*.zip)
ls -1 dist
