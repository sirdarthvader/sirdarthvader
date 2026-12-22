"""Draws the activity graphs for the profile README: contributions, commit hours, languages.

Runs in GitHub Actions with GITHUB_TOKEN. Standard library only.
Preview without a token: python3 stats.py --data sample.json
"""
import datetime as dt
import html
import json
import os
import sys
import urllib.request
from collections import Counter

USER = os.environ.get('GH_USER', 'sirdarthvader')
OUT = os.environ.get('OUT_DIR', 'dist')
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

RED, OCHRE = '#D85D66', '#E7B84D'
BG, LINE, EMPTY = '#0D1117', '#30363D', '#21262D'
HEAD, MUTED = '#F0F6FC', '#8B949E'
SHADES = [RED, OCHRE, '#B04650', '#C79A35', '#7E3239', '#8F6E26']
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SKIP_LANGS = {'HTML', 'CSS', 'SCSS', 'Shell', 'Makefile', 'Dockerfile', 'Jupyter Notebook', 'MDX', 'Astro'}
esc = html.escape


def api(url, body=None):
    req = urllib.request.Request(
        url, data=json.dumps(body).encode() if body else None,
        headers={'Authorization': f"bearer {os.environ['GITHUB_TOKEN']}", 'User-Agent': USER,
                 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch():
    query = '''query($u:String!){user(login:$u){
      contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
      repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){nodes{
        name languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}'''
    user = api('https://api.github.com/graphql', {'query': query, 'variables': {'u': USER}})['data']['user']
    days = {d['date']: d['contributionCount']
            for w in user['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']}
    langs, hours = Counter(), Counter()
    for repo in user['repositories']['nodes']:
        for edge in repo['languages']['edges']:
            langs[edge['node']['name']] += edge['size']
        try:
            for c in api(f"https://api.github.com/repos/{USER}/{repo['name']}/commits?author={USER}&per_page=100"):
                when = dt.datetime.fromisoformat(c['commit']['author']['date'].replace('Z', '+00:00'))
                hours[when.astimezone(IST).hour] += 1
        except Exception as err:  # empty repos answer 409
            print('skipped', repo['name'], err)
    return days, dict(langs), dict(hours)


def panel(w, h, title, note=''):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>'
         f'<radialGradient id="glow" cx="1" cy="0" r="0.85"><stop offset="0" stop-color="{RED}" stop-opacity=".15"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{OCHRE}"/><stop offset=".35" stop-color="{RED}"/><stop offset="1" stop-color="#5E2329"/></linearGradient></defs>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{BG}" stroke="{LINE}"/>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="url(#glow)"/>'
         f'<rect x="24" y="27" width="8" height="8" rx="1.5" fill="{RED}" transform="rotate(45 28 31)"/>'
         f'<text x="42" y="35" font-family="{MONO}" font-size="11" letter-spacing="1.2" fill="{MUTED}">{esc(title.upper())}</text>')
    if note:
        s += f'<text x="{w - 24}" y="35" text-anchor="end" font-family="{MONO}" font-size="11" fill="{OCHRE}">{esc(note)}</text>'
    return s


def bar(x, y_base, width, value, peak, height):
    h = max(2, value / peak * height) if value else 2
    fill = 'url(#bar)' if value else EMPTY
    return f'<rect x="{x:.1f}" y="{y_base - h:.1f}" width="{width:.1f}" height="{h:.1f}" rx="2.5" fill="{fill}"/>'


def streak(days):
    best = run = 0
    for d in sorted(days):
        run = run + 1 if days[d] else 0
        best = max(best, run)
    return best


def activity_svg(days):
    ds = sorted(days)[-364:]
    weeks = [sum(days[d] for d in ds[i:i + 7]) for i in range(0, len(ds), 7)]
    top_day = max(ds, key=lambda d: days[d])
    W, H = 840, 300
    s = panel(W, H, 'contributions · last 12 months', 'updated twice a day')
    figures = [(sum(days[d] for d in ds), 'contributions'), (sum(1 for d in ds if days[d]), 'active days'),
               (f'{streak({d: days[d] for d in ds})}d', 'longest streak'),
               (days[top_day], f'best day · {dt.date.fromisoformat(top_day):%b} {dt.date.fromisoformat(top_day).day}'.lower())]
    for i, (value, label) in enumerate(figures):
        x = 28 + i * 200
        s += f'<text x="{x}" y="84" font-family="{SANS}" font-size="30" font-weight="700" fill="{HEAD}">{esc(str(value))}</text>'
        s += f'<text x="{x}" y="104" font-family="{MONO}" font-size="11" fill="{MUTED}">{esc(label)}</text>'
    x0, base, cw = 28, 268, (W - 56) / len(weeks)
    peak = max(weeks) or 1
    s += f'<line x1="{x0}" y1="{base}" x2="{W - 28}" y2="{base}" stroke="{LINE}"/>'
    s += ''.join(bar(x0 + i * cw + 1.5, base, cw - 3, v, peak, 130) for i, v in enumerate(weeks))
    last = None
    for i in range(len(weeks)):
        month = dt.date.fromisoformat(ds[i * 7]).strftime('%b').lower()
        if month != last and i < len(weeks) - 2:
            s += f'<text x="{x0 + i * cw:.1f}" y="{base + 18}" font-family="{MONO}" font-size="10" fill="{MUTED}">{month}</text>'
        last = month
    return s + '</svg>'


def hours_svg(hours):
    W, H = 410, 260
    label = lambda h: f'{(h % 12) or 12} {"am" if h < 12 else "pm"}'
    total = sum(hours.values()) or 1
    peak_hour = max(range(24), key=lambda h: hours.get(h, 0))
    s = panel(W, H, 'when i commit · ist', f'peak {label(peak_hour)}')
    late = sum(hours.get(h, 0) for h in (22, 23, 0, 1, 2, 3, 4)) / total
    s += f'<text x="24" y="70" font-family="{SANS}" font-size="15" font-weight="600" fill="{HEAD}">{late:.0%} of commits land between 10 pm and 5 am</text>'
    x0, base, cw = 24, 212, (W - 48) / 24
    peak = max(hours.values()) if hours else 1
    s += ''.join(bar(x0 + h * cw + 1.5, base, cw - 3, hours.get(h, 0), peak, 110) for h in range(24))
    for h in (0, 6, 12, 18):
        s += f'<text x="{x0 + h * cw:.1f}" y="{base + 18}" font-family="{MONO}" font-size="10" fill="{MUTED}">{label(h)}</text>'
    return s + '</svg>'


def languages_svg(langs):
    W, H = 410, 260
    ranked = sorted(((k, v) for k, v in langs.items() if k not in SKIP_LANGS), key=lambda kv: -kv[1])
    total_all = sum(v for _, v in ranked) or 1
    items = [(k, v) for k, v in ranked if v / total_all >= 0.01][:6]
    total = sum(v for _, v in items) or 1
    s = panel(W, H, 'top languages', 'public repos')
    x = 24
    for i, (_, v) in enumerate(items):
        w = (W - 48) * v / total
        s += f'<rect x="{x:.1f}" y="56" width="{max(w - 2, 1):.1f}" height="10" rx="3" fill="{SHADES[i]}"/>'
        x += w
    for i, (name, v) in enumerate(items):
        y, cx = 98 + (i % 3) * 32, 24 + (i // 3) * 190
        s += (f'<circle cx="{cx + 5}" cy="{y - 4}" r="5" fill="{SHADES[i]}"/>'
              f'<text x="{cx + 18}" y="{y}" font-family="{SANS}" font-size="14" font-weight="600" fill="{HEAD}">{esc(name.lower())}</text>'
              f'<text x="{cx + 168}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">{v / total:.0%}</text>')
    s += f'<text x="24" y="{H - 24}" font-family="{MONO}" font-size="11" fill="{MUTED}">by code size, markup and config excluded</text>'
    return s + '</svg>'


if __name__ == '__main__':
    if '--data' in sys.argv:
        data = json.load(open(sys.argv[sys.argv.index('--data') + 1]))
        days, langs, hours = data['days'], data['langs'], {int(k): v for k, v in data['hours'].items()}
    else:
        days, langs, hours = fetch()
    os.makedirs(OUT, exist_ok=True)
    for name, svg in (('activity.svg', activity_svg(days)), ('hours.svg', hours_svg(hours)),
                      ('languages.svg', languages_svg(langs))):
        with open(os.path.join(OUT, name), 'w') as f:
            f.write(svg)
        print('wrote', name)
