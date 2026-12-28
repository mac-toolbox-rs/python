#!/usr/bin/env python3
"""Tries "Install Python 3.15.img" (tools/install-disk.py) on Mac OS 9.2 in QEMU, on a layer over the library's hard disk, which is only read.

    tools/try-installer.py start [--memory MB] [--again]    starts the Mac with the disk in its CD drive; --again keeps what was installed
    tools/try-installer.py do STEP...                       steps of chat-y2k-mac/tools/drive.py: wait: type: key: click: double: drag: shot:
                                                            front:NAME, which waits until that program is in front, and
                                                            disk:IMAGE, which puts another disk into the CD drive
    tools/try-installer.py stop
--disk IMAGE is another disk, such as "Install MacBash.img", and --mac NAME another Mac beside the first.
Everything is in target/installer/, or that with -NAME; the pictures are NAME.png there.
"""
import argparse, importlib.util, os, pathlib, signal, socket, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECTS = pathlib.Path(os.environ.get('CLASSIC_MAC_PROJECTS', ROOT.parent)); HOME = ROOT / 'target/installer'
spec = importlib.util.spec_from_file_location('drive', PROJECTS / 'chat-y2k-mac/tools/drive.py'); drive = importlib.util.module_from_spec(spec); spec.loader.exec_module(drive)
SOCKET = f'/tmp/install-python-{os.getuid()}{{}}.qmp'        # not in target/: the path may be too long for a socket


class Mac(drive.Machine):
    def __init__(self):
        self.out = HOME; self.socket = socket.socket(socket.AF_UNIX); self.socket.connect(SOCKET)
        self.replies = self.socket.makefile('r'); self.replies.readline(); self.qmp('qmp_capabilities')

    def pointer(self):          # at some moments QEMU shows other memory there
        for _ in range(50):
            h, v = super().pointer()
            if h < 4096 and v < 4096: break
            time.sleep(0.005)
        return h, v

    def front(self):
        """The name of the program in front: the low-memory global CurApName."""
        lines = self.monitor('x /32xb 0x910')
        if 'Cannot' in lines: return ''
        data = [int(b, 16) for line in lines.splitlines() for b in line.split(':')[1].split()]
        return bytes(data[1:1 + min(data[0], 31)]).decode('mac_roman')

    def step(self, step):
        name, _, rest = step.partition(':')
        if name == 'disk':      # another disk in the CD drive, after the Finder put the first away
            device = next(l.split()[0].rstrip(':') for l in self.monitor('info block').splitlines() if '.img' in l and 'read-only' in l or 'cd' in l and l[0] not in ' \t')
            return print(self.monitor(f'change {device} "{pathlib.Path(rest).resolve()}" raw').strip())
        if name != 'front': return super().step(step)
        end = time.time() + 70
        while self.front() != rest:
            if time.time() > end: sys.exit(f'{rest} did not come to the front, but {self.front()}')
            time.sleep(0.5)


def stop():
    pid = HOME / 'pid'
    if pid.exists() and '-name InstallPython' in subprocess.run(['ps', '-o', 'command=', '-p', pid.read_text()], capture_output=True, text=True).stdout: os.kill(int(pid.read_text()), signal.SIGTERM); time.sleep(1)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('what', choices=['start', 'do', 'stop']); p.add_argument('steps', nargs='*'); p.add_argument('--memory', default='512'); p.add_argument('--again', action='store_true'); p.add_argument('--mac', default='')
p.add_argument('--disk', type=pathlib.Path, default=ROOT / 'target/disk/Install Python 3.15.img'); a = p.parse_args()
more = a.mac and '-' + a.mac; HOME = HOME.with_name('installer' + more); SOCKET = SOCKET.format(more); HOME.mkdir(parents=True, exist_ok=True)
if a.what in ('start', 'stop'): stop()
if a.what == 'start':
    layer = HOME / 'hd.qcow2'
    if not a.again:
        layer.unlink(missing_ok=True); drive.run('qemu-img', 'create', '-q', '-f', 'qcow2', '-F', 'qcow2', '-b', drive.HARD_DISK, layer)
    pathlib.Path(SOCKET).unlink(missing_ok=True)
    q = subprocess.Popen(['qemu-system-ppc', '-name', 'InstallPython', '-M', 'mac99,via=pmu', '-m', a.memory, '-g', '1024x768x32', '-drive', f'file={layer},format=qcow2,media=disk', '-boot', 'c',
                          '-drive', f'file={a.disk},format=raw,media=cdrom,readonly=on', '-netdev', 'user,id=n0', '-device', 'sungem,netdev=n0', '-prom-env', 'auto-boot?=true', '-display', 'none',
                          '-qmp', f'unix:{SOCKET},server=on,wait=off'], stdout=open(HOME / 'qemu.log', 'w'), stderr=subprocess.STDOUT, start_new_session=True)
    (HOME / 'pid').write_text(str(q.pid))
elif a.what == 'do':
    mac = Mac()
    for s in a.steps: mac.step(s)
