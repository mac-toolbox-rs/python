# The libraries of tools/build-libs.sh, and none of this computer's.
export PKG_CONFIG=false C_INCLUDE_PATH=$ROOT/target/deps/include LIBRARY_PATH=$ROOT/target/deps/lib
printf '[build_ext]\ndisable_platform_guessing = 1\n' >> setup.cfg
