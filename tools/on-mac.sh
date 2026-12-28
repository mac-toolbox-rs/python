#!/bin/bash
# on-mac.sh SECONDS COMMAND: runs a command in the Mac OS 9 of target/try (tools/try.sh starts it), through SSH.
export MAC_PORT=${MAC_PORT:-2231}; here=$(cd "$(dirname "$0")/.." && pwd); s=$1; shift
exec perl -e 'alarm shift; exec @ARGV' "$s" "$here/../brush-classic-mac/tools/ssh.sh" "$here/target/try" -o ConnectTimeout=5 "$@"
