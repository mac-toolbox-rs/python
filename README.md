# Python for Mac OS 9

CPython 3.15.3 on Mac OS 9 (PowerPC), as `python3` in MacBash (`../brush-classic-mac`), with `pip` and wheels with C code.

**This is an unofficial, modified version of Python.** It is not made, reviewed or endorsed by the Python Software Foundation, and this project is not affiliated
with it. "Python" and the Python logos are trademarks or registered trademarks of the Python Software Foundation; the application's icon is a pixelated drawing of the logo.

**This repository cannot be built on its own yet.** The build takes the linker, some libraries and the disk tools from MacBash (`brush-classic-mac`),
whose newest state is not published yet (an earlier one is [macbash](https://github.com/mac-toolbox-rs/macbash)). It also needs the forks [llvm](https://github.com/mac-toolbox-rs/llvm), [mac-sdk](https://github.com/mac-toolbox-rs/mac-sdk) and
[picolibc](https://github.com/mac-toolbox-rs/picolibc) as sibling folders with the names that `tools/env.sh` uses. All of it was tried in QEMU only, with Mac OS 9.2.1.

- `cpython/`: the published source with our changes (`git log -- cpython`; the first commit is the source as published).
- `libs/`: the libraries for its modules: OpenSSL 3.5.10, zlib, SQLite, zstd, and libffi 3.8.3 (for `ctypes` and cffi). bzip2, xz and ncurses come from `../brush-classic-mac/ports`.
- `compat/`: the few C functions that the C library lacks.
- `app/`, `installer/`: the application Python and its installer (below).
- `tools/`: the build. `target/` and `out/` are build outputs.
- `docs/status.md`: what works, what does not, and why.

## License

This project's own code is under the Apache License 2.0 (`LICENSE`). Python and the copies of other projects stay under theirs: `LICENSES.md` lists them.

## Build

```sh
tools/prepare.sh        # the C library (50 s)
tools/build-libs.sh     # zlib, SQLite, zstd, bzip2, xz, ncurses, libffi and the libraries for Pillow
tools/build-openssl.sh  # OpenSSL (20 s)
tools/build-cxx.sh      # the C++ library, for wheels with C++ (15 s)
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

## The application and its installer

```sh
tools/build-app.sh                  # the application Python 3.15, Install Python 3.15, and the program that copies
tools/install-disk.py target/disk   # "Install Python 3.15.img", with the wheels of out/wheels
tools/try-installer.py start        # a Mac with that disk in its CD drive; its start says how to use it
```

**Python 3.15** goes into the Applications folder (`app/version.h` has the name). It is MacBash's Terminal with a header of our own (`app/python.h`; Terminal's `terminal/app.h`
says what it can have): each window is a `python3`, and File > Run File, or a file that is opened with it, starts a program and
leaves its prompt open. `app/icon.py` draws the icon, Python's logo in pixels.

**Install Python 3.15** is MacBash's installer with `installer/product.h`. Python itself, with pip, is always installed; NumPy, Pillow, cffi, PyYAML,
MarkupSafe, uv (from `../uv-classic-mac`, not chosen at first) and more utilities are there to choose. Python needs MacBash's shell and basic utilities, so they are always installed. The packages are as pip leaves them, so that `pip list` and `pip uninstall` know
them. If MacBash is on the Mac already, it stays as it is and only what is missing is added, unless "Update MacBash too" is checked; else it is
installed too. Both need the branch `python-app` of `brush-classic-mac` (`MACBASH` names its folder). The disk holds no SSH keys.

## Wheels

`tools/wheel.sh FOLDER` builds a wheel from a package's source, tagged `cp315-cp315-macos9_ppc`, in `out/wheels`. The package's own
build runs on this computer and compiles with `tools/mac-cc`. `tests/spam` is an example. Packages
that build with Meson or have C++ work too; `packages/NAME.sh` and `NAME.patch` hold what a package needs. On the Mac: `pip install FILE.whl`.

An extension module is a CFM shared library. It takes Python's API and the C library from the program (`tools/api.py` writes the list to
`out/python-api.json`), so both share memory, `errno` and the open files.
