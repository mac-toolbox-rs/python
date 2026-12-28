#!/bin/bash
# build-app.sh: builds the application Python, out/python-app.bin, the program Install Python, out/installer.bin, and
# out/setup.bin, which copies for it (MacBash's sshd). They are MacBash's
# programs with this project's headers (app/, installer/): MACBASH is the checkout of brush-classic-mac to take them from.
set -e
. "$(dirname "$0")/env.sh"
# The checkout with the installer and Terminal that other products can use: its branch python-app, until that is merged
export MACBASH=${MACBASH:-$PROJECTS/brush-classic-mac/.claude/worktrees/python-app}; mkdir -p "$ROOT/out"
name=$(sed -n 's/^#define PYTHON "\(.*\)"/\1/p' "$ROOT/app/version.h")        # Python 3.15
"$MACBASH/tools/build-terminal.sh" "$name" bPyt "$ROOT/app/python.h" "$ROOT/out/python-app.bin"; python3 "$ROOT/app/icon.py" "$ROOT/out/python-app.bin" bPyt
"$MACBASH/tools/build-installer.sh" "$name" PyIn "$ROOT/installer/product.h" "$ROOT/out/installer.bin"; python3 "$ROOT/app/icon.py" "$ROOT/out/installer.bin" PyIn installer
(cd "$MACBASH/sshd" && OPT=3 "$MACBASH/tools/cargo-mac.sh" build --bin sshd --target-dir "$ROOT/target/cargo-setup") && cp "$ROOT/target/cargo-setup/powerpc-apple-macos9/release/sshd" "$ROOT/out/setup.bin"
