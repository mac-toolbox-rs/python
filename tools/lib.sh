#!/bin/bash
# lib.sh: builds the C library again from target/sdk as it is now (prepare.sh starts from the SDK and the patches), to try a change of it.
set -e; . "$(dirname "$0")/env.sh"; cd "$ROOT/target/sdk"
export CLANG=$LLVM_BUILD/bin/clang LLVM_SRC=$(dirname "$LLVM_BUILD") PICOLIBC_SRC=$ROOT/target/picolibc
sh runtime/build-libc.sh "$ROOT/target/lib" > ../lib2.log 2>&1 || { grep -A4 "error:" ../lib2.log; exit 1; }
