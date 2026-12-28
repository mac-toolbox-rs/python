#!/bin/bash
# build-libs.sh [NAME...]: builds the libraries that CPython's modules use, for Mac OS 9, in target/deps:
# zlib, sqlite, zstd and libffi from libs/ (and jpeg, webp, tiff and freetype, for the wheel of Pillow), and bz2, lzma, ncurses and panel from brush-classic-mac/ports.
set -e
. "$(dirname "$0")/env.sh"
export PATH=$ROOT/tools:$PATH
D=$ROOT/target/deps; mkdir -p "$D/include" "$D/lib" "$D/log"; P=$BRUSH/ports
# library NAME FLAGS SOURCES...: compiles the sources and makes lib/libNAME.a
library() {
  local name=$1; export FLAGS=$2; shift 2; local o=$D/obj/$name; rm -rf "$o"; mkdir -p "$o"
  printf '%s\n' "$@" | xargs -P 6 -n 1 sh -c 'o=$0; f=$1; shift; mac-cc -Os -w -DNDEBUG -fno-strict-aliasing $FLAGS -c "$f" -o "$o/$(echo "$f" | tr / _ | tail -c 100).o"' "$o" > "$D/log/$name" 2>&1 ||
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
# libffi, for ctypes and cffi. Its configure script does not know this system: these are the answers.
ffi() {
  cd "$ROOT/libs/libffi"; local g=$D/obj/ffi-include; mkdir -p "$g"
  sed 's/@VERSION@/3.8.3/; s/@TARGET@/POWERPC_AIX/; s/@HAVE_LONG_DOUBLE@/0/; s/@FFI_EXEC_TRAMPOLINE_TABLE@/0/; s/@FFI_VERSION_STRING@/3.8.3/; s/@FFI_VERSION_NUMBER@/30803/' include/ffi.h.in > "$g/ffi.h"
  cp src/powerpc/ffitarget.h "$g"
  printf '#define %s\n' "HAVE_ALLOCA_H 1" "HAVE_MEMCPY 1" "HAVE_STDINT_H 1" "HAVE_INTTYPES_H 1" "STDC_HEADERS 1" "SIZEOF_DOUBLE 8" "SIZEOF_LONG_DOUBLE 8" "SIZEOF_SIZE_T 4" "WORDS_BIGENDIAN 1" "FFI_HIDDEN" > "$g/fficonfig.h"
  library ffi "-I$g -Iinclude -Isrc" src/{prep_cif,types,closures,raw_api,java_raw_api,tramp}.c src/powerpc/{ffi_darwin,macos9}.c
  cp "$g/ffi.h" "$g/ffitarget.h" "$D/include"
}
# For Pillow. Each has a configure script or CMake files of its own: these are the answers.
jpeg() {
  cd "$ROOT/libs/jpeg/src"; local g=$D/obj/jpeg-include; mkdir -p "$g"
  sed 's/@JPEG_LIB_VERSION@/62/; s/@VERSION@/3.2.2/; s/@LIBJPEG_TURBO_VERSION_NUMBER@/3002002/; s/#cmakedefine \(.*_ARITH_CODING_SUPPORTED\) 1/#define \1 1/; /#cmakedefine/d' jconfig.h.in > "$g/jconfig.h"
  sed 's/@BUILD@/macos9/; s/@HIDDEN@//; s/@INLINE@/inline __attribute__((always_inline))/; s/@THREAD_LOCAL@/__thread/; s/@CMAKE_PROJECT_NAME@/libjpeg-turbo/; s/@VERSION@/3.2.2/; s/@SIZE_T@/4/; s/@SIMD_ARCHITECTURE@/NONE/
    s/#cmakedefine \(.*_ARITH_CODING_SUPPORTED\) 1/#define \1 1/; s/#cmakedefine HAVE_BUILTIN_CTZL/#define HAVE_BUILTIN_CTZL/; /#cmakedefine/d' jconfigint.h.in > "$g/jconfigint.h"
  sed 's/@COPYRIGHT_YEAR@/1991-2026/' jversion.h.in > "$g/jversion.h"
  library jpeg "-O2 -I$g -I." $(sed -n '/^set(JPEG_SOURCES/,/)/p' ../CMakeLists.txt | grep -o 'src/[^ )]*\.c' | sed 's/^src.//') jaricom.c jcarith.c jdarith.c
  cp jpeglib.h jmorecfg.h jerror.h "$g/jconfig.h" "$D/include"
}
webp() {
  cd "$ROOT/libs/webp"
  library sharpyuv "-O2 -I. -Isrc" sharpyuv/*.c
  library webp "-O2 -DWORDS_BIGENDIAN -DWEBP_NEAR_LOSSLESS=1 -I. -Isrc" src/{dec,enc,dsp,utils}/*.c
  library webpdemux "-O2 -DWORDS_BIGENDIAN -I. -Isrc" src/demux/*.c
  library webpmux "-O2 -DWORDS_BIGENDIAN -I. -Isrc" src/mux/*.c
  mkdir -p "$D/include/webp"; cp src/webp/{decode,encode,types,mux,mux_types,demux}.h "$D/include/webp"
}
tiff() {
  cd "$ROOT/libs/tiff/libtiff"; local g=$D/obj/tiff-include; mkdir -p "$g"; local on='CCITT JPEG LOGLUV LZW NEXT OJPEG PACKBITS PIXARLOG THUNDER ZIP LZMA WEBP ZSTD SUBIFD' n e=
  for n in $on; do e="$e;s/#cmakedefine ${n}_SUPPORT 1/#define ${n}_SUPPORT 1/"; done
  for n in HAVE_IEEEFP DEFAULT_EXTRASAMPLE_AS_ALPHA CHECK_JPEG_YCBCR_SUBSAMPLING DEFER_STRILE_LOAD CHUNKY_STRIP_READ_SUPPORT HAVE_ASSERT_H HAVE_FCNTL_H HAVE_FSEEKO HAVE_STRINGS_H HAVE_SYS_TYPES_H HAVE_UNISTD_H; do e="$e;s/#cmakedefine $n 1/#define $n 1/"; done
  for n in 8 16 32 64; do e="$e;s/@TIFF_INT${n}_T@/int${n}_t/;s/@TIFF_UINT${n}_T@/uint${n}_t/"; done
  e="$e;s/@TIFF_SSIZE_T@/int32_t/;s/@HOST_BIG_ENDIAN@/1/;s/#cmakedefine STRIPCHOP_DEFAULT.*/#define STRIPCHOP_DEFAULT TIFF_STRIPCHOP/;s/@SIZEOF_SIZE_T@/4/;s/#cmakedefine STRIP_SIZE_DEFAULT.*/#define STRIP_SIZE_DEFAULT 8192/"
  e="$e;s/@TIFF_MAX_DIR_COUNT@/1048576/;s/#cmakedefine01 WORDS_BIGENDIAN/#define WORDS_BIGENDIAN 1/;s/#cmakedefine01 HAVE_DECL_OPTARG/#define HAVE_DECL_OPTARG 1/;s/@PACKAGE[A-Z_]*@/tiff/;s/@LIBJPEG_12_PATH@//;/#cmakedefine/d"
  sed "$e" tiffconf.h.cmake.in > "$g/tiffconf.h"; sed "$e" tif_config.h.cmake.in > "$g/tif_config.h"
  library tiff "-O2 -I$g -I. -I$D/include" $(sed -n '/^libtiff_la_SOURCES/,/^$/p' Makefile.am | grep -o 'tif_[a-z0-9_]*\.c' | grep -v win32) tif_unix.c
  cp tiff.h tiffio.h tiffvers.h "$g/tiffconf.h" "$D/include"
}
freetype() {
  cd "$ROOT/libs/freetype"
  library freetype "-O2 -DFT2_BUILD_LIBRARY -DFT_CONFIG_OPTION_SYSTEM_ZLIB -Iinclude -I$D/include" src/base/ft{system,init,debug,base,bbox,glyph,bdf,bitmap,cid,fstype,gasp,gxval,mm,otval,patent,pfr,stroke,synth,type1,winfnt}.c \
    src/{autofit/autofit,bdf/bdf,cff/cff,cid/type1cid,gzip/ftgzip,hvf/hvf,lzw/ftlzw,pcf/pcf,pfr/pfr,psaux/psaux,pshinter/pshinter,psnames/psnames,raster/raster,sdf/sdf,sfnt/sfnt,smooth/smooth,svg/svg,truetype/truetype,type1/type1,type42/type42,winfonts/winfnt}.c
  cp -R include/ft2build.h include/freetype "$D/include"
}
# The library that build-ports.sh made for nano and less, and its panels.
ncurses() {
  local n=$BRUSH/target/ports/ncurses; [ -f "$n/lib/libncursesw.a" ] || "$BRUSH/tools/build-ports.sh" ncurses
  cp "$n/lib/libncursesw.a" "$D/lib"; mkdir -p "$D/include/ncursesw"; cp "$n"/include/{curses,term,unctrl,ncurses_dll}.h "$D/include/ncursesw"
  cp "$P/ncurses/panel/panel.h" "$D/include/ncursesw"
  cd "$P/ncurses/panel"; library panelw "-DHAVE_CONFIG_H -D_GNU_SOURCE -I$n/include -I. -I$P/ncurses/include -I$P/ncurses/ncurses" panel.c p_*.c
}
for t in "${@:-zlib sqlite zstd bz2 lzma ncurses ffi jpeg webp tiff freetype}"; do for n in $t; do ($n); done; done
ls -l "$D/lib"
