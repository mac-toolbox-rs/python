#!/bin/bash
# restart.sh: ends the Mac of target/try (its QEMU, by its folder), and starts it anew with the newest build, waiting until it answers. TESTS=1 also puts CPython's tests on it.
cd "$(dirname "$0")/.."
for p in $(pgrep -f "qemu-system-ppc -name Mac OS 9"); do lsof -a -p "$p" -d cwd -Fn 2> /dev/null | grep -q "python-classic-mac/target/try$" && kill "$p"; done; sleep 1
nohup tools/try.sh > target/try.log 2>&1 &
for n in $(seq 45); do sleep 2; tools/on-mac.sh 6 true 2> /dev/null && { echo "up"; exit; }; done; echo "does not start"; exit 1
