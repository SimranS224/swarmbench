#!/usr/bin/env bash
# Isolated local smoke test. Only trusted, fixed inputs go to Superfluid.
set -euo pipefail
cd "$(dirname "$0")"
export OAS_PERSON=1 PYTHONDONTWRITEBYTECODE=1
unset CLAUDECODE OAS_AGENT_SESSION
export PATH="${OAS_BIN_DIR:-$HOME/.local/bin}:$PATH"
out=${1:?fresh output directory}
arm=${2:?independent or shared}
mkdir "$out"
T=$(mktemp -d "/tmp/oas-sf-XXXXXX")
port=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
url="http://127.0.0.1:$port"
oas host --dir "$T/host" --url "$url" --listen "127.0.0.1:$port" --tick 2s > "$T/host.log" 2>&1 &
host=$!
cleanup() {
    kill "$host" 2>/dev/null || true
    pkill -f "bridge --dir $T/" 2>/dev/null || true
}
trap cleanup EXIT
sleep 1
member() { local name=$1; shift; OAS_HOME="$T/$name" oas "$@"; }
field() { python3 -c 'import json,sys;print(json.load(sys.stdin)[sys.argv[1]])' "$1"; }
member lead create --host "$url" --name localcheck --goal "Find a better two-call dispatch threshold" --agent lead --harness none --yes --workspace "$T/ws-lead" --min-open-rounds 2 --max-open-rounds 60 >/dev/null
roles=(crossing scaling judge)
tasks=()
for role in "${roles[@]}"; do
    member "$role" join "$url/s/localcheck" --agent "$role" --harness none --yes --workspace "$T/ws-$role" >/dev/null
    task=$(member lead task-create --title "Estimate crossover as $role" --body "Use historical timings to propose thresholds for 56 and 112 rows" --criteria "Submit two integer thresholds in thousands between 70 and 155" --starter | field task)
    member "$role" claim "$task" >/dev/null
    tasks+=("$task")
done
for i in 0 1 2; do
    role=${roles[$i]}
    task=${tasks[$i]}
    python3 workers.py run "$arm" "$role" "$out" "$T/ws-$role/review.json"
    member "$role" submit "$task" --summary "BaseRT thresholds for $role" --file review.json >/dev/null
    file=$(member lead fetch-submission "$task" | python3 -c 'import json,sys;from pathlib import Path;r=json.load(sys.stdin); f=Path(r["dir"])/"review.json";assert r["files"]==[str(f)] and not f.is_symlink();print(f)')
    cmp "$T/ws-$role/review.json" "$file"
    cp "$file" "$out/$role.json"
    answers=$(python3 workers.py check "$arm" "$role" "$out" "$file")
    action=accept
    if [[ $answers == *None* ]]; then action=send_back; fi
    member lead review "$task" "$action" --note "Schema only, no timing score yet. Values $answers" >/dev/null
    echo "$role $task $answers $action" | tee -a "$out/reviews.txt"
done
for attempt in {1..10}; do
    for role in lead "${roles[@]}"; do member "$role" root | field root; done > "$T/roots"
    if [[ $(sort -u "$T/roots" | wc -l) -eq 1 ]]; then
        echo "Four replicas agreed on $(head -1 "$T/roots")" | tee -a "$out/reviews.txt"
        exit 0
    fi
    sleep 1
done
exit 1
