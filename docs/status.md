# Status

Checked in Mac OS 9.2.1 in QEMU only: not yet in Ptolemy or on a real Mac.

## Works

- `python3` with the standard library, starting in 0.7 s in QEMU; `subprocess`, threads, sockets, `ssl` (OpenSSL 3.5.10, TLS 1.3 with checked
  certificates), `sqlite3`, `curses` (built; not tried in Terminal), `zlib`, `bz2`, `lzma`, `zstd`.
- `pip`: installs and removes wheels from files, and reads PyPI's index over HTTPS.
- Extension modules in C (`tests/spam`), and wheels of packages that build with setuptools (`tools/wheel.sh`).

## Does not work, or differs

- **No `os.fork`, no `multiprocessing`.** The C library's `fork` shares all memory with the "child". `subprocess` uses `posix_spawn`.
- **No `ctypes`** (no libffi), `tkinter`, `resource`, `syslog`, `readline`; `decimal` is the version in Python (slower).
- **Extension modules in C++** are not tried; the ones in Rust neither.
- **Signals do not interrupt a wait** (`signal.alarm` in the middle of a `recv`, say).
- **Threads:** 54 at once with the usual 512 KB stack, more with `threading.stack_size(131072)`: 163. The stacks are in the program's own
  32 MB (`--size` in `tools/build.sh`).
- **Memory:** 127 MB of data on a Mac with 512 MB in the test. Tests that want 256 MB in one piece fail.
- **Randomness:** Mac OS 9 has no strong source of random numbers. `os.urandom` and TLS keys are weaker than elsewhere.
- **File times** are local time, so the `.pyc` files of the library do not check their sources (`unchecked-hash`).

## Faults found on the way

- CPython's HACL* hashes (MD5, SHA-3, BLAKE2b) are wrong on big-endian systems without `<endian.h>`: `htole64` in `lowstar_endianness.h`
  used `htobe32` for `htole32`. Fixed here; to be reported upstream.
- The C library's `lseek` past the end made a file longer at once: SQLite could not make a database. `patches/sdk-lseek.patch`.
- The C library lost what a program had sent just before it closed a socket, unless the other end had read it already.
  `patches/sdk-socket-linger.patch`.
- After no thread could be made for want of memory, the C library refuses every new one for a second: Python tries again for 1.2 s.
- MacBash's `bash` stops with a panic when a variable of the environment is not UTF-8 (tests of `test_bz2`, for example). Not fixed.
