#!/bin/sh
# Draw the labels, render everything in Blender and convert to WebP.
set -e
cd "$(dirname "$0")/.."
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
node tools/labels.js
mkdir -p .renders
"$BLENDER" -b --factory-startup -P tools/render.py -- all .renders
for f in .renders/*.png; do cwebp -quiet -q 86 "$f" -o "assets/marea-$(basename "$f" .png).webp"; done
