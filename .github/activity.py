import json, os, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

def scores(days):
    run = best = 0
    for n in days:
        run = run + 1 if n else 0
        best = max(run, best)
    current = 0
    for n in reversed(days if days[-1] else days[:-1]):
        if not n:
            break
        current += 1
    return sum(days), current, best, sum(n > 0 for n in days)

def render(values):
    s = Path('banner.svg').read_text().split('<defs>')[1].split('<style>')[0]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="176" viewBox="0 0 1200 176"><defs>{s}</defs>'
    for c in ['bg','grid']:
        svg += f'<rect width="1200" height="176" rx="14" fill="url(#{c})"/>'
    svg += '<g font-family="Arial,sans-serif" text-anchor="middle"><text x="600" y="31" font-size="17" letter-spacing="3" fill="#92cfff">LAST 365 DAYS</text>'
    for i,(label,value) in enumerate(zip(['Contributions','Current streak','Longest streak','Active days'],values)):
        x = 150+300*i
        if i:
            svg += f'<path d="M{x-150} 56v90" stroke="#38567d"/>'
        svg += f'<text x="{x}" y="102" font-size="52" font-weight="bold" fill="#75dfff">{value}</text><text x="{x}" y="143" font-size="23" fill="#deebff">{label}</text>'
    Path('assets/stats.svg').write_text(svg+'</g></svg>')

if __name__ == '__main__':
    now = datetime.now(timezone.utc)
    start = (now-timedelta(days=364)).replace(hour=0,minute=0,second=0,microsecond=0)
    query = """query($user:String!, $from:DateTime!, $to:DateTime!){
      user(login:$user){ contributionsCollection(from:$from,to:$to){
        contributionCalendar{weeks{contributionDays{date contributionCount}}}
      }}
    }"""
    body = dict(query=query,variables=dict(user=os.environ['OWNER'], **{'from':start.isoformat(),'to':now.isoformat()}))
    req = urllib.request.Request('https://api.github.com/graphql',json.dumps(body).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
    result = json.load(urllib.request.urlopen(req,timeout=45))
    if result.get('errors'):
        raise RuntimeError(result['errors'])
    weeks = result['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    counts = {d['date']:d['contributionCount'] for w in weeks for d in w['contributionDays']}
    render(scores([counts[(start.date()+timedelta(days=i)).isoformat()] for i in range(365)]))
