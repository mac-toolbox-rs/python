#!/usr/bin/env python3
"""install-disk.py FOLDER [--size MB]

Makes "FOLDER/Install Python 3.15.img" (the name is in app/version.h), the disk of Python. Open the program Install Python 3.15 on it: it asks where the folder Unix goes and which
packages and utilities to install. Python works with MacBash, its shell and its files: if MacBash is on the Mac already it stays as it
is, and else it is installed too. The application Python goes into the Applications folder, beside Terminal.

Before: tools/build.sh, tools/install.sh, tools/build-app.sh, the wheels in out/wheels (tools/wheel.sh), uv (projects/uv-classic-mac; MAC_UV names another), and MacBash's programs. MACBASH
is the checkout of brush-classic-mac to take those from. tools/licenses.py collects the license texts, which go to /usr/share/licenses. It says what is missing.
"""
import argparse, base64, configparser, csv, hashlib, os, pathlib, re, subprocess, sys, tempfile, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECTS = pathlib.Path(os.environ.setdefault('CLASSIC_MAC_PROJECTS', str(ROOT.parent)))
MACBASH = pathlib.Path(os.environ.get('MACBASH', PROJECTS / 'brush-classic-mac/.claude/worktrees/python-app')).resolve()
UV = pathlib.Path(os.environ.get('MAC_UV', PROJECTS / 'uv-classic-mac/out/uv.bin'))      # projects/uv-classic-mac
LICENSES = ROOT / 'out/licenses'
OWN = str(pathlib.Path.home()).encode() + b'/'       # before disklib gives HOME another value
HOST_PYTHON = os.environ.get('HOST_PYTHON', '/opt/homebrew/bin/python3.15')
sys.path.insert(0, str(MACBASH / 'tools'))
import disklib

NAME = re.search(r'#define PYTHON "(.*)"', (ROOT / 'app/version.h').read_text())[1]       # Python 3.15
FILES = 'Python Files/'; PACKAGES = FILES + 'Packages/'; SITE = 'usr/lib/python3.15/site-packages/'
# The page Choose Packages: the wheels of a package (its own first), its title and text, and the other lines of its file about (installer.c).
WHEELS = [
    ('numpy', ['numpy'], 'NumPy', 'arrays and mathematics', 'note Fast arithmetic with whole tables of numbers, linear algebra, random numbers and Fourier transforms.'),
    ('pillow', ['pillow'], 'Pillow', 'pictures', 'note Opens, changes, draws and saves pictures: PNG, JPEG, GIF, TIFF, WebP and more.', 'program ' + SITE + 'PIL/__init__.py'),
    ('cffi', ['cffi', 'pycparser'], 'cffi', 'functions of C libraries', "note Calls functions that are written in C, from their declarations. (Python's own ctypes is always there.)"),
    ('pyyaml', ['pyyaml'], 'PyYAML', 'files in YAML', 'note Reads and writes YAML, a format for settings.', 'program ' + SITE + 'yaml/__init__.py'),
    ('markupsafe', ['markupsafe'], 'MarkupSafe', 'text for web pages', 'note Puts text into HTML safely. The packages Jinja2 and Flask need it.'),
]
CHOSEN = ('git', 'curl', 'nano', 'less')       # the utilities that are checked at first

READ_ME = f'''{NAME} for Mac OS 9, with its library, pip, and packages to choose from, such as NumPy and Pillow.

Open Install {NAME}. It asks which packages you want, and where they go, and changes nothing before you click Install.

Then open {NAME} in the Applications folder, and type at its prompt >>>. File > Run File starts a program.

Python needs MacBash, a Unix shell with its utilities: pip is a command of its shell, in Terminal. If MacBash is on this Mac already, Python is added to it, and it stays as it is. If not, it is installed too.

This is an unofficial, modified version of Python. It is not made, reviewed or endorsed by the Python Software Foundation, and this project is not affiliated with it. "Python" and the Python logos are trademarks or registered trademarks of the Python Software Foundation; the icon is a pixelated drawing of the logo.

It needs a PowerPC Mac with Mac OS 8.6 or newer. It was tried with Mac OS 9.2.1.

Open Install {NAME} again for a new version, or to add a package. Your files and settings stay.

All of this is free software, and each program has its own license. The texts are on your Mac after the installation, in the folder Unix:usr:share:licenses, and on this disk in the same folder inside Python Files and each of its Packages.'''


def wheel(name):
    found = sorted((ROOT / 'out/wheels').glob(f'{name}-*.whl'), key=lambda f: f.stat().st_mtime)
    return found[-1] if found else ROOT / f'out/wheels/{name}-*.whl'


