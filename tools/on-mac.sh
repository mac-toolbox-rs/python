#!/bin/bash
# on-mac.sh SECONDS COMMAND: runs a command in the Mac OS 9 of target/try (tools/try.sh starts it), through SSH.
export MAC_PORT=${MAC_PORT:-2234}; here=$(cd "$(dirname "$0")/.." && pwd); s=$1; shift
perl -e 'my $s = shift; my $p = fork; exec @ARGV if !$p; $SIG{ALRM} = sub { kill 15, $p; exit 142 }; alarm $s; waitpid $p, 0; exit($? >> 8 || ($? ? 143 : 0))' "$s" "$here/../brush-classic-mac/tools/ssh.sh" "${TRY:-$here/target/try}" -o ConnectTimeout=5 "$@"
