#!/bin/bash
# run-tests.sh LOG SECONDS TEST...: runs CPython's tests on the Mac, each in a process of its own, and writes a line for each to LOG
# and what they said to LOG.d/. They have to be on the Mac, in /usr/lib/python3.15/test.
log=$1 limit=$2; shift 2; here=$(dirname "$0"); mkdir -p "$log.d"
for t in "$@"; do
  s=$(date +%s); "$here/on-mac.sh" "$limit" "cd /tmp && python3 -m test -W --timeout 0 $t 2>&1; echo exit \$?" > "$log.d/$t" 2>&1; c=$?
  r=$(grep -a -E "^Result:|^exit" "$log.d/$t" | tr '\n' ' '); [ $c -gt 128 ] && r="$r TIMEOUT"
  echo "$t: ${r:-no answer ($c)} $(grep -a -o -E 'run=[0-9,]+( failures=[0-9]+)?( skipped=[0-9]+)?' "$log.d/$t" | tail -1) $(($(date +%s) - s)) s" >> "$log"
done
