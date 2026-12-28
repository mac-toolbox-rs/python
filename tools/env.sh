# Sourced by the other scripts: where the sibling projects are.
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
export CLASSIC_MAC_PROJECTS=${CLASSIC_MAC_PROJECTS:-$(dirname "$ROOT")}
PROJECTS=$CLASSIC_MAC_PROJECTS
BRUSH=$PROJECTS/brush-classic-mac
# With the installer and Terminal that other products can use (its branch python-app, until that is merged)
MACBASH=${MACBASH:-$PROJECTS/brush-classic-mac/.claude/worktrees/python-app}
# The toolchain of MacBash and CodeWyrm: this clang, and the newer linker that brush-classic-mac built.
export LLVM_BUILD=${LLVM_BUILD:-$PROJECTS/clang-retro-llvm/build} PEF_LD=${PEF_LD:-$BRUSH/host/pef-ld}
SDK=$PROJECTS/clang-retro-mac-sdk;           SDK_REF=${SDK_REF:-long-name-guard}
PICOLIBC=$PROJECTS/clang-retro-picolibc;     PICOLIBC_REF=${PICOLIBC_REF:-fork/main}
export MAC_LIB=${MAC_LIB:-$ROOT/target/lib} MAC_SDK=${MAC_SDK:-$ROOT/target/sdk}
export MAC_UNWIND=$PROJECTS/toolchain-macos9/test-programs/rust-std/clib/gc/ppc
HOST_PYTHON=${HOST_PYTHON:-/opt/homebrew/bin/python3.15}      # has to be the same version as cpython/
