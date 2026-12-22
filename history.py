"""Write a portable report with per-size results and historical observations."""
from pathlib import Path
import json
out=Path('results')
def read(p):return json.loads(Path(p).read_text())
history=read('history.json')
history.append({'run':'current','measurements':read(out/'benchmark.json')})
(out/'history.json').write_text(json.dumps(history,indent=2))
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ABAP Documents · test report</title>
<style>body{margin:4vw auto;max-width:900px;padding:1rem;font:16px/1.6 system-ui;color:#12333c}
h1{border-top:5px solid #087867;padding-top:1rem}td,th{padding:.5rem;text-align:right;border-bottom:1px solid #dde4e8}
table{width:100%;border-collapse:collapse}div{overflow:auto}meter{width:130px}a{color:#17546c}</style>
<h1>Document checks</h1>
<p>Inspect the <a href="order.pdf">order summary</a>, <a href="packing.pdf">packing slip</a> and <a href="print-set.pdf">combined PDF</a>.
All records are synthetic. Measurements come from transpiled ABAP on Node.js.</p>
<h2>Repeated measurements</h2><p>One warmup was excluded. RSS measures the process at sample time. The 1,000 and 10,000 row cases measure calculation only.</p>
<div><table><tr><th>Lines</th><th>Mode</th><th>Runs</th><th>Median ms</th><th>p95 ms</th><th>RSS MiB</th></tr>"""
for x in read(out/'performance.json'):
    html+=f"""<tr><td>{x['count']}</td><td>{x['mode']}</td><td>{x['runs']}</td><td>{x['median_ms']:.1f}</td><td>{x['p95_ms']:.1f}</td><td>{x['rss_bytes']/1048576:.1f}</td></tr>"""
html+='</table></div><h2>Single-run observations</h2><p>Runner load and cold starts can change the result. Compare repeated measurements on the same host before investigating a slowdown.</p>'
peak=max(m['ms'] for row in history for m in row['measurements'])
for row in history:
    html+='<h3>'+row['run']+'</h3>'
    for m in row['measurements']:
        html+=f"""<p>{m['count']} lines <meter min="0" max="{peak}" value="{m['ms']}"></meter> {m['ms']:.1f} ms · {sum(m['sizes'].values())} bytes</p>"""
html+='<h2>Visual references</h2><p>Mean RGB difference on a scale from 0 to 255. Inspect the images for small changes and clipping.</p>'
for k,v in sorted(read(out/'visual.json').items()):
    if k.endswith('.pdf'):continue
    html+=f'<p><a href="{k}.png">{k}</a> · <a href="{k}-diff.png">Difference</a> {v:.2f}</p>'
(out/'report.html').write_text(html+'</html>')
