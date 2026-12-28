# Status

Checked in Mac OS 9.2.1 in QEMU only: not yet in Ptolemy or on a real Mac.

## Works

- `python3` with the standard library, starting in 0.7 s in QEMU; the prompt, with history and colours; `subprocess`, threads, `asyncio`,
  sockets, `ssl` (OpenSSL 3.5.10, TLS 1.3 with checked certificates), `sqlite3`, `curses`, `zlib`, `bz2`, `lzma`, `zstd`.
- Ctrl-C ends whatever Python waits for (a sleep, a socket, a child, a lock), and the shell sees 130.
- `pip`: installs and removes wheels from files, and reads PyPI's index over HTTPS. `python3 -m venv`, with `pip` in it.
- Extension modules in C (`tests/spam`), and wheels of packages that build with setuptools (`tools/wheel.sh`): MarkupSafe 3.0.4 with
  its C module, and PyYAML 6.0.5 (its own loader in Python, without libyaml).

## Does not work, or differs

- **No `os.fork`, no `multiprocessing`.** The C library's `fork` shares all memory with the "child". `subprocess` and `os.spawn*` use
  `posix_spawn`.
- **No `ctypes`** (no libffi), `tkinter`, `resource`, `syslog`, `readline`; `decimal` is the version in Python (slower).
- **No links and no permission bits.** `os.link` and `os.symlink` are not there, so `tarfile` and others copy instead. `os.chmod` only
  changes whether a file can be written.
- **No `signal.alarm`.** A signal ends a wait only when it is for the main thread. A blocking `sendall` to someone who does not read
  goes on until its present 32 KB or less are taken.
- **Extension modules in C++** are not tried; the ones in Rust neither.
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

`tools/test-macs.sh` runs them. TESTRESULTS

## Faults found on the way

In CPython (to be reported upstream):

- The HACL* hashes (MD5, SHA-3, BLAKE2b) are wrong on big-endian systems without `<endian.h>`: `htole64` in `lowstar_endianness.h`
  used `htobe32` for `htole32`.

In the SDK's C library (`patches/`, to be offered to `mac-toolbox-rs/mac-sdk` and `picolibc`; the socket ones also concern MacBash's
network programs):

| Patch | What |
|---|---|
| `sdk-socket` | Closing lost what was sent just before; listeners that were opened and closed quickly left ports in use or froze the Mac; sends that do not wait (up to 8, with 16 KB); a refused connection says so; `SOCK_CLOEXEC`; signals end waits |
| `sdk-spawn` | A child with an environment of its own still finds `/`; a signal ends `waitpid` |
| `sdk-posix` | `select` with 256 descriptors, also for libraries built for 64; a signal ends `pause`; `tcsetattr` lets the output out before it changes how newlines are sent (else the prompt came in the wrong column) |
| `sdk-pty` | The other side of that |
| `sdk-fd` | `lseek` past the end does not make the file longer; `O_CREAT` and `O_EXCL` on a folder; `/dev/null` can seek |
| `sdk-dir` | `getcwd` of a path that is too long; `opendir("")` |
| `sdk-files` | 128 open files can be deleted, not 16 |
| `picolibc-descriptors` | 256 descriptors |

- After no thread could be made for want of memory, the C library refuses every new one for a second: Python tries again for 1.2 s.

In MacBash: `bash` stops with a panic when a variable of the environment is not UTF-8. Not fixed; most of `test_subprocess`'s failures.
