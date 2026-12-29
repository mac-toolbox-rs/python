# Status

Checked in Mac OS 9.2.1 in QEMU only: not yet in Ptolemy or on a real Mac.

## Works

- `python3` with the standard library, starting in 0.7 s in QEMU; the prompt, with history and colours; `subprocess`, threads, `asyncio`,
  sockets, `ssl` (OpenSSL 3.5.10, TLS 1.3 with checked certificates), `sqlite3`, `curses`, `zlib`, `bz2`, `lzma`, `zstd`.
- Ctrl-C ends whatever Python waits for (a sleep, a socket, a child, a lock), and the shell sees 130.
- `pip`: installs and removes wheels from files, and reads PyPI's index over HTTPS. `python3 -m venv`, with `pip` in it.
- Extension modules in C (`tests/spam`), and wheels of packages that build with setuptools (`tools/wheel.sh`): MarkupSafe 3.0.4 with
  its C module, and PyYAML 6.0.5 (its own loader in Python, without libyaml).
- NumPy 2.5.5 (`packages/numpy.*`): plain C loops without AltiVec or BLAS. Checks (`tests/numpy_check.py`) of arithmetic in all types, linear
  algebra, FFT, random numbers, files and floating-point warnings pass; NumPy's own tests have not been run (they need pytest).

- `ctypes`, with libffi 3.8.3 (`libs/libffi`): `CDLL(None)` is the C library and `pythonapi` Python's, and `ctypes.ToolboxDLL("InterfaceLib")`
  (ours) the Macintosh Toolbox, whose functions are called on the program's main thread, since Python itself runs in a preemptive task.
  Mac OS can call Python functions too (`tests/ctypes_check.py`). CPython's `test_ctypes`: 626 tests, one failure (it needs `_testcapi`);
  left out were two with strings of 32 MB, and one with 320 interpreters (3 at once work).
- What is built does not name this computer's folders (`-ffile-prefix-map` in `tools/mac-cc`; `tools/install.sh` rewrites how Python was built, and stops if a path is left; `tools/install-disk.py` lists files on the disk that have one).
- The application Python in the Applications folder, and its installer (README.md). Tried in QEMU with Mac OS 9.2.1: on a Mac without MacBash;
  on one with the MacBash of 2026-12-27, whose 151 files were the same afterwards; and with "Update MacBash too".
- uv 0.14.0 on the installer's disk (not chosen at first), with the wheels in `/usr/share/wheels`: `uv venv` and `uv pip install --offline numpy pillow` work. In QEMU the environment
  takes seconds (`python3 -m venv`: two minutes); the installation takes as long as pip's, 2.5 to 3 minutes for NumPy and Pillow.
- Pillow 13.0.0 (`packages/pillow.*`): PNG, JPEG, WebP, TIFF (with LZW, Deflate, JPEG, Zstandard, LZMA and fax compression), GIF, BMP and
  the formats in Python, and text in TrueType fonts. Not built: JPEG 2000, AVIF, colour profiles (`ImageCms`), complex text layout (Raqm).
  `tests/pillow_check.py` compares with pictures from Pillow's tests; the tests themselves need pytest. Plain C, no AltiVec.
- `cffi` 2.1.1 with `pycparser` 3.12, with libraries opened at run time (`tests/cffi_check.py`) and with C code compiled into a wheel
  (`tests/ffipkg-1.0`; `tools/host-cffi.sh` gives this computer the half that such a build runs). cffi's own tests need pytest.

## Does not work, or differs

- **No `os.fork`, no `multiprocessing`.** The C library's `fork` shares all memory with the "child". `subprocess` and `os.spawn*` use
  `posix_spawn`.
- **No `tkinter`**, `resource`, `syslog`, `readline`; `decimal` is the version in Python (slower).
- **No links and no permission bits.** `os.link` and `os.symlink` are not there, so `tarfile` and others copy instead. `os.chmod` only
  changes whether a file can be written.
- **No `signal.alarm`.** A signal ends a wait only when it is for the main thread. A blocking `sendall` to someone who does not read
  goes on until its present 32 KB or less are taken.
- **`ctypes`:** `ctypes.util.find_library` finds nothing. A Toolbox function called through `CDLL` instead of `ToolboxDLL` can freeze the Mac;
  cffi has no such class, so it is not for the Toolbox. No `complex` in C calls.
- **Extension modules in Rust** are not tried.
- **Threads:** 54 at once with the usual 512 KB stack, more with `threading.stack_size(131072)`: 163. The stacks are in the program's own
  32 MB (`--size` in `tools/build.sh`). A program whose threads wait for ones that could not start waits for ever at its end, as anywhere.
- **Memory:** 128 MB in one piece on a Mac with 512 MB works, 256 MB does not. `lzma` with preset 9 wants 674 MB.
- **Network:** 8 connections can wait for `accept`; more at the same moment are refused. No IPv6. A connection to the Mac itself comes
  from its own address, not from 127.0.0.1. Unix sockets and named pipes connect only while the other side is waiting, so not both ends
  in one thread.
