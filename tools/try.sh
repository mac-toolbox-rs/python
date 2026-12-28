#!/bin/bash
# try.sh [copy]: makes the disks of target/try and starts Mac OS 9 from them, without a window; tools/on-mac.sh talks to it.
# With "copy", only the program is put on the Mac that runs already.
set -e
. "$(dirname "$0")/env.sh"; T=${TRY:-$ROOT/target/try}; export MAC_PORT=${MAC_PORT:-2234}
if [ "$1" = copy ]; then python3 "$BRUSH/tools/copy_mac.py" "$T" "$ROOT/out/python3.bin" mac:/usr/bin; exit; fi
"$BRUSH/tools/make-disk.py" "$T" --size 420 --put "$ROOT/out/python3.bin=Unix/usr/bin/python3" --put "$ROOT/target/root/usr/lib/python3.15=Unix/usr/lib/python3.15" ${TESTS:+--put "$ROOT/target/testdir/test=Unix/usr/lib/python3.15/test"} --put "$ROOT/target/root/etc/ssl=Unix/etc/ssl" --put "$ROOT/target/root/usr/bin/pip=Unix/usr/bin/pip" --put "$ROOT/target/root/usr/bin/pip3=Unix/usr/bin/pip3"
exec python3 "$BRUSH/tools/run.py" "$T" --no-window --port "$MAC_PORT" --ram "${RAM:-512}"
