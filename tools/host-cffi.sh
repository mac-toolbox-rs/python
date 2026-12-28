#!/bin/bash
# host-cffi.sh CFFI-SOURCE PYCPARSER-WHEEL: puts cffi for this computer's Python into target/build-path, for packages whose build runs it
# (cffi_modules). The Mac's own cffi is made by wheel.sh.
set -e; s=$(cd "$1" && pwd) w=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); . "$(dirname "$0")/env.sh"; b=$ROOT/target/build-path
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; cp -R "$s" "$t/src"; cd "$t/src"
CFLAGS="-w -I$(xcrun --show-sdk-path)/usr/include/ffi" PYTHONPATH=$b "$HOST_PYTHON" -c 'import setuptools.build_meta as m; m.build_wheel("..")' > "$ROOT/target/hostcffi.log" 2>&1 || { tail "$ROOT/target/hostcffi.log"; exit 1; }
rm -rf "$b"/{cffi,cffi-*,_cffi_backend*,pycparser,pycparser-*}; unzip -qo "$t"/cffi-*.whl -d "$b"; unzip -qo "$w" -d "$b"; ls -d "$b"/{cffi,pycparser}-*