def unpack(names, box):
    """Puts wheels into the folder box as pip installs them on the Mac, with their compiled files."""
    site = box / SITE; site.mkdir(parents=True)
    for name in names:
        with zipfile.ZipFile(wheel(name)) as z:
            info = next(n.split('/')[0] for n in z.namelist() if n.split('/')[0].endswith('.dist-info'))
            if any(n.split('/')[0].endswith('.data') for n in z.namelist()): sys.exit(f'{name}: a wheel with a folder .data is not known here')
            z.extractall(site)
        more = [site / info / 'INSTALLER']; more[0].write_text('pip\n')
        entries = configparser.ConfigParser(delimiters='=', interpolation=None); entries.optionxform = str; entries.read(site / info / 'entry_points.txt')
        for command, place in (entries.items('console_scripts') if entries.has_section('console_scripts') else ()):
            module, function = place.split('[')[0].strip().split(':'); script = box / 'usr/bin' / command; script.parent.mkdir(exist_ok=True)
            script.write_text(f'#!/usr/bin/python3\nimport sys\nfrom {module} import {function.split(".")[0]}\nif __name__ == "__main__":\n    sys.exit({function}())\n'); more.append(script)
        with open(site / info / 'RECORD', 'a', newline='') as f:
            for x in more:
                b = x.read_bytes(); digest = base64.urlsafe_b64encode(hashlib.sha256(b).digest()).rstrip(b'=').decode()
                csv.writer(f, lineterminator='\n').writerow([os.path.relpath(x, site), f'sha256={digest}', len(b)])
    subprocess.run([HOST_PYTHON, '-m', 'compileall', '-q', '--invalidation-mode', 'unchecked-hash', '-s', site, '-p', '/' + SITE, site], check=True)


def kinds(folder, kind, *patterns):
    """Sets the type and creator of files. Compiled files get one so that the installer need not open each to see whether it is a text."""
    files = [f for p in patterns for f in folder.rglob(p)]
    for i in range(0, len(files), 200): subprocess.run(['xattr', '-wx', 'com.apple.FinderInfo', (kind + bytes(24)).hex(), *files[i:i + 200]], check=True)


def put_python(put, top):
    """python3 with its library, pip, the certificates for it, and the examples."""
    root = ROOT / 'target/root'
    put(ROOT / 'out/python3.bin', top + 'usr/bin/python3'); put('#!/usr/bin/sh\nexec python3 "$@"\n', top + 'usr/bin/python')
    put(root / 'usr/lib/python3.15', top + 'usr/lib/python3.15'); put(root / 'etc/ssl/cert.pem', top + 'etc/ssl/cert.pem')
    for name in ('pip', 'pip3'): put((root / 'usr/bin' / name).read_text(), f'{top}usr/bin/{name}')
    put(ROOT / 'installer/examples', top + 'home/mac/python-examples'); kinds(put.mount / top / 'home/mac/python-examples', b'TEXTbPyt', '*.py')     # a double click runs them


def put_uv(put, top, box):
    """uv, and the wheels as files, for the environments of projects: uv and pip look there first and never try to compile these."""
    put(UV, top + 'usr/bin/uv'); files = [wheel(w) for _, wheels, *_ in WHEELS for w in wheels]
    for f in files: put(f, f'{top}usr/share/wheels/{f.name}')
    names = [f.name.split('-')[0] for f in files if 'macos9' in f.name]; box = box / 'uv-settings'; box.mkdir()
    for name, text in (('usr/share/wheels/README', 'Packages for Python that are built for this Mac. pip (/etc/pip.conf) and uv (/etc/uv/uv.toml) look here.\n'),
                       ('etc/pip.conf', f'[global]\nfind-links = /usr/share/wheels\nonly-binary = {",".join(names)}\n'),
                       ('etc/uv/uv.toml', f'find-links = ["/usr/share/wheels"]\nno-build-package = [{", ".join(chr(34) + n + chr(34) for n in names)}]\n')):
        (box / 'text').write_text(text); put(box / 'text', top + name)


def put_licenses(put, top, name):
    """The license texts of a package of the disk, as tools/licenses.py has collected them."""
    put(LICENSES / name, f'{top}usr/share/licenses/{name}' if name != 'base' else top + 'usr/share/licenses')


