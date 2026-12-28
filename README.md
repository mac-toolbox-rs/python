# Python for Mac OS 9

CPython 3.15.3 on Mac OS 9 (PowerPC), as `python3` in MacBash (`../brush-classic-mac`), with `pip` and wheels with C code.

- `cpython/`: the published source with our changes (`git log -- cpython`; the first commit is the source as published).
- `libs/`: the libraries for its modules: OpenSSL 3.5.10, zlib, SQLite, zstd, and libffi 3.8.3 (for `ctypes` and cffi). bzip2, xz and ncurses come from `../brush-classic-mac/ports`.
- `compat/`: the few C functions that the C library lacks.
- `patches/`: changes to the SDK's C library that `clang-retro-mac-sdk` does not have yet; `tools/prepare.sh` applies them to a copy.
- `tools/`: the build. `target/` and `out/` are build outputs.
- `docs/status.md`: what works, what does not, and why.

## Build

```sh
tools/prepare.sh        # the C library (50 s)
tools/build-libs.sh     # zlib, SQLite, zstd, bzip2, xz, ncurses, libffi and the libraries for Pillow
tools/build-openssl.sh  # OpenSSL (20 s)
tools/build.sh          # python3 (configure takes a minute the first time)
tools/install.sh        # out/python3.bin and target/root: what goes on the Mac
```

It needs Homebrew's `python3.15` (the build runs a Python of the same version), the clang in `../clang-retro-llvm/build`, and
`../brush-classic-mac` (`host/pef-ld`, `ports/`, and its disk tools).

## Try and test

```sh
tools/try.sh                        # Mac OS 9 in QEMU with Python on it (stays open)
tools/on-mac.sh 30 'python3 -V'     # a command there, with a time limit in seconds
tools/try.sh copy                   # puts a new build on the running Mac
tools/test-disks.sh; tools/test-macs.sh target/log 170 test_int test_ssl    # CPython's own tests, on three Macs
```

## Wheels

`tools/wheel.sh FOLDER` builds a wheel from a package's source, tagged `cp315-cp315-macos9_ppc`, in `out/wheels`. The package's own
build runs on this computer and compiles with `tools/mac-cc`. `tests/spam` is an example. Packages
that build with Meson or have C++ work too; `packages/NAME.sh` and `NAME.patch` hold what a package needs. On the Mac: `pip install FILE.whl`.

An extension module is a CFM shared library. It takes Python's API and the C library from the program (`tools/api.py` writes the list to
`out/python-api.json`), so both share memory, `errno` and the open files.
