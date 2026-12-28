#!/bin/bash
# build.sh: configures (once) and builds CPython for Mac OS 9 in target/python; the program goes to out/python3.bin.
# Delete target/python to configure it anew. The words go to make.
set -e
. "$(dirname "$0")/env.sh"
b=$ROOT/target/python; mkdir -p "$b" "$ROOT/out" "$ROOT/target/compat"
export PATH="$ROOT/tools:$PATH" CONFIG_SHELL=/bin/bash SHELL=/bin/bash CONFIG_SITE=$ROOT/tools/config.site
export CC=mac-cc CXX=mac-c++ AR=$LLVM_BUILD/bin/llvm-ar RANLIB=$LLVM_BUILD/bin/llvm-ranlib NM=$LLVM_BUILD/bin/llvm-nm READELF=: STRIP=true
export CPPFLAGS="-I$ROOT/compat -I$ROOT/target/deps/include" LDFLAGS="-L$ROOT/target/deps/lib" MODULE_BUILDTYPE=static PKG_CONFIG=false
[ "$ROOT/cpython/configure" -nt "$ROOT/cpython/configure.ac" ] || (cd "$ROOT/cpython" && autoconf && rm -rf autom4te.cache)
mac-cc -Os -Wall -c "$ROOT/compat/compat.c" -o "$ROOT/target/compat/compat.o"
export LIBS=$ROOT/target/compat/compat.o
export CURSES_CFLAGS="-I$ROOT/target/deps/include/ncursesw -DNCURSES_WIDECHAR" CURSES_LIBS=-lncursesw
export PANEL_CFLAGS=$CURSES_CFLAGS PANEL_LIBS="-lpanelw -lncursesw"
export MAC_LINK="${MAC_LINK:---main-task --stack 1048576 --size 32768 --min-size 16384}"
cd "$b"
# make does not know the C library's headers: when they have changed (fd_set, say), everything is compiled again
h=$(cd "$ROOT/target/lib/include" && find . -type f | sort | xargs cat | md5 -q)
[ "$h" = "$(cat .headers 2> /dev/null)" ] || { find . -name '*.o' -delete; rm -f libpython3.15.a python.exe; echo "$h" > .headers; }
[ -f Makefile ] && [ "$CONFIG_SITE" -nt Makefile ] && rm -f Makefile # other answers for configure
[ -f Makefile ] || "$ROOT/cpython/configure" --host=powerpc-apple-macos9 --build=aarch64-apple-darwin --with-build-python="$HOST_PYTHON" \
  -C --prefix=/usr --disable-test-modules --without-ensurepip --with-pkg-config=no --disable-ipv6 --with-openssl="$ROOT/target/deps" --with-ssl-default-suites=openssl --without-readline --without-frame-pointers OPT="-DNDEBUG -O2 -Wall" \
  --with-tzpath=/usr/share/zoneinfo > configure.log 2>&1 || { tail -30 configure.log; exit 1; }
say() { grep -E "error|undefined|\*\*\*" -A5 make.log | cut -c1-300 | head -${LINES_SHOWN:-70}; exit 1; }
make -k -j"${JOBS:-8}" ${1:+"$@"} libpython3.15.a > make.log 2>&1 || say
# The program exports Python's API and the C library to the extension modules (tools/api.py).
python3 "$ROOT/tools/api.py" libpython3.15.a api.new && { cmp -s api.new "$ROOT/out/python-api.json" || { cp api.new "$ROOT/out/python-api.json"; rm -f python.exe; }; }
[ -z "$(find "$ROOT/target/lib" -name "*.a" -newer python.exe 2> /dev/null | head -1)" ] || rm -f python.exe # a new C library
export MAC_LINK="$MAC_LINK --plugin-host $ROOT/out/python-api.json"
make -k -j"${JOBS:-8}" ${1:+"$@"} python.exe >> make.log 2>&1 || say
cp python.exe "$ROOT/out/python3.bin"
