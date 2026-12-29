#!/usr/bin/env python3
"""licenses.py [OUT]: collects the license texts of everything on the installer's disk, in OUT (out/licenses): one folder for each package of the
disk, and in it one for each thing that the package is made of. tools/install-disk.py puts them into /usr/share/licenses. It fails when a text is
missing.

The wheels bring their own texts (in their folders .dist-info), so here is only what is linked into them. The Rust crates are those that cargo
links into the programs for this target. MACBASH is the checkout of brush-classic-mac that the programs come from, as in install-disk.py; its own
license is in the published repository, projects/macbash. After MacBash's tools/licenses.py."""
import json, os, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECTS = pathlib.Path(os.environ.get('CLASSIC_MAC_PROJECTS', ROOT.parent))
MACBASH = pathlib.Path(os.environ.get('MACBASH', PROJECTS / 'brush-classic-mac/.claude/worktrees/python-app')).resolve()
BUILT = (MACBASH / 'out').resolve().parent          # the checkout whose programs are in out/
CARGO = next(f for f in (BUILT / 'host/cargo-src', PROJECTS / 'brush-classic-mac/host/cargo-src') if f.is_dir()) / 'cargo/cargo-0.101.0'
UV, LLVM, RUST = PROJECTS / 'uv-classic-mac', PROJECTS / 'clang-retro-llvm', PROJECTS / 'rust-lang-rust'
SDK, PICOLIBC = PROJECTS / 'clang-retro-mac-sdk', PROJECTS / 'clang-retro-picolibc'
TARGET = PROJECTS / 'toolchain-macos9/test-programs/rust-std/targets/powerpc-apple-macos9.json'
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'out/licenses').resolve()

READ_ME = '''The programs that Install Python has put here are free software: you may use them, copy them, give them
away and change them. Each is under its own license. The texts are in the folders here; those of the
packages for Python are in /usr/lib/python3.15/site-packages, in the folders that end in .dist-info.

Python is under the license of the Python Software Foundation (python/python). This is an unofficial
version, with changes for Mac OS 9.

git is under the GNU General Public License, version 2. make, nano, gzip and patch are under its
version 3. If you give those programs away, give their source code too.

The source code is at

  https://github.com/mac-toolbox-rs/python     Python, its libraries and the packages
  https://github.com/mac-toolbox-rs/macbash    MacBash, git, make and the other utilities

There is no warranty.
'''

TEXTS = re.compile(r'^(licen[sc]e|copying|copyright|notice|unlicense|authors|patents)', re.I)


def texts(folder, inside=False):
    return sorted(f for f in (folder.rglob('*') if inside else folder.iterdir())
                  if f.is_file() and TEXTS.match(f.name) and f.suffix not in ('.rs', '.py', '.json', '.html', '.c', '.h'))


def copy(to, *files):
    if not files: sys.exit(f'no license text for {to.relative_to(out)}')
    to.mkdir(parents=True, exist_ok=True)
    for f in files: shutil.copyfile(f, to / f.name)


def crates(folder, *features, start=()):
    """The packages that are linked into a program, or into the packages called start."""
    r = subprocess.run(['cargo', 'metadata', '--offline', '--locked', '--format-version', '1', '-Zjson-target-spec', '--filter-platform', TARGET, *features], cwd=folder,
                       capture_output=True, text=True, env={**os.environ, 'RUSTC': str(RUST / 'build/host/stage1/bin/rustc'), 'RUSTC_BOOTSTRAP': '1'})
    if r.returncode: sys.exit(f'{folder}: {r.stderr[-1500:]}')
    m = json.loads(r.stdout); packages = {p['id']: p for p in m['packages']}; nodes = {n['id']: n for n in m['resolve']['nodes']}
    here = str(folder / 'Cargo.toml')
    todo = [i for i, p in packages.items() if (p['name'] in start if start else p['manifest_path'] == here)]; seen = set()
    if len(todo) < max(1, len(start)): sys.exit(f'{folder}: not all of {start or here} are there')
    while todo:
        i = todo.pop()
        if i in seen: continue
        seen.add(i)
        todo += [d['pkg'] for d in nodes[i]['deps'] if any(k['kind'] is None for k in d['dep_kinds'])
                 and not any('proc-macro' in t['kind'] for t in packages[d['pkg']]['targets'])]
    return [packages[i] for i in seen]


def crate_file(to, *found):
    """One file with the names of crates and, once each, their texts."""
    names, bodies, bare = [], {}, []
    for p in sorted({(p['name'], p['version']): p for group in found for p in group}.values(), key=lambda p: (p['name'], p['version'])):
        where = pathlib.Path(p['manifest_path']).parent; name = f'{p["name"]} {p["version"]}'; license = p['license'] or ''
        # those of these projects, and of brush, coreutils and uv, are in folders of their own
        if p['source'] is None and not {'vendor', 'rcrates', 'library'} & set(where.parts): continue
        own = texts(where, True) or (texts(where.parent) if where.parent.name not in ('vendor', 'rcrates') else [])
        if not own and not license: sys.exit(f'{name} has no license')
        names.append(f'{name}: {license or "see below"}')
        if not own:
            authors = ', '.join(re.sub(r' *<.*?>', '', a) for a in p['authors'])
            bare.append(f'{name}, copyright its authors{": " + authors if authors else ""} ({license})')
        for f in own: bodies.setdefault(f.read_text(errors='replace').strip(), []).append(name)
    if bare: names += ['', 'These come without a text. That of their license is below, with another crate:', *bare]
    to.parent.mkdir(parents=True, exist_ok=True); line = '=' * 72
    to.write_text('The Rust crates in these programs, with their licenses. Their source code is at https://crates.io.\n\n' + '\n'.join(names) + '\n' +
                  ''.join(f'\n{line}\n{", ".join(dict.fromkeys(who))}\n{line}\n\n{body}\n' for body, who in bodies.items()))


