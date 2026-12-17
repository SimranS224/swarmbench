"""Finite one-core portfolio. No paid inference, no arbitrary job inputs."""
import hashlib,itertools,json,math,random,subprocess,time,sys,os,shutil
from pathlib import Path
from ortools.sat.python import cp_model
root=Path(__file__).resolve().parent
state=Path.home()/'.local/state/frontier-v1'
site=Path.home()/'perinatal-updates/srv/static/science-demos/discoveries'
state.mkdir(parents=True,exist_ok=True)
def save(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,indent=2))
    tmp.replace(path)
def points(n,kind):
    m=n-1
    def rotate(p):
        x,y,z=p
        return [(y,m-x,z),(y,z,x),(m-x,m-y,z),(m-y,x,m-z),(m-x,m-y,m-z),(x,m-y,m-z)][kind%6]
    def extra(p):
        x,y,z=p
        return [(x,y,m-z),(m-x,m-y,z),(m-x,y,m-z),(y,x,z),(y,z,x),(y,m-x,z)][kind%6]
    groups=[];owner={}
    for p in itertools.product(range(n),repeat=3):
        if p in owner:continue
        queue=[p];orbit=set()
        while queue:
            a=queue.pop()
            if a in orbit:continue
            orbit.add(a);queue.append(rotate(a))
            if kind<6:queue.append(extra(a))
        for a in orbit:owner[a]=len(groups)
        groups.append(sorted(orbit))
    return groups,owner
def cube(n,kind,seed,seconds):
    groups,owner=points(n,kind)
    model=cp_model.CpModel()
    vars=[model.new_bool_var(str(i)) for i in range(len(groups))]
    # Each maximal primitive lattice line of length >=3, once per orbit.
    lines=set()
    for x,y,z in owner:
        if (x,y,z)!=groups[owner[x,y,z]][0]:continue
        # Include all points of this line, even when the representative is internal.
        r=(n-1)//2
        for dx,dy,dz in itertools.product(range(-r,r+1),repeat=3):
            if (dx,dy,dz)<=(0,0,0) or math.gcd(dx,dy,dz)!=1:continue
            a,b,c=x,y,z
            while (a-dx,b-dy,c-dz) in owner:a,b,c=a-dx,b-dy,c-dz
            line=[]
            while (a,b,c) in owner:
                line.append(owner[a,b,c]);a,b,c=a+dx,b+dy,c+dz
            if len(line)>=3:lines.add(tuple(sorted(line)))
    for line in sorted(lines):model.add(sum(vars[i] for i in line)<=2)
    total=sum(len(g)*v for g,v in zip(groups,vars))
    model.maximize(total)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=1
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.random_seed=seed
    solver.parameters.randomize_search=True
    status=solver.solve(model)
    pts=[p for g,v in zip(groups,vars) if solver.value(v) for p in g] if status in (cp_model.OPTIMAL,cp_model.FEASIBLE) else []
    # Check all triples by integer cross products independently of line encoding.
    for a,b,c in itertools.combinations(pts,3):
        x,y,z=[i-j for i,j in zip(a,b)];u,v,w=[i-j for i,j in zip(a,c)]
        if (y*w-z*v,z*u-x*w,x*v-y*u)==(0,0,0):raise ValueError('collinear triple')
    return dict(n=n,kind=kind,seed=seed,count=len(pts),points=pts,status=solver.status_name(status))
def main():
    raw=(root.parent/'swarm-r55.g6').read_bytes()
    if hashlib.sha256(raw).hexdigest()!='067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb':raise ValueError('wrong graph archive')
    graphs=raw.decode().splitlines()
    file=state/'progress.json'
    targets={8:95,9:117,10:139,11:165}
    d=json.loads(file.read_text()) if file.exists() else dict(deadline=time.time()+86400,graphs=[],runs=[],best={},targets=targets)
    def publish(msg):
        d.update(status=msg,updated=time.time())
        save(file,d)
        save(site/'frontier.json',dict(status=msg,updated=d['updated'],deadline=d['deadline'],graphs=len(d['graphs']),rounds=len(d['runs']),best=d['best'],targets=targets,found=d.get('found')))
        print(msg,len(d['graphs']),len(d['runs']),flush=True)
    while time.time()<d['deadline'] and shutil.disk_usage(state).free>350_000_000:
        if d.get('found'):return publish('Ramsey candidate awaiting review')
        index=len(d['graphs'])
        if index<len(graphs):
            for i in range(index,min(index+41,len(graphs))):
                ans=subprocess.check_output([root/'extend'],input=graphs[i]+'\n',text=True,timeout=100).strip()
                if ans.startswith('FOUND'):
                    d['found']=[i+1,ans];return publish('Ramsey candidate awaiting review')
                if not ans.startswith('DONE '):raise ValueError(ans)
                d['graphs'].append(ans)
                publish('Checking 40-person networks')
        t=len(d['runs'])
        if t>=240:return publish('Run limit reached')
        n=list(targets)[t%4]
        if all(d['best'].get(str(k),{}).get('count',0)>=v for k,v in targets.items()):return publish('Targets reached')
        if d['best'].get(str(n),{}).get('count',0)>=targets[n]:
            n=next(k for k,v in targets.items() if d['best'].get(str(k),{}).get('count',0)<v)
        explored=[r for r in d['runs'] if r['n']==n]
        pool=[k for k in range(12) if not any(r['kind']==k and r['status']=='OPTIMAL' for r in explored)]
        if not pool:return publish('Symmetry pool exhausted for one size')
        unseen=[k for k in pool if not any(r['kind']==k for r in explored)]
        rng=random.Random(1000+t)
        kind=unseen[0] if unseen else rng.choice(pool if t//4%3==0 else sorted(pool,key=lambda k:max([r['count'] for r in explored if r['kind']==k]+[0]),reverse=True)[:3])
        publish(f'Searching {n} cubed • symmetry {kind}')
        result=cube(n,kind,1000+t,20 if t<8 else 100 if unseen else 420)
        d['runs'].append({k:v for k,v in result.items() if k!='points'})
        if result['count']>d['best'].get(str(n),{}).get('count',-1):
            d['best'][str(n)]=result
            save(state/f'cube-{n}.json',result)
        publish('Checkpoint saved')
    publish('Time or storage limit reached')
if __name__=='__main__':main()
