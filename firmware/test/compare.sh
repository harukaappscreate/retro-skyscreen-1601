#!/bin/bash
# The rules in C against the rules of the page, bit by bit.   bash compare.sh
set -e; cd "$(dirname "$0")"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
node compare.mjs "$T/tapes"; gcc -O2 -ffp-contract=off -o "$T/compare" compare.c ../src/core.c; "$T/compare" "$T/tapes"
