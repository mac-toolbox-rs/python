#!/bin/bash
# test-macs.sh LOG SECONDS TEST...: runs CPython's tests on three Macs (target/m1 to m3, copies of target/m0), each test in a process of
# its own, and writes a line for each to LOG and what they said to LOG.d/. TEST:N gives a test N seconds. A Mac where a test does not end
# starts anew from a fresh disk.
here=$(cd "$(dirname "$0")/.." && pwd); log=$1 limit=$2; shift 2; rm -rf "$log" "$log.d"; mkdir -p "$log.d/.q"; tests=("$@")
mac() { "$here/tools/on-mac.sh" "$@"; }
stop() { [ -f "$TRY/pid" ] && { pkill -P "$(cat "$TRY/pid")" 2> /dev/null; kill "$(cat "$TRY/pid")" 2> /dev/null; sleep 1; }; }
fresh() {
  stop; rm -rf "$TRY"; mkdir -p "$TRY"; (cd "$here/target/m0" && cp -cR cd.img work.img home ssh "$TRY/"); sed -i '' "s#/target/m0/#/target/m$i/#g" "$TRY/ssh/config"
  python3 "$here/../brush-classic-mac/tools/run.py" "$TRY" --no-window --port "$MAC_PORT" --ram 768 > "$TRY/run.log" 2>&1 & echo $! > "$TRY/pid"
  for n in $(seq 40); do sleep 2; mac 8 true 2> /dev/null && return; done; echo "Mac $i does not start" >> "$log"; }
for i in 1 2 3; do (
  export TRY=$here/target/m$i MAC_PORT=$((2230 + i)); fresh
  for e in "${tests[@]}"; do
    t=${e%:*}; mkdir "$log.d/.q/$t" 2> /dev/null || continue
    l=$limit; [ "$e" != "$t" ] && l=${e#*:}; s=$(date +%s)
    mac "$l" "cd /tmp && python3 -u -m test -v --timeout 0 $t 2>&1; echo exit \$?" > "$log.d/$t" 2>&1; c=$?
    r=$(grep -a -E "^Result:|^exit" "$log.d/$t" | tr '\n' ' '); [ $c -gt 128 ] && r="TIMEOUT at $(grep -a -o -E '^test[A-Za-z0-9_]* \(.*\) \.\.\.' "$log.d/$t" | tail -1)"
    echo "$t: ${r:-no answer ($c)} $(grep -a -E '^Total tests:' "$log.d/$t" | tail -1 | cut -d: -f2) $(($(date +%s) - s)) s" >> "$log"
    [ $c -gt 128 ] && fresh
  done; stop ) & done; wait
echo done >> "$log"