def folders_of_this_computer(mount):
    """The files on the disk that name this computer's folders, from the programs' builds: they are nobody's business."""
    return [str(f.relative_to(mount)) for f in sorted(mount.rglob('*')) if f.is_file() and OWN in f.read_bytes()]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('folder', type=pathlib.Path); p.add_argument('--size', type=int, default=480, metavar='MB'); a = p.parse_args()
    names = [*disklib.PARTS, 'bash', 'utils', 'terminal', 'sshd', 'sftp-server', 'git-remote-http', 'git-command']
    needs = [MACBASH / f'out/{n}.bin' for n in names] + [ROOT / f'out/{n}.bin' for n in ('python3', 'python-app', 'installer', 'setup')]
    needs += [UV, ROOT / 'target/root/usr/lib/python3.15', ROOT / 'target/root/etc/ssl/cert.pem'] + [wheel(w) for _, wheels, *_ in WHEELS for w in wheels]
    if lacks := [str(f) for f in needs if not f.exists()]: sys.exit('not built yet:\n' + '\n'.join(lacks))
    subprocess.run([sys.executable, ROOT / 'tools/licenses.py', LICENSES], check=True, stdout=subprocess.DEVNULL, env={**os.environ, 'HOME': OWN.decode()[:-1], 'MACBASH': str(MACBASH)})
    out = a.folder.resolve(); out.mkdir(parents=True, exist_ok=True); image = out / f'Install {NAME}.img'; sizes = {}
    with disklib.volume(out, image, a.size, NAME) as put, tempfile.TemporaryDirectory() as box:
        box = pathlib.Path(box); put(ROOT / 'out/installer.bin', f'Install {NAME}')
        (box / 'Read Me').write_text(READ_ME.replace('\n', '\r')); put(box / 'Read Me', 'Read Me')
        subprocess.run(['xattr', '-wx', 'com.apple.FinderInfo', (b'ttrottxt' + bytes(24)).hex(), put.mount / 'Read Me'], check=True)
        put(ROOT / 'out/python-app.bin', FILES + NAME); put(MACBASH / 'out/terminal.bin', FILES + 'Terminal'); put(ROOT / 'out/setup.bin', FILES + 'sshd')      # which copies
        disklib.put_base(put, FILES + 'Unix/'); put_licenses(put, FILES + 'Unix/', 'base'); put_python(put, PACKAGES + 'python/'); put_licenses(put, PACKAGES + 'python/', 'python')
        sizes['MacBash'] = disklib.about(put, FILES + 'Unix', FILES + 'about', 'MacBash')
        sizes['Python'] = disklib.about(put, PACKAGES + 'python', PACKAGES + 'python/about', 'Python', '', 'program usr/bin/python3', 'kind always')
        for order, (name, wheels, title, text, *more) in enumerate(WHEELS):
            unpack(wheels, box / name); put(box / name, PACKAGES + name)
            if (LICENSES / name).exists(): put_licenses(put, f'{PACKAGES}{name}/', name)
            if not any(m.startswith('program ') for m in more): more.append(f'program {SITE}{name}/__init__.py')
            sizes[title] = disklib.about(put, PACKAGES + name, f'{PACKAGES}{name}/about', title, text, *more, f'order {order}', 'kind language')
        put_uv(put, PACKAGES + 'uv/', box); put_licenses(put, PACKAGES + 'uv/', 'uv')
        sizes['uv'] = disklib.about(put, PACKAGES + 'uv', PACKAGES + 'uv/about', 'uv', 'environments for projects', 'program usr/bin/uv', 'memory 128', 'off',
          'note Makes an environment for a project in seconds, and installs and writes down its packages. It brings the packages above as files, so that they need no Internet.', f'order {len(WHEELS)}', 'kind language')
        for order, (name, (text, _)) in enumerate(disklib.PARTS.items(), len(WHEELS) + 1):
            disklib.put_part(put, f'{PACKAGES}{name}/', name); put_licenses(put, f'{PACKAGES}{name}/', name)
            sizes[name] = disklib.about(put, PACKAGES + name, f'{PACKAGES}{name}/about', name, text, f'order {order}', f'program usr/bin/{name}', *([] if name in CHOSEN else ['off']))
        kinds(put.mount / PACKAGES, b'BINAbPyt', '*.pyc', '*.so')
        if named := folders_of_this_computer(put.mount): print('not to be published: these files name folders of this computer:\n  ' + '\n  '.join(named), file=sys.stderr)
    print(image)
    for name, size in sizes.items(): print(f'{size / 1024:7.1f} MB  {name}')
    print(f'{sum(sizes.values()) / 1024:7.1f} MB  all')


main()
