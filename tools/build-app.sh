#!/bin/bash
# build-app.sh: builds the application Python, out/python-app.bin, and the program Install Python, out/installer.bin. Both are MacBash's
# programs with this project's headers (app/, installer/): MACBASH is the checkout of brush-classic-mac to take them from.
set -e
. "$(dirname "$0")/env.sh"; export MACBASH; mkdir -p "$ROOT/out"
"$MACBASH/tools/build-terminal.sh" Python bPyt "$ROOT/app/python.h" "$ROOT/out/python-app.bin"; python3 "$ROOT/app/icon.py" "$ROOT/out/python-app.bin" bPyt
"$MACBASH/tools/build-installer.sh" Python PyIn "$ROOT/installer/product.h" "$ROOT/out/installer.bin"; python3 "$ROOT/app/icon.py" "$ROOT/out/installer.bin" PyIn installer
