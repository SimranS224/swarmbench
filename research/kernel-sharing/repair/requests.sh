#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out=${1:?choose a new file}
set -C
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
clang -I../kernels -mcpu=native -std=c11 -Wall -Wextra -Werror -O3 requests_test.c ../kernels/{dot,offset,lookup}.c -o "$tmp/requests"
"$tmp/requests" > "$tmp/out.csv"
cat "$tmp/out.csv" > "$out"
