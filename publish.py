"""Compile reviewed JSON documents into a searchable static site and a SQLite snapshot."""
import html,json,math,re,sqlite3,sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'docs'
def esc(x):
    return html.escape(str(x),quote=True)
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def text(value):
    if not isinstance(value,str) or not value.strip():raise ValueError('Expected nonempty text')
    return esc(value)
def chart(c):
    vals=c['values']
    if not isinstance(vals,dict) or not 1<=len(vals)<=100 or any(type(v) not in (int,float) or not math.isfinite(v) for v in vals.values()):
        raise ValueError('Use 1–100 labeled finite numbers per chart')
    kind=c.get('type','bars')
    unit=esc(c.get('unit',''))
    body='<small>'+text(c['title'])+'</small>'
    numbers=list(vals.values())
    hi=max(0,max(numbers));lo=min(0,min(numbers))
    span=hi-lo or 1
    if kind=='line':
        if len(numbers)<2:raise ValueError('A line needs at least two points')
        points=' '.join(f'{8+384*i/(len(numbers)-1):.2f},{122-110*(v-lo)/span:.2f}' for i,v in enumerate(numbers))
        body+=f'<svg aria-hidden="true" viewBox="0 0 400 135"><polyline points="{points}" fill="none" stroke="#beec94" stroke-width="3"/></svg>'
        body+='<div class="row"><span>'+esc(next(iter(vals)))+'</span><span>'+esc(next(reversed(vals)))+'</span></div><details><summary>Values</summary>'
    elif kind!='bars':raise ValueError('Use bars or line')
    for k,v in vals.items():
        body+=f'<div class="row"><span>{text(k)}</span><strong>{v:,}{unit}</strong></div>'
        if kind=='bars':
            offset=(min(0,v)-lo)/span*100
            color='peach' if v<0 else ''
            body+=f'<div class="bar {color}"><i style="margin-left:{offset:.4f}%;width:{abs(v)/span*100:.4f}%"></i></div>'
    return '<div class="chart">'+body+('</details>' if kind=='line' else '')+'</div>'

def render(doc):
    key=doc['id']
    title=text(doc['title']);intro=text(doc['summary']);topic=text(doc['category'])
    story=''.join('<div class="part"><small>'+label+'</small><p>'+text(doc[k])+'</p></div>'
                  for k,label in [('challenge','Why it’s hard'),('approach','How we tackled it'),('swarm','Why a swarm can help'),('result','What we found')] if doc.get(k))
    if key in ('health' ,'math','coverage','order'):
        markup=(ROOT/f'templates/{key}.html').read_text().replace('@@TITLE@@',title).replace('@@INTRO@@',intro).replace('@@STORY@@',story)
    else:
        sources=''
        for link in doc.get('sources',[]):
            u=link['url']
            if urlsplit(u).scheme!='https' or not urlsplit(u).hostname:raise ValueError('Use HTTPS sources')
            sources+=f'<p><a href="{esc(u)}">{text(link["label"])} ↗</a></p>'
        charts=doc.get('charts',[])
        if not charts and isinstance(doc.get('data'),dict) and doc['data'] and all(type(v) in (int,float) for v in doc['data'].values()):
            charts=[dict(title='Measurements',values=doc['data'])]
        visual=''.join(map(chart,charts))
        if not visual: visual='<small>Evidence</small><p>'+text(doc.get('finding',doc['summary']))+'</p>'
        limits=text(doc.get('limits','Scope and limitations pending review.'))
        markup=f'''<section class="study" id="{key}"><div><small class="tag">{topic} · {esc(doc.get("status","Exploratory"))}</small>
<h2>{title}</h2><p>{intro}</p>{story}<p>{limits}</p>{sources}<a href="records/{key}.json">Data ↓</a></div>
<div class="board">{visual}</div></section>'''
    search=esc(' '.join(str(doc.get(k,'')) for k in ('category','title','summary','tags','finding','id','result','challenge','approach','swarm')).lower())
    return markup.replace('<section ',f'<section data-topic="{topic}" data-search="{search}" ',1)

def main():
    out=OUT/'records'
    out.mkdir(exist_ok=True)
    for old in out.glob('*.json'):old.unlink()
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE findings(id TEXT PRIMARY KEY, document TEXT NOT NULL CHECK(json_valid(document)))')
    for path in sorted((ROOT/'findings').glob('*.json')):
        if path.stat().st_size>2_000_000:raise ValueError(f'{path} exceeds 2 MB. Link large datasets separately.')
        d=json.loads(path.read_text())
        if not re.fullmatch('[a-z][a-z0-9-]{0,62}',path.stem) or d['id']!=path.stem or d['id'] in ('frontier','before','after','search','topic','join','count','studies','rates','curve','sweep','extra','lost','decode','equation','mosaic','y25','y26','matrix','detail'):
            raise ValueError(f'Invalid or reserved id in {path}')
        db.execute('INSERT INTO findings VALUES(?,?)',(d['id'],json.dumps(d,allow_nan=False)))
    docs=[json.loads(row[0]) for row in db.execute("""SELECT document FROM findings ORDER BY
        json_extract(document,'$.published') DESC, coalesce(json_extract(document,'$.position'),0),id""")]
    sections='\n'.join(render(d) for d in docs)
    topics=''.join('<option>'+esc(c)+'</option>' for c in sorted({d['category'] for d in docs}))
    byid={d['id']:d for d in docs}
    for d in docs:write(out/(d['id']+'.json'),d)
    write(OUT/'findings.json',{dest:byid[key]['data'] for key,dest in [('health','clinvar'),('math','checksum'),('coverage','coverage')]})
    write(OUT/'evidence.json',byid['order']['data'])
    write(OUT/'catalog.json',[{k:d[k] for k in ('id','title','summary','published','category')} for d in docs])
    template=(ROOT/'templates/home.html').read_text()
    (OUT/'index.html').write_text(template.replace('@@TOPICS@@',topics).replace('@@STUDIES@@',sections))
    db.commit()
    with sqlite3.connect(OUT/'findings.sqlite') as filedb:db.backup(filedb)
    print(f'{len(docs)} findings published')
if __name__=='__main__': main()
