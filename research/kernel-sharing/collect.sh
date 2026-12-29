#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
src=${1:?pass the absolute path to experiments/q4}
out=${2:-raw}
mkdir "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(cd "$src" && shasum -a 256 stream.c bench.c dot.c offset.c lookup.c) > "$out/source.sha256"
(sysctl -n machdep.cpu.brand_string; clang --version |head -1) > "$out/machine.txt"
shapes=(48 96)
if [[ ${3:-pilot} == transfer ]]; then shapes=(40 80); fi
for rows in "${shapes[@]}"; do
  sed -e 's/static void pool(int count)/static void pool(int count,int k,int burst)/' \
      -e "s/m=32, k=4096, steps=1024/m=$rows, steps=2048/" \
      -e 's/r<15/r<10/' -e 's/i\&(count-1)/(i\/burst)\&(count-1)/g' \
      -e '/^int main(/,$d' "$src/stream.c" > "$tmp/b.c"
  test "$(grep -c 'i/burst' "$tmp/b.c")" -eq 2
  cat >> "$tmp/b.c" <<'C'
int main(void){
    int seed,k,burst;
    puts("seed,width,reuse,copies,round,position,kernel,us");
    while(scanf("%d%d%d",&seed,&k,&burst)==3){
        if(k<64 || k>8192 || k%64 || burst<1 || burst>64 || (burst&(burst-1)))return 2;
        rng=seed;
        pool(2,k,burst);
    }
    return 0;
}
C
  sed -i '' 's/if(r>=0) printf(/if(r>=0) printf("%d,%d,%d,",initial_seed,k,burst); if(r>=0) printf(/;s/const int n=m\*k;/int initial_seed=rng; const int n=m*k;/' "$tmp/b.c"
  clang -I"$src" -DDIFFERENT_WEIGHTS -mcpu=native -std=c11 -Wall -Wextra -Werror -O3 "$tmp/b.c" "$src"/{dot,offset,lookup}.c -o "$tmp/bench"
  python3 - "$rows" <<'PY' | "$tmp/bench" > "$out/$rows.csv.partial"
import sys,random
rows=int(sys.argv[1])
if rows in (40,80):
    seeds,unit,ns,bursts=range(911,915),5120,range(10,46,2),[1,2,4,8,16,32,64]
else:
    seeds,unit,ns,bursts=range(901,905),6144,range(8,40,2),[1,4,32]
for seed in seeds:
    cells=[(seed,n*unit//rows,b) for n in ns for b in bursts]
    random.Random(seed+rows).shuffle(cells)
    for cell in cells: print(*cell)
PY
  mv "$out/$rows.csv.partial" "$out/$rows.csv"
done
