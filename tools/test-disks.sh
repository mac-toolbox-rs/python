#!/bin/bash
# test-disks.sh: makes the disk of the test Macs (target/m0, which tools/test-macs.sh copies) with the Python that was built last and its tests.
set -e; cd "$(dirname "$0")/.."; T=$PWD/target/m0
tools/install.sh; mkdir -p "$T" target/testdir; rsync -a --delete --exclude __pycache__ --exclude leakers cpython/Lib/test/ target/testdir/test/
"$PWD/../brush-classic-mac/tools/make-disk.py" "$T" --size 420 --put out/python3.bin=Unix/usr/bin/python3 --put target/root/usr/lib/python3.15=Unix/usr/lib/python3.15 --put target/root/etc/ssl=Unix/etc/ssl --put target/testdir/test=Unix/usr/lib/python3.15/test