def runtime(to):
    """What is linked into every program: the C library and LLVM's runtime."""
    copy(to / 'c-library', *texts(SDK), PICOLIBC / 'COPYING.picolibc')
    for part in ('compiler-rt', 'libunwind', 'libcxx', 'libcxxabi'): copy(to / 'llvm' / part, LLVM / part / 'LICENSE.TXT')


def main():
    if out.exists():
        if not (out / 'base/Read Me').exists(): sys.exit(f'{out} is there and is not a folder of this program')
        shutil.rmtree(out)

    base = out / 'base'; base.mkdir(parents=True); (base / 'Read Me').write_text(READ_ME)
    (base / 'macbash').mkdir()
    for name in ('LICENSE', 'NOTICE'):
        (base / 'macbash' / name).write_bytes(subprocess.run(['git', '-C', PROJECTS / 'macbash', 'show', f'origin/main:{name}'], check=True, capture_output=True).stdout)
    for name, folder in {'bash': 'brush', 'coreutils': 'coreutils', **{x: f'ports/{x}' for x in ('sed', 'grep', 'findutils', 'diffutils', 'tar')}}.items():
        copy(base / name, *texts(BUILT / folder))
    runtime(base)
    copy(base / 'rust', *(RUST / x for x in ('COPYRIGHT', 'LICENSE-APACHE', 'LICENSE-MIT')))
    std = crates(BUILT / 'target/std/library/std')
    crate_file(base / 'rust/crates', std)
    crate_file(base / 'crates', crates(BUILT / 'brush/brush-shell', '--no-default-features', '--features', 'minimal,vt,experimental-bundled-coreutils'), crates(BUILT / 'ports/tools'))

    python = out / 'python'; python.mkdir(); (python / 'Read Me').write_text(READ_ME)      # also when MacBash is on the Mac already
    copy(python / 'python', ROOT / 'cpython/LICENSE'); shutil.copyfile(ROOT / 'cpython/Doc/license.rst', python / 'python/incorporated-software.rst')
    for name in ('openssl', 'zlib', 'zstd', 'libffi'): copy(python / name, *texts(ROOT / 'libs' / name))
    for name in ('bzip2', 'xz', 'ncurses'): copy(python / name, *texts(BUILT / 'ports' / name))
    (python / 'sqlite').mkdir(); (python / 'sqlite/LICENSE').write_text('SQLite is in the public domain: https://www.sqlite.org/copyright.html\n')
    certifi = next((ROOT / 'target/root/usr/lib/python3.15/site-packages').glob('pip-*.dist-info/licenses/**/certifi/LICENSE'))
    copy(python / 'certificates', certifi); runtime(python)

    pillow = out / 'pillow'
    copy(pillow / 'libjpeg-turbo', ROOT / 'libs/jpeg/LICENSE.md', ROOT / 'libs/jpeg/README.ijg')
    copy(pillow / 'freetype', ROOT / 'libs/freetype/LICENSE.TXT', ROOT / 'libs/freetype/FTL.TXT')
    copy(pillow / 'libwebp', *texts(ROOT / 'libs/webp')); copy(pillow / 'libtiff', *texts(ROOT / 'libs/tiff'))

    copy(out / 'uv/uv', *texts(UV / 'uv')); crate_file(out / 'uv/crates', crates(UV / 'uv/crates/uv')); crate_file(out / 'uv/rust-crates', std); runtime(out / 'uv')

    crate_file(out / 'ssh/crates', crates(BUILT / 'sshd'), crates(MACBASH / 'sshd'))        # and of the installer's copying program
    https = crates(CARGO, start=('curl-sys', 'libnghttp2-sys', 'libz-sys', 'rustls-ffi'))   # from cargo's build: tools/build-git.sh of MacBash
    for part in ('git', 'curl'): crate_file(out / part / 'crates', https); copy(out / part / 'curl', BUILT / 'ports/curl/COPYING')
    copy(out / 'git/git', BUILT / 'git/COPYING', BUILT / 'git/LGPL-2.1')
    for name in ('sha1dc/LICENSE.txt', 'reftable/LICENSE'): copy(out / 'git/git' / name.split('/')[0], BUILT / 'git' / name)
    for part in ('nano', 'vi', 'less', 'awk', 'make', 'patch', 'file', 'gzip', 'bzip2', 'xz'): copy(out / part / part, *texts(BUILT / 'ports' / part))
    for part in ('nano', 'less'): copy(out / part / 'ncurses', BUILT / 'ports/ncurses/COPYING')
    copy(out / 'fetch/fetch', *texts(BUILT / 'fetch')); yyjson = (BUILT / 'fetch/src/3rdparty/yyjson/yyjson.h').read_text()
    (out / 'fetch/yyjson').mkdir(); (out / 'fetch/yyjson/LICENSE').write_text(yyjson[yyjson.index('/*'):yyjson.index('*/') + 3])

    files = [f for f in out.rglob('*') if f.is_file()]; own = str(pathlib.Path.home())
    if named := [str(f.relative_to(out)) for f in files if own in f.read_text(errors='replace')]: sys.exit(f'these name folders of this computer: {named}')
    if empty := [str(f.relative_to(out)) for f in files if not f.stat().st_size]: sys.exit(f'empty: {empty}')
    for d in sorted(out.iterdir()): print(f'{d.name}: {sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) // 1024} KB, {sum(f.is_file() for f in d.rglob("*"))} files')


main()
