#!/bin/bash
# test-disks.sh: makes the disks of the three test Macs (target/m1 to m3; tools/test-macs.sh) with the Python that was built last and its tests.
set -e; cd "$(dirname "$0")/.."; T=$PWD/target/m1
tools/install.sh; mkdir -p "$T" target/testdir; rsync -a --delete --exclude __pycache__ --exclude leakers cpython/Lib/test/ target/testdir/test/
"$PWD/../brush-classic-mac/tools/make-disk.py" "$T" --size 420 --put out/python3.bin=Unix/usr/bin/python3 --put target/root/usr/lib/python3.15=Unix/usr/lib/python3.15 --put target/testdir/test=Unix/usr/lib/python3.15/test
for i in 2 3; do rm -rf "target/m$i"; cp -cR "$T" "target/m$i"; sed -i '' "s#/target/m1/#/target/m$i/#g" "target/m$i/ssh/config"; done
