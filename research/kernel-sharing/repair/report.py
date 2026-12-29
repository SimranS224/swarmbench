"""Build a standalone offline view from the scored queue records."""
import json
from pathlib import Path
from queue_score import read, results

root = Path(__file__).resolve().parent
data = read(root/'requests.csv')
series = {r:list(zip(*results(data,r))) for r in (32,64)}
page = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Four matrices, two winners · SwarmBench</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:32px 5%;max-width:950px;background:#fafaf7;color:#182b30;font:16px/1.55 system-ui}
h1{font-size:clamp(27px,5vw,44px);line-height:1.12;letter-spacing:-.04em;margin:18px 0}h2{font-size:20px;line-height:1.3;margin:0}
p{max-width:72ch}small,header{color:#466065;font-weight:580}header{letter-spacing:.1em;font-size:12px}
button{font:inherit;padding:6px 11px;border:1px solid #bac8c7;background:#fff;color:#294344;cursor:pointer;border-radius:8px;margin:3px 4px 3px 0}
button[aria-pressed=true]{background:#174e4b;color:#fff}section{padding:19px 0;border-top:1px solid #bac8c7}
nav{margin:20px 0} .trace{display:flex;height:15px;gap:1px;margin:12px 0 17px}
.trace i{flex:1}.bar{display:grid;grid-template-columns:85px 1fr 80px;gap:10px;align-items:center;margin:5px 0;font-size:14px}
.bar i{height:12px;border-radius:3px;background:#aec0bf}.bar b{text-align:right;font-variant-numeric:tabular-nums}
.best i{background:#047668}.best{color:#066152;font-weight:650}
strong{color:#09665e}footer{font-size:14px;color:#455c60}
</style>
<header>SWARMBENCH &nbsp; / &nbsp; APPLE M4 CPU</header>
<h1>Four matrices. Same requests.<br>Which kernel wins?</h1>
<p>Every batch has 2,048 different input vectors. Each strip shows one window of 64 requests. Each color stands for a different matrix. We only change the order of work and write every answer back to its original position.</p>
<nav aria-label="Shape and trial"><div id="shape"></div><div id="seed"></div></nav>
<p id="summary" aria-live="polite"></p>
<small>Time per request in microseconds · shorter is faster</small>
<div id="charts"></div>
<footer>Each trial uses the median of seven timing rounds. The overall bars show medians across six seeds. Savings are the median of the six paired reductions. The faster kernel is highlighted. No packing, schedule construction, queue delay or end-to-end model inference is included.</footer>
<h2 style="margin-top:26px">What the swarms contributed</h2>
<p>Two local Qwen swarms chose the same rule on an earlier two-matrix test. A simple fixed rule tied them on withheld cases. The four-matrix experiment came from a separate researcher prediction and an independent worker’s test design. These timings measure a scheduling effect, not the value of adding agents.</p>
<script>
const series=DATA;
let rows=32,seed=0;
function controls(id,options,selected,change){
 const el=document.getElementById(id);el.replaceChildren();
 for(const [label,key] of options){
 const b=document.createElement('button');b.textContent=label;b.setAttribute('aria-pressed',String(selected===key));
 b.onclick=()=>{change(key);draw();document.querySelector('#'+id+' [aria-pressed=true]').focus()};el.append(b)}
}
function draw(){
 controls('shape',[['32 × 1,792',32],['64 × 896',64]],rows,k=>rows=k);
 controls('seed',[['Median',0],...series[rows].map((_,i)=>[String(941+i),i+1])],seed,k=>seed=k);
 let v=series[rows][seed-1]||series[rows][0].map((_,i)=>{let a=series[rows].map(s=>s[i]).sort((a,b)=>a-b);return (a[2]+a[3])/2});
 document.getElementById('summary').innerHTML='Compared with the fastest arrival-order kernel, pairing took <strong>'+v[7].toFixed(1)+'% less time</strong> and grouping took <strong>'+v[8].toFixed(1)+'% less time</strong>.';
 document.getElementById('charts').innerHTML=['Arrival order · ABCD repeated','Paired · AB repeated, then CD','Grouped · 16 requests per matrix'].map((title,p)=>{
 let strip=Array.from({length:64},(_,i)=>{let j=[i%4,i%2+2*Math.floor(i/32),Math.floor(i/16)][p];
 return '<i style="background:'+['#145658','#ed9641','#8470bc','#5bb9a9'][j]+'"></i>'}).join('');
 let bars=['Expanded','Packed'].map((name,k)=>{let t=v[2*p+k];return '<div class="bar '+(t<v[2*p+1-k]?'best':'')+'">'+name+'<i style="width:'+100*t/.60+'%"></i><b>'+t.toFixed(4)+' µs</b></div>'}).join('');
 return '<section><h2>'+title+'</h2><div class="trace" aria-hidden="true">'+strip+'</div>'+bars+'</section>'}).join('');
}
draw()
</script></html>"""
(root/'report.html').write_text(page.replace('=DATA;', '='+json.dumps(series)+';'))
