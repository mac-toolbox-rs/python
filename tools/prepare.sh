#!/bin/bash
# prepare.sh: builds the C library for the programs of this project, in target/lib, with the clang that env.sh names.
set -e
. "$(dirname "$0")/env.sh"
cd "$ROOT"; rm -rf target/sdk target/picolibc target/lib; mkdir -p target/sdk target/picolibc
git -C "$SDK" archive "$SDK_REF" | tar x -C target/sdk
git -C "$PICOLIBC" archive "$PICOLIBC_REF" | tar x -C target/picolibc
# changes that the SDK and picolibc do not have yet
for f in patches/sdk-*.patch; do patch -s -p1 -d target/sdk < "$f"; done
for f in patches/picolibc-*.patch; do patch -s -p1 -d target/picolibc < "$f"; done
export CLANG=$LLVM_BUILD/bin/clang LLVM_SRC=$(dirname "$LLVM_BUILD") PICOLIBC_SRC=$ROOT/target/picolibc
(cd target/sdk && sh runtime/build.sh "$ROOT/target/lib" && sh runtime/build-libc.sh "$ROOT/target/lib") > target/lib.log 2>&1 ||
  { tail -20 target/lib.log; exit 1; }
echo "prepared: target/lib with $("$CLANG" --version | head -1)"
