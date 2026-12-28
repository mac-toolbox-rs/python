# libffi is in target/deps (tools/build-libs.sh); there is no pkg-config for this system
export PKG_CONFIG=false CFLAGS="$CFLAGS -I$ROOT/target/deps/include" LDFLAGS="-L$ROOT/target/deps/lib"
