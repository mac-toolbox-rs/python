#!/bin/bash
# test-macs.sh LOG SECONDS TEST...: runs the tests on the three Macs of target/m1 to m3 (started here if they are off), shared out between them.
here=$(cd "$(dirname "$0")/.." && pwd); log=$1 limit=$2; shift 2; rm -rf "$log" "$log.d"
for i in 1 2 3; do (
  export TRY=$here/target/m$i MAC_PORT=$((2230 + i))
  "$here/tools/on-mac.sh" 8 true 2> /dev/null || {
    nohup python3 "$here/../brush-classic-mac/tools/run.py" "$TRY" --no-window --port $MAC_PORT --ram 384 > "$TRY/run.log" 2>&1 &
    for n in $(seq 30); do sleep 2; "$here/tools/on-mac.sh" 8 true 2> /dev/null && break; done; }
  mine=(); n=0; for t in "$@"; do [ $((n++ % 3)) = $((i - 1)) ] && mine+=("$t"); done
  "$here/tools/run-tests.sh" "$log" "$limit" "${mine[@]}" ) & done; wait
echo done >> "$log"
