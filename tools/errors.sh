#!/bin/bash
# errors.sh: what went wrong in the last build, short.
f=$(dirname "$0")/../target/python/make.log
grep -E "error: |undefined symbol|\*\*\* \[" "$f" | sed 's#/Users/.*/python-classic-mac/##' | cut -c1-200 | awk '!seen[$0]++' | head -${1:-60}
