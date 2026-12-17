"""Operator-only replay. Reserve $1 conservatively per 120-second CPU invocation.
The $100 UTC monthly ledger is local to this coordinator, not an account limit.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, sqlite3, sys
import modal
from replay import replay

root=Path(__file__).resolve().parent
raw=(root/'docs/evidence.json').read_bytes()
digest=hashlib.sha256(raw).hexdigest()
data=json.loads(raw)
expected=replay(data)
if sys.argv[1:]!=['--approve',digest]:
    raise SystemExit('Review docs/evidence.json, then approve the exact digest with --approve '+digest)
fn=modal.Function.from_name('swarmbench-audit','audit')
state=Path.home()/'.local/state/swarmbench-dispatch'
state.mkdir(parents=True,exist_ok=True,mode=0o700)
db=sqlite3.connect(state/'budget.sqlite')
month=datetime.now(timezone.utc).strftime('%Y-%m')
with db:
    db.execute('CREATE TABLE IF NOT EXISTS jobs(month TEXT, digest TEXT, status TEXT, PRIMARY KEY(month,digest))')
    db.execute('BEGIN IMMEDIATE')
    if db.execute('SELECT count(*) FROM jobs WHERE month=?',(month,)).fetchone()[0]>=100:
        raise SystemExit('Monthly reservations exhausted')
    db.execute('INSERT INTO jobs VALUES(?,?,?)',(month,digest,'reserved'))
call=fn.spawn(data)
with db:
    db.execute('UPDATE jobs SET status=? WHERE month=? AND digest=?',(call.object_id,month,digest))
result=call.get(timeout=300)
if result!=expected: raise RuntimeError('Replay mismatch')
(state/(digest+'.json')).write_text(json.dumps(result,indent=2))
print('Replay matches',digest)
