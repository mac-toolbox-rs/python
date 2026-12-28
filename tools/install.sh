#!/bin/bash
# install.sh: puts Python as the Mac needs it, below /, in target/root: usr/bin/python3 (MacBinary, python3.bin) and usr/lib/python3.15.
set -e
. "$(dirname "$0")/env.sh"
export PATH="$ROOT/tools:$PATH" CONFIG_SHELL=/bin/bash SHELL=/bin/bash; b=$ROOT/target/python r=$ROOT/target/root
rm -rf "$r"; mkdir -p "$r/usr/bin" "$ROOT/out"
make -C "$b" -j8 libinstall inclinstall DESTDIR="$r" COMPILEALL_OPTS=-j0 > "$b/install.log" 2>&1 || { tail -20 "$b/install.log"; exit 1; }
l=$r/usr/lib/python3.15
# not for this system: Tk, the tests, and the .pyc for -O
rm -rf "$l"/{test,idlelib,tkinter,turtledemo,turtle.py,pydoc_data/__pycache__} "$l"/lib-dynload/*.so
find "$l" -name "*.opt-*.pyc" -delete
# pip, from the wheel that comes with Python, and the commands pip and pip3
mkdir -p "$l/site-packages"; unzip -qo "$ROOT"/cpython/Lib/ensurepip/_bundled/pip-*.whl -d "$l/site-packages"; echo pip > "$(echo "$l"/site-packages/pip-*.dist-info)/INSTALLER"
for c in pip pip3; do printf '#!/usr/bin/python3\nimport sys\nfrom pip._internal.cli.main import main\nsys.exit(main())\n' > "$r/usr/bin/$c"; done
# the root certificates, which pip has from certifi, for the ssl module
mkdir -p "$r/etc/ssl"; cp "$l/site-packages/pip/_vendor/certifi/cacert.pem" "$r/etc/ssl/cert.pem"
# How Python was built, which names this computer's folders: tools/wheel.sh needs it as it is, and the Mac gets it without them.
mkdir -p "$ROOT/target/sysconfig"; cp "$l"/_sysconfig*_macos9_* "$ROOT/target/sysconfig"
sed -i '' "s#$ROOT#/src/python#g; s#$PROJECTS#/src#g; s#$HOME#/home#g" "$l"/_sysconfig*_macos9_*
# Compiled anew so that Python takes the .pyc without a look at the times of the sources, which Mac OS 9 has in local time.
find "$l" -name __pycache__ -prune -exec rm -rf {} +
"$HOST_PYTHON" -I -m compileall -q -j 0 -s "$r" --invalidation-mode unchecked-hash "$l" > "$b/compile.log" 2>&1 || { tail -5 "$b/compile.log"; exit 1; }
cp "$b/python.exe" "$ROOT/out/python3.bin"; mkdir -p "$l/lib-dynload"; ! LC_ALL=C grep -rlaF "$HOME/" "$r" "$ROOT/out/python3.bin" || { echo "the files above name folders of this computer"; exit 1; }
echo "$(find "$l" -type f | wc -l) files, $(du -sh "$l" | cut -f1)"
