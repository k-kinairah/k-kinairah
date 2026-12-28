"""Generate a local SVG dashboard from GitHub APIs. No third-party services."""
import collections
import datetime as dt
import json
import os
from pathlib import Path
from html import escape
from urllib.request import Request, urlopen
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
USER = 'k-kinairah'
PALETTE = ['#30263E', '#603358', '#A63E79', '#E54B91', '#FF8BBE']
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']


def request(url, token=None, payload=None):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'kinairah-profile-dashboard'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    data = None
    if payload is not None:
        headers['Content-Type'] = 'application/json'
        data = json.dumps(payload).encode()
    with urlopen(Request(url, data=data, headers=headers), timeout=40) as response:
        return json.load(response)


def fetch(token):
    query = '''query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date weekday contributionCount contributionLevel } }
          }
        }
      }
    }'''
    result = request('https://api.github.com/graphql', token, {'query':query, 'variables':{'login':USER}})
    if result.get('errors') or not result.get('data', {}).get('user'):
        raise RuntimeError('GitHub contribution query failed. Check token permissions in SETUP.md.')
    calendar = result['data']['user']['contributionsCollection']['contributionCalendar']
    repos = []
    page = 1
    # Public REST endpoint: no credentials needed; excludes private repository metadata.
    while True:
        batch = request(f'https://api.github.com/users/{quote(USER)}/repos?type=owner&per_page=100&page={page}')
        if not isinstance(batch, list):
            raise RuntimeError('Unexpected public repository response')
        repos.extend(r for r in batch if not r['private'] and r['owner']['login'].lower() == USER.lower())
        if len(batch) < 100:
            break
        page += 1
    return calendar, repos


def text(x,y,value,size=15,color='#F5EDF7',weight=400,extra=''):
    return f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}" {extra}>{escape(str(value))}</text>'


def wrap(body, description, height=405):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img">
<title>{escape(description)}</title>
<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#0A0D1D"/><stop offset="1" stop-color="#211731"/></linearGradient>
<linearGradient id="line"><stop stop-color="#A78BFA"/><stop offset="1" stop-color="#FF4F9A"/></linearGradient></defs>
<rect x="1" y="1" width="898" height="{height-2}" rx="15" fill="url(#bg)" stroke="#483051"/>
<path d="M15 2H885" stroke="url(#line)" stroke-width="3"/>
{body}
</svg>'''


def render(calendar, repos, updated):
    weeks = calendar['weeks']
    if not weeks or len(weeks) > 54:
        raise ValueError('Unexpected calendar size')
    days = [d for w in weeks for d in w['contributionDays']]
    if not days:
        raise ValueError('Expected daily calendar data')
    total = int(calendar['totalContributions'])
    active = sum(int(d['contributionCount']) > 0 for d in days)
    primary = collections.Counter(r['language'] for r in repos if r.get('language') and not r.get('fork'))
    start = min(d['date'] for d in days)
    end = max(d['date'] for d in days)
    body = text(26,35,'DEVELOPMENT ACTIVITY',13,'#FF75B0',700,'letter-spacing="1.5"')
    body += text(874,35,f'Updated {updated} UTC',12,'#BDB0D1',400,'text-anchor="end"')
    for idx,(label,value,detail) in enumerate([
        ('CONTRIBUTIONS',f'{total:,}','GitHub calendar period'),
        ('ACTIVE DAYS',f'{active:,}','Days with contributions'),
        ('PUBLIC REPOSITORIES',f'{len(repos):,}','Owned repositories'),
    ]):
        x=25+idx*288
        body+=f'<rect x="{x}" y="52" width="274" height="94" rx="9" fill="#1B1830" stroke="#3A2B47"/>'
        body+=text(x+14,73,label,11,'#C5B4E5',700,'letter-spacing="1"')
        body+=text(x+14,110,value,32,'#F5EDF7',700)
        body+=text(x+14,132,detail,12,'#BDB0D1')
    body+=text(26,174,'CONTRIBUTION CALENDAR',13,'#FF75B0',700,'letter-spacing="1.2"')
    body+=text(874,174,f'{start} to {end}',12,'#BDB0D1',400,'text-anchor="end"')
    # The API supplies weeks, weekday indices and relative levels; no synthetic activity.
    for x,w in enumerate(weeks):
        for d in w['contributionDays']:
            y=int(d['weekday'])
            if not 0 <= y <= 6:
                raise ValueError('Unexpected weekday')
            level=LEVELS.index(d['contributionLevel'])
            day=escape(d['date'])
            count=int(d['contributionCount'])
            body+=f'<rect x="{59+x*15}" y="{190+y*14}" width="12" height="11" rx="2" fill="{PALETTE[level]}"><title>{day}: {count} contributions</title></rect>'
    for y,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:
        body+=text(25,199+y*14,label,10,'#BDB0D1')
    body+=text(696,303,'Less',10,'#BDB0D1')
    for i,c in enumerate(PALETTE):
        body+=f'<rect x="{729+i*16}" y="294" width="12" height="11" rx="2" fill="{c}"/>'
    body+=text(815,303,'More',10,'#BDB0D1')
    body+=text(26,331,'PRIMARY LANGUAGES',13,'#FF75B0',700,'letter-spacing="1.2"')
    body+=text(874,331,'By public non-fork repository count',12,'#BDB0D1',400,'text-anchor="end"')
    if primary:
        top=sorted(primary.items(),key=lambda v:(-v[1],v[0]))[:4]
        for i,(lang,count) in enumerate(top):
            x=25+i*216
            body+=text(x,354,lang,13,'#F5EDF7',700)
            body+=text(x+195,354,count,13,'#C5B4E5',400,'text-anchor="end"')
            body+=f'<rect x="{x}" y="363" width="195" height="7" rx="3.5" fill="#30263E"/><rect x="{x}" y="363" width="{195*count/sum(primary.values()):.2f}" height="7" rx="3.5" fill="{"#FF4F9A" if i%2==0 else "#A78BFA"}"/>'
    else:
        body+=text(26,359,'No primary language data is available.',13,'#BDB0D1')
    body+=text(26,390,'Source: GitHub APIs · Calendar visibility depends on the credential used.',11,'#BDB0D1')
    return wrap(body,f'{total} contributions, {active} active days, {len(repos)} public repositories; {start} to {end}.')


def placeholder():
    body = text(28,40,'DEVELOPMENT ACTIVITY',14,'#FF75B0',700,'letter-spacing="1.5"')
    body += text(28,85,'Waiting for the first GitHub sync',27,'#F5EDF7',700)
    body += text(28,116,'Run the Update profile analytics workflow to populate this dashboard.',16,'#C5B4E5')
    body += text(28,149,'No contribution counts or language statistics have been generated yet.',13,'#BDB0D1')
    return wrap(body,'Analytics not yet synced. No data displayed.',178)


def main():
    token = os.environ.get('METRICS_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if not token:
        raise SystemExit('Missing GitHub token. See SETUP.md.')
    calendar,repos=fetch(token)
    svg=render(calendar,repos,dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d'))
    # Validate XML and only replace the existing card after success.
    import xml.etree.ElementTree as ET
    ET.fromstring(svg)
    path=ROOT/'assets'/'analytics.svg'
    temp=path.with_suffix('.tmp')
    temp.write_text(svg,encoding='utf-8')
    temp.replace(path)


if __name__ == '__main__':
    main()
