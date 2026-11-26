#!/bin/sh
# Renders ogp/og-image.html to assets/ogp.png (1200×630) with headless Chrome.
set -e
cd "$(dirname "$0")/.."
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
  --force-device-scale-factor=1 --window-size=1200,630 --virtual-time-budget=3000 \
  --screenshot="$PWD/assets/ogp.png" "file://$PWD/ogp/og-image.html"
echo "Wrote assets/ogp.png"
