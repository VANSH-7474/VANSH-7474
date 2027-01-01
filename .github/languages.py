import json, os, urllib.request
from collections import Counter
from pathlib import Path
from html import escape

def get(path):
    request = urllib.request.Request('https://api.github.com/'+path, headers={'Authorization':'Bearer '+os.environ['GH_TOKEN']})
    with urllib.request.urlopen(request,timeout=30) as response:
        return json.load(response)

def collect(owner):
    totals = Counter()
    page = 1
    count = 0
    while True:
        repos = get(f'users/{owner}/repos?type=owner&per_page=100&page={page}')
        for repo in repos:
            if repo['fork'] or repo['private']:
                continue
            data = get('repos/'+repo['full_name']+'/languages')
            totals.update(data)
            count += bool(data)
        if len(repos)<100:
            return totals,count
        page += 1

def chart(totals, caption):
    items = sorted(((k,v) for k,v in totals.items() if v>0),key=lambda x:(-x[1],x[0]))
    total = sum(v for k,v in items)
    h = 154+58*max(1,(len(items)+2)//3)
    colors = ['#65dfff','#538fff','#bda3ff','#54dfac','#ffc471','#fb87af','#adceff','#e0e68a']
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}">
<defs><linearGradient id="bg" x2="1" y2=".4"><stop stop-color="#08090b"/><stop offset="1" stop-color="#18191c"/></linearGradient>
<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" stroke="#92959b" stroke-opacity=".09" fill="none"/></pattern>
<clipPath id="bar"><rect x="40" y="88" width="1120" height="20" rx="10"/></clipPath></defs>
<rect width="1200" height="{h}" rx="14" fill="url(#bg)"/><rect width="1200" height="{h}" rx="14" fill="url(#grid)"/>
<g font-family="Arial,sans-serif" fill="#f3f7ff"><text x="40" y="55" font-size="31" font-weight="bold">Languages</text>
<text x="1160" y="54" text-anchor="end" fill="#a6c8ed" font-size="21">{escape(caption)}</text>'''
    x = 40
    if not items:
        svg += '<text x="40" y="147" font-size="23">No language data available yet</text>'
    for i,(name,n) in enumerate(items):
        w = 1120*n/total
        color = colors[i%len(colors)]
        pct = f'{100*n/total:.2f}%' if n*10000>=total else '&lt;0.01%'
        a,b = 40+386*(i%3),161+58*(i//3)
        font = min(24,360/max(1,len(name)))
        svg += f'''<rect clip-path="url(#bar)" x="{x}" y="88" width="{w}" height="20" fill="{color}"/>
<circle cx="{a+9}" cy="{b-8}" r="8" fill="{color}"/>
<text x="{a+30}" y="{b}" font-size="{font}">{escape(name)}</text>
<text x="{a+344}" y="{b}" text-anchor="end" font-size="23" fill="#bad8ff">{pct}</text>'''
        x += w
    return svg+'</g></svg>'

if __name__ == '__main__':
    data,count = collect(os.environ['OWNER'])
    Path('assets').mkdir(exist_ok=True)
    Path('assets/languages.svg').write_text(chart(data,f'By code bytes · {count} public source repos'))
