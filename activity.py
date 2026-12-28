import os,json,urllib.request,collections,html,datetime,re
from pathlib import Path
def api(path,query=None):
    req=urllib.request.Request('https://api.github.com/'+path, json.dumps({'query':query}).encode() if query else None, headers={'Authorization':'Bearer '+os.environ['GH_TOKEN']})
    return json.load(urllib.request.urlopen(req,timeout=30))
out=Path('assets')
out.mkdir(exist_ok=True)
sizes=collections.Counter()
for project in ['ai-career','Xu-Agent','zzyl-backend','zzyl-frontend','XCDianPing','sky-take-out']:
    sizes.update(api('repos/MSiWPsP/'+project+'/languages'))
total=sum(sizes.values())
items=sizes.most_common(4)
rest=total-sum(v for _,v in items)
if rest: items.append(('Other',rest))
try:
    weeks=api('graphql','{ user(login:"MSiWPsP"){ contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }')['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    days={d['date']:d['contributionCount'] for w in weeks for d in w['contributionDays']}
    assert len(days)>=365
except Exception:
    page=urllib.request.urlopen('https://github.com/users/MSiWPsP/contributions',timeout=30).read().decode()
    hints=dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution',page))
    days={}
    for tag in re.findall('<td [^>]+>',page):
        fields=dict(re.findall(r'([\w-]+)="([^"]*)"',tag))
        if fields.get('id') in hints and 'data-date' in fields:
            days[fields['data-date']]=int(hints[fields['id']].replace('No','0').replace(',',''))
assert len(days)>=365
values=[days[k] for k in sorted(days)[-365:]]
best=run=0
for v in values:
    run=run+1 if v else 0
    best=max(run,best)
def svg(h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {h}" width="840" height="{h}"><style>text{{font:16px sans-serif;fill:#374558}}@media(prefers-color-scheme:dark){{text{{fill:#d1d9e0}}}}@media(prefers-reduced-motion:reduce){{.snake{{display:none}}}}</style>'
for cn in [False,True]:
    a,b,c,d=('近 365 天贡献','当前连续','最长连续','五个项目的语言分布') if cn else ('Contributions · 365 days','Current streak','Longest streak','Languages · Five projects')
    unit=' 天' if cn else 'd'
    s=svg(129)+''.join(f'<rect x="{x}" y="1" width="{w}" height="126" rx="10" fill="none" stroke="#788598" stroke-opacity=".45"/>' for x,w in [(1,341),(355,484)])
    s+=f'<text x="18" y="29">{a}</text><text x="18" y="71" style="font:bold 32px sans-serif">{sum(values):,}</text><text x="18" y="107" style="font-size:14px">{b} {run}{unit}  ·  {c} {best}{unit}</text><text x="373" y="29">{d}</text>'
    x=373
    for i,(name,n) in enumerate(items):
        color=['#dc8f50','#37b789','#539bf5','#b08be3','#8995a5'][i]
        w=n/total*448
        tx=374+i%3*151
        ty=78+i//3*26
        if cn and name=='Other': name='其他'
        s+=f'<rect x="{x:.2f}" y="43" width="{w:.2f}" height="10" fill="{color}"/><circle cx="{tx+4}" cy="{ty-5}" r="4" fill="{color}"/><text x="{tx+14}" y="{ty}" style="font-size:14px">{html.escape(name)} {n/total:.1%}</text>'
        x+=w
    (out/('stats-cn.svg' if cn else 'stats-en.svg')).write_text(s+'</svg>')
s=svg(114)
pad=(datetime.date.fromisoformat(sorted(days)[-365]).weekday()+1)%7
pts=[]
for i,v in enumerate(values):
    x,y=divmod(pad+i,7)
    color=['#8492a433','#116329','#1a7f37','#2da44e','#56d364'][min(4,v.bit_length())]
    s+=f'<rect x="{x*15.85:.2f}" y="{y*16+2}" width="13" height="13" rx="2" fill="{color}"/>'
for y in range(7):
    pts+=[f'{x*15.85+6.5:.2f},{y*16+8.5}' for x in ([0,52] if y%2==0 else [52,0])]
path='M'+' L'.join(pts+['52,112','6.5,112','6.5,8.5'])
s+=f'<path class="snake" d="{path}" fill="none" stroke="#58a6ff" stroke-linecap="round" stroke-width="10" pathLength="1000" stroke-dasharray="12 988"><animate attributeName="stroke-dashoffset" from="0" to="-1000" dur="26s" repeatCount="indefinite"/></path>'
(out/'activity.svg').write_text(s+'</svg>')
