#!/bin/bash
# wheel.sh SOURCE...: builds a wheel for Python on Mac OS 9 from each folder with a package's source, in out/wheels. The package's own
# build runs, in this computer's Python 3.15 (tools/cross), and compiles with mac-cc. BUILD_PATH is a folder with the build's own
# requirements (setuptools, Cython, ...), which are not fetched.
set -e
. "$(dirname "$0")/env.sh"
export PATH=$ROOT/tools:$PATH MACOS9_CROSS=$ROOT/target/root
export _PYTHON_HOST_PLATFORM=macos9-ppc _PYTHON_SYSCONFIGDATA_NAME=_sysconfigdata__macos9_
export PYTHONPATH=$ROOT/tools/cross:$ROOT/target/cross:${BUILD_PATH:-$ROOT/target/build-path} PYTHONNOUSERSITE=1
mkdir -p "$ROOT/target/cross" "$ROOT/out/wheels"; cp "$ROOT"/target/root/usr/lib/python3.15/_sysconfig*_macos9_* "$ROOT/target/cross"
export CC=mac-cc CXX=mac-c++ LDSHARED="mac-cc -shared" LDCXXSHARED="mac-c++ -shared" AR=$LLVM_BUILD/bin/llvm-ar CFLAGS="-O2 -DNDEBUG $CFLAGS"
for s in "$@"; do
  s=$(cd "$s" && pwd); rm -rf "$ROOT/target/wheel-work"; cp -R "$s" "$ROOT/target/wheel-work"; cd "$ROOT/target/wheel-work"
  "$HOST_PYTHON" -c '
import importlib, sys, tomllib, os
try: b = tomllib.load(open("pyproject.toml", "rb")).get("build-system", {})
except FileNotFoundError: b = {}
for p in b.get("backend-path", []): sys.path.insert(0, os.path.abspath(p))
if not b.get("build-backend"): sys.path.insert(0, os.getcwd())
name, _, obj = b.get("build-backend", "setuptools.build_meta").partition(":")
m = importlib.import_module(name)
for o in filter(None, obj.split(".")): m = getattr(m, o)
print("made", m.build_wheel(sys.argv[1]))' "$ROOT/out/wheels" > "$ROOT/target/wheel.log" 2>&1 || { tail -30 "$ROOT/target/wheel.log"; exit 1; }
  tail -1 "$ROOT/target/wheel.log"
done
