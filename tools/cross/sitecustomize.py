"""Makes the Python of this computer build for Mac OS 9 (tools/wheel.sh): what a package's build asks about the system
is answered for the Mac. sysconfig reads the Mac's data by _PYTHON_SYSCONFIGDATA_NAME."""
import collections, os, sys
if os.environ.get('MACOS9_CROSS'):
    import platform, shutil, subprocess, tempfile  # as this computer's
    sys.platform = 'macos9'
    sys.byteorder = 'big'
    sys.maxsize = 2 ** 31 - 1
    sys.implementation._multiarch = ''
    name = collections.namedtuple('uname_result', 'sysname nodename release version machine')('Mac OS', 'mac', '9.2.1', '9.2.1', 'ppc')
    os.uname = lambda: name
    platform.system = lambda: 'Mac OS'
    platform.machine = platform.processor = lambda: 'ppc'
    platform.architecture = lambda *a, **k: ('32bit', 'PEF')
    import sysconfig
    sysconfig.get_config_vars()  # the Mac's
    root = os.environ['MACOS9_CROSS']
    for key in ('INCLUDEPY', 'CONFINCLUDEPY'): sysconfig._CONFIG_VARS[key] = root + '/usr/include/python3.15'
    real = sysconfig.get_path
    sysconfig.get_path = lambda n, *a, **k: root + '/usr/include/python3.15' if n in ('include', 'platinclude') else real(n, *a, **k)
