#!/bin/bash
# build-libs.sh [NAME...]: builds the libraries that CPython's modules use, for Mac OS 9, in target/deps:
# zlib, sqlite and zstd from libs/, and bz2, lzma, ncurses and panel from brush-classic-mac/ports.
set -e
. "$(dirname "$0")/env.sh"
export PATH=$ROOT/tools:$PATH
D=$ROOT/target/deps; mkdir -p "$D/include" "$D/lib" "$D/log"; P=$BRUSH/ports
# library NAME FLAGS SOURCES...: compiles the sources and makes lib/libNAME.a
library() {
  local name=$1; export FLAGS=$2; shift 2; local o=$D/obj/$name; rm -rf "$o"; mkdir -p "$o"
  printf '%s\n' "$@" | xargs -P 6 -n 1 sh -c 'o=$0; f=$1; shift; mac-cc -Os -w -fno-strict-aliasing $FLAGS -c "$f" -o "$o/$(echo "$f" | tr / _ | tail -c 100).o"' "$o" > "$D/log/$name" 2>&1 ||
    { grep -m5 -A6 error: "$D/log/$name"; exit 1; }
  rm -f "$D/lib/lib$name.a"; "$LLVM_BUILD/bin/llvm-ar" rcs "$D/lib/lib$name.a" "$o"/*.o
}
zlib() { cd "$ROOT/libs/zlib"; library z "-DHAVE_UNISTD_H -DZ_HAVE_UNISTD_H" *.c; cp zlib.h zconf.h "$D/include"; }
sqlite() {
  cd "$ROOT/libs/sqlite"
  library sqlite3 "-DSQLITE_THREADSAFE=1 -DSQLITE_OMIT_WAL -DSQLITE_MAX_MMAP_SIZE=0 -DSQLITE_OMIT_LOAD_EXTENSION -DSQLITE_ENABLE_FTS5 -DHAVE_USLEEP=1 -DSQLITE_DEFAULT_MEMSTATUS=0" sqlite3.c
  cp sqlite3.h sqlite3ext.h "$D/include"
}
zstd() { cd "$ROOT/libs/zstd/lib"; library zstd "-DZSTD_DISABLE_ASM -DZSTD_LEGACY_SUPPORT=0" {common,compress,decompress,dictBuilder}/*.c; cp zstd.h zstd_errors.h zdict.h "$D/include"; }
bz2() { cd "$P/bzip2"; library bz2 "-D_FILE_OFFSET_BITS=64" {blocksort,huffman,crctable,randtable,compress,decompress,bzlib}.c; cp bzlib.h "$D/include"; }
lzma() {
  cd "$P/xz"; local d=src/liblzma
  library lzma "-DHAVE_CONFIG_H -DTUKLIB_SYMBOL_PREFIX=lzma_ -I$P/compat/xz -Isrc/common $(printf -- '-I%s ' $d/{api,common,check,lz,rangecoder,lzma,delta,simple})" \
    $(ls $d/{common,check,lz,rangecoder,lzma,delta,simple}/*.c src/common/{tuklib_physmem,tuklib_cpucores}.c | grep -vE "tablegen|_small|crc32_x86|_mt\.c|outqueue|fastpos_table_|hardware_cputhreads")
  cp -R $d/api/lzma.h $d/api/lzma "$D/include"
}
# The library that build-ports.sh made for nano and less, and its panels.
ncurses() {
  local n=$BRUSH/target/ports/ncurses; [ -f "$n/lib/libncursesw.a" ] || "$BRUSH/tools/build-ports.sh" ncurses
  cp "$n/lib/libncursesw.a" "$D/lib"; mkdir -p "$D/include/ncursesw"; cp "$n"/include/{curses,term,unctrl,ncurses_dll}.h "$D/include/ncursesw"
  cp "$P/ncurses/panel/panel.h" "$D/include/ncursesw"
  cd "$P/ncurses/panel"; library panelw "-DHAVE_CONFIG_H -D_GNU_SOURCE -I$n/include -I. -I$P/ncurses/include -I$P/ncurses/ncurses" panel.c p_*.c
}
for t in "${@:-zlib sqlite zstd bz2 lzma ncurses}"; do for n in $t; do ($n); done; done
ls -l "$D/lib"
