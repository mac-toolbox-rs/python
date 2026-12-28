#!/usr/bin/env python3
"""api.py LIBPYTHON OUT.json: writes the import index of what the interpreter exports to extension modules, for
pef-ld --plugin-host (the program) and --imports (a module): every name of Python's that is not hidden, and the C
library, so that the two share malloc, errno, the open files and stdio. mac-cc -shared links with it."""
import json, os, pathlib, re, subprocess, sys
root = pathlib.Path(__file__).resolve().parent.parent
build = pathlib.Path(os.environ['LLVM_BUILD']) / 'bin'; library = pathlib.Path(os.environ.get('MAC_LIB', root / 'target/lib')) / 'ppc'
sdk = pathlib.Path(os.environ.get('MAC_SDK', root / 'target/sdk'))

def symbols(archive):
    """The external names that the archive defines, without the hidden ones."""
    found = set(); name = section = None
    for line in subprocess.run([build / 'llvm-readobj', '--syms', archive], capture_output=True, text=True, check=True).stdout.splitlines():
        line = line.strip(); key, _, value = line.partition(': ')
        if key == 'Name': name = value
        elif key == 'Section': section = value
        elif key == 'Type' and value.startswith('0x'): kind = int(value, 16)
        elif key == 'StorageClass' and value.startswith(('C_EXT', 'C_WEAKEXT')) and section not in ('N_UNDEF', 'N_ABS') and kind & 0xF000 not in (0x1000, 0x2000): found.add(name)
    return found

def split(names): # a function has its code (.name) and its descriptor (name)
    func = {n for n in names if '.' + n in names}
    return func, {n for n in names if n[0] != '.' and n not in func}

func, data = split(symbols(sys.argv[1]))
func = {n for n in func if re.match(r'_?Py', n)}; data = {n for n in data if re.match(r'_?Py', n)}
host = json.loads((sdk / 'tools/link/plugin-host.json').read_text())['MacPluginHost']
cfunc, cdata = split(symbols(library / 'libc.a') | symbols(library / 'libmacos.a'))
public = {n for n in cfunc if n[0] != '_'} | set(host['func']) | {'__emutls_get_address', '__cxa_atexit', '__assert_func'}  # those: thread_local and global objects in C++, and assert
# not for a module: main belongs to the program, and memory of the compiler's own calls stays in libmacrt
public -= {'main', 'sbrk', 'brk'}
shared = {n for n in cdata if n in ('environ', 'stdin', 'stdout', 'stderr', 'signgam', 'optarg', 'optind', 'opterr', 'optopt', '_ctype_b', '_ctype_', '_tzname', '_timezone', '_daylight', 'tzname', 'timezone', 'daylight')} | set(host['data'])
out = {'MacPluginHost': {'data': sorted(data | shared), 'func': sorted(func | public), 'weak': host['weak']}}
pathlib.Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + '\n')
print(f'{len(func)} functions and {len(data)} data of Python, {len(public)} functions and {len(shared)} data of the C library')
