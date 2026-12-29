# Licenses

This project's own code is under the [Apache License 2.0](LICENSE). It is everything that is not in the list below: `app/`, `compat/`, `docs/`, `installer/`,
`tests/`, `tools/` and the scripts in `packages/`.

The rest are copies of other projects, with changes for Mac OS 9. Each stays under its own license, and so do our changes to it and the files that we added in its folder.

| Folder | What it is | License | Text |
|---|---|---|---|
| `cpython/` | CPython 3.15.3 | the license of the Python Software Foundation; parts are under others that go with it | [LICENSE](cpython/LICENSE), [the parts](cpython/Doc/license.rst) |
| `libs/openssl/` | OpenSSL | Apache 2.0 | [LICENSE.txt](libs/openssl/LICENSE.txt) |
| `libs/zlib/` | zlib | zlib | [LICENSE](libs/zlib/LICENSE) |
| `libs/sqlite/` | SQLite | public domain | [sqlite.org](https://www.sqlite.org/copyright.html) |
| `libs/zstd/` | zstd | BSD 3-clause | [LICENSE](libs/zstd/LICENSE) |
| `libs/libffi/` | libffi | MIT | [LICENSE](libs/libffi/LICENSE) |
| `libs/jpeg/` | libjpeg-turbo | IJG, BSD 3-clause and zlib | [LICENSE.md](libs/jpeg/LICENSE.md), [README.ijg](libs/jpeg/README.ijg) |
| `libs/freetype/` | FreeType | FreeType License, or GPL 2 | [LICENSE.TXT](libs/freetype/LICENSE.TXT), [FTL.TXT](libs/freetype/FTL.TXT) |
| `libs/webp/` | libwebp | BSD 3-clause | [COPYING](libs/webp/COPYING), [PATENTS](libs/webp/PATENTS) |
| `libs/tiff/` | libtiff | libtiff | [LICENSE.md](libs/tiff/LICENSE.md) |
| `packages/*.patch` | changes to cffi, NumPy and Pillow | those of the packages: MIT-0, BSD 3-clause (parts under others) and MIT-CMU | in the packages |

What we changed in a copy: `git log -- FOLDER`; its first commit is the source as published. `docs/status.md` describes the changes.

**The name and the logo.** "Python" and the Python logos are trademarks or registered trademarks of the Python Software Foundation. The Apache License covers
neither them nor the icon that `app/icon.py` draws after the logo.

The installer's disk has more in it: the packages, uv, and MacBash with git and other programs. `tools/licenses.py` collects the license texts of all of it, and the
disk installs them to `/usr/share/licenses`.
