#!/bin/bash
# build-cxx.sh: builds the C++ library for wheels with C++ (libc++, libc++abi, libunwind) in target/cxx, over our C library, with the SDK's
# script and the LLVM source that brush-classic-mac's tools/build-llvm.sh unpacked. It is a build of our own so that its files, and
# the wheels with them, do not name this computer's folders. Takes a minute.
set -e
. "$(dirname "$0")/env.sh"
src=${LLVM_SRC:-$BRUSH/target/pef-ld/src} out=$ROOT/target/cxx
[ -d "$src/libcxx" ] || { echo "no source of LLVM in $src: run tools/build-llvm.sh in brush-classic-mac, or set LLVM_SRC"; exit 1; }
rm -rf "$out"; mkdir -p "$out"; cp -Rp "$ROOT/target/lib/" "$out/"
# clang adds these words to its own (the last that fits counts)
export CCC_OVERRIDE_OPTIONS="# +-ffile-prefix-map=$HOME=/home +-ffile-prefix-map=$PROJECTS=/src +-ffile-prefix-map=$src=/src/llvm"
CLANG=$LLVM_BUILD/bin/clang CPUS=ppc LLVM_SRC=$src sh "$ROOT/target/sdk/runtime/build-libcxx.sh" "$out" > "$ROOT/target/cxx.log" 2>&1 || { tail -20 "$ROOT/target/cxx.log"; exit 1; }
! LC_ALL=C grep -laF "$HOME/" "$out"/ppc/libc++*.a "$out"/ppc/libunwind.a || { echo "the files above name folders of this computer"; exit 1; }
tail -1 "$ROOT/target/cxx.log"