- **Files:** 256 open at once; paths of 1024 bytes at most.
- **Exit codes:** a program that ends itself with `abort` gives 134 (128 + 6), not -6.
- **Randomness:** Mac OS 9 has no strong source of random numbers. `os.urandom` and TLS keys are weaker than elsewhere.
- **File times** are local time, so the `.pyc` files of the library do not check their sources (`unchecked-hash`).
- Python copied for a second run at the same time (`python3 xxxxxxxx.1`): Mac OS runs a program file once, so the C library starts a copy.

## CPython's own tests

`tools/test-macs.sh` runs them. On 2026-12-27, in QEMU, with the build before `sdk-pty`, `sdk-dlopen` and `sdk-fenv`: 89 of 131
modules without a failure, 34 with some, 8 did not end in their time (`test_zipfile`, which was given 170 s, `test_asyncio.test_events`, `test_asyncio.test_sslproto`, `test_asyncio.test_streams`, `test_asyncio.test_ssl`, `test_logging`, `test_threading`, `test_subprocess`).
Most failures come from the limits above, or from modules for tests that are not built (`_testcapi`, `_testinternalcapi`). Not explained
yet: the asyncio tests that hang or fail over TLS and `sendfile`, and `bunzip2` (MacBash's) that ends with 101 in `test_bz2`.

## Faults found on the way

In CPython (to be reported upstream):

- The HACL* hashes (MD5, SHA-3, BLAKE2b) are wrong on big-endian systems without `<endian.h>`: `htole64` in `lowstar_endianness.h`
  used `htobe32` for `htole32`.

In cffi and ctypes, for this system (`packages/cffi.patch`, `Lib/ctypes/_layout.py`): the size of a structure that starts with a `double`
is a multiple of 8 on a PowerPC Mac, though it is aligned to 4. AIX has the same rule.

LLVM does not assemble files with AIX's directives (`.csect`), not even its own output, so the assembly of libffi is in C functions
(`libs/libffi/src/powerpc/macos9.c`). libffi's own test programs: 227 of 228 pass; `generic_offsets_laid_out` fails as libffi's layout
for AIX does not use the alignment that is declared for a union inside a structure. `tests/ffi_gen.py` makes programs with random calls.

In the SDK's C library (they were `patches/` here; in `mac-toolbox-rs/mac-sdk` since pull request 26 and in `picolibc` since pull request 3, 2026-12-28; the socket ones also concern MacBash's
network programs):

| Patch | What |
|---|---|
| `sdk-socket` | Closing lost what was sent just before; listeners that were opened and closed quickly left ports in use or froze the Mac; sends that do not wait (up to 8, with 16 KB); a refused connection says so; `SOCK_CLOEXEC`; signals end waits |
| `sdk-spawn` | A child with an environment of its own still finds `/`; a signal ends `waitpid` |
| `sdk-posix` | `select` with 256 descriptors, also for libraries built for 64; a signal ends `pause`; `tcsetattr` lets the output out before it changes how newlines are sent (else the prompt came in the wrong column) |
| `sdk-pty` | The other side of that |
| `sdk-dlopen` | The constructors of a plug-in's C++ objects run (`tools/module-start.c`); a plug-in that is open already is not loaded a second time, with data of its own; `dlsym` finds what the program exports; `dlopen("InterfaceLib")` opens a library of the system |
| `sdk-fenv` | `fenv.h` had no flags on PowerPC (it was the 68k's): `fetestexcept` and the others did nothing |
| `sdk-fd` | `lseek` past the end does not make the file longer; `O_CREAT` and `O_EXCL` on a folder; `/dev/null` can seek |
| `sdk-dir` | `getcwd` of a path that is too long; `opendir("")` |
| `sdk-files` | 128 open files can be deleted, not 16 |
| `picolibc-descriptors` | 256 descriptors |

- The merged C library (`mac-sdk` 5961ca1, `picolibc` afbb13f) without patches of ours: 43 of CPython's test files in QEMU give the results of before. `test_smtplib`'s
  `testLineTooLong` fails now and then, with the old library too. On a busy computer several tests run out of time: repeat them alone.
- The installer's disk of 2026-12-28, 20:36, is built on `mac-sdk` a3fa0ce. Later commits of `mac-sdk` (from pull request 25, 68k) need a clang with `llvm` pull request 12: with an
  older one, `SDK_REF=a3fa0ce tools/prepare.sh`. Tried in QEMU: a clean Mac, the utilities added afterwards, and an update of a Mac with the application "Python", which becomes
  "Python 3.15" (an alias of it still works).
- Licenses: `tools/licenses.py` collects the texts of everything on the disk, with those of the Rust crates that are linked in; `tools/install-disk.py` runs it. The disk has them, and they
  are installed to `/usr/share/licenses`. Open before the disk is given away: the source of MacBash's programs as they are on this disk (git, make, nano, gzip and patch are under the GPL;
  their own files are the same as in the published `macbash`, its build scripts are older).
- git (GPL 2 only) speaks https through `git-remote-http`, with curl, `rustls` and RustCrypto, all of which can be used under MIT, ISC or BSD licenses. `ring`, whose Apache 2.0 parts would not go
  with GPL 2, is in cargo's metadata but not in the program: `cargo tree -i ring` finds nothing for this target, and `librustls_ffi.a` has no member of it.
- After no thread could be made for want of memory, the C library refuses every new one for a second: Python tries again for 1.2 s.

In MacBash: `bash` stops with a panic when a variable of the environment is not UTF-8. Not fixed; most of `test_subprocess`'s failures.
