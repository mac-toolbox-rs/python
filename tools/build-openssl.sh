#!/bin/bash
# build-openssl.sh: builds OpenSSL (libs/openssl) for Mac OS 9 in target/openssl, and puts libssl.a, libcrypto.a and the headers in target/deps.
set -e
. "$(dirname "$0")/env.sh"
export PATH=$ROOT/tools:$PATH; b=$ROOT/target/openssl; mkdir -p "$b"; cd "$b"
[ -f Makefile ] || { rm -rf "$b"/*; perl "$ROOT/libs/openssl/Configure" --config="$ROOT/tools/openssl.conf" macos9-ppc --prefix=/usr --openssldir=/etc/ssl --with-rand-seed=getrandom \
  AR="$LLVM_BUILD/bin/llvm-ar" RANLIB="$LLVM_BUILD/bin/llvm-ranlib" no-asm no-shared no-dso no-engine no-module no-legacy no-tests no-apps no-docs no-async no-afalgeng \
  no-ui-console no-quic no-comp no-ssl3 no-dtls no-srp no-sctp no-ktls no-secure-memory no-makedepend no-cms no-ts no-idea no-seed no-rc2 no-rc4 no-rc5 no-mdc2 no-whirlpool no-gost \
  no-camellia no-aria no-sm2 no-sm3 no-sm4 no-bf no-cast no-slh-dsa > configure.log 2>&1 || { tail -30 configure.log; exit 1; }; }
make -k -j"${JOBS:-8}" build_generated > make.log 2>&1 || { grep -m9 -A5 -E "error|\*\*\*" make.log; exit 1; }
make -k -j"${JOBS:-8}" libcrypto.a libssl.a >> make.log 2>&1 || { grep -E "error:|\*\*\*" make.log | cut -c1-200 | awk '!s[$0]++' | head -50; exit 1; }
cp libcrypto.a libssl.a "$ROOT/target/deps/lib"; rm -rf "$ROOT/target/deps/include/openssl"
cp -R "$ROOT/libs/openssl/include/openssl" "$ROOT/target/deps/include"; cp include/openssl/*.h "$ROOT/target/deps/include/openssl"; ls -l libcrypto.a libssl.a
