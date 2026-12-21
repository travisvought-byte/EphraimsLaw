#!/usr/bin/env python3
"""Build Ephraim's Law: src/*.html bodies + data/*.json -> static pages in the repo root."""
import json, html, os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

NAV = [('index', 'Home'), ('insulin', 'The insulin fight'), ('votes', 'Who voted how'),
       ('money', 'Money trail'), ('prices', 'Drug prices'), ('cases', 'Investigations'),
       ('help', 'Get insulin now'), ('history', 'History'), ('act', 'Take action')]

SISTERS = [('https://travisvought.com', 'travisvought.com', 'all of our guides'),
           ('https://guide.vethomeguard.org', 'Veteran guide', 'veterans and families'),
           ('https://mobilitytalk.org', 'Mobility Talk', 'disability and mobility'),
           ('https://yogamomtalk.com', 'Yoga Mom Talk', 'mothers and families'),
           ('https://earthrules.org', 'Earth Rules', 'life skills'),
           ('https://ninas-map.com', "Nina's Map", 'Native people'),
           ('https://afromaps.org', 'Afromaps', 'Black communities'),
           ('https://abuseofoffice.org', 'Abuse of Office', 'officials who abuse public trust')]

GC = '<script data-goatcounter="https://vhg-guide.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'


def data(name, default):
    p = os.path.join(ROOT, 'data', name)
    return json.load(open(p)) if os.path.exists(p) else default


def srcs(items):
    out = []
    for s in items or []:
        if s.get('url'):
            out.append(f'<a href="{E(s["url"])}">{E(s.get("label") or s["url"])}</a>')
    return ('<p class="src"><span aria-hidden="true">📎</span> Sources: ' + '; '.join(out) + '</p>') if out else ''


def timeline():
    t = data('federal_timeline.json', {}).get('events', [])
    if not t:
        return ''
    rows = []
    for e in sorted(t, key=lambda x: x.get('date', '')):
        rows.append(f'<li><time>{E(e.get("date",""))}</time><h3>{E(e.get("title",""))}</h3>'
                    f'<p>{E(e.get("what",""))}</p>'
                    + (f'<p><strong>Outcome:</strong> {E(e["outcome"])}</p>' if e.get('outcome') else '')
                    + srcs(e.get('sources')) + '</li>')
    return '<ol class="timeline">' + ''.join(rows) + '</ol>'


def rollcall(key, caption):
    r = data('federal_timeline.json', {}).get(key, [])
    if not r:
        return ''
    r = sorted(r, key=lambda x: (x.get('state', ''), x.get('name', '')))
    body = ''.join(f'<tr data-vote="{E(x.get("vote","").lower())}"><td>{E(x.get("name",""))}</td><td>{E(x.get("party",""))}</td>'
                   f'<td>{E(x.get("state",""))}</td><td class="v">{E(x.get("vote",""))}</td></tr>' for x in r)
    return (f'<div class="tablewrap"><table class="votes"><caption>{E(caption)}</caption>'
            '<thead><tr><th scope="col">Member</th><th scope="col">Party</th><th scope="col">State</th><th scope="col">Vote</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def cards(items, fields):
    out = []
    for it in items:
        title = it.get(fields[0], '')
        lines = ''.join(f'<p><strong>{E(lbl)}:</strong> {E(str(it[k]))}</p>' for k, lbl in fields[1:] if it.get(k))
        extra = ''
        if it.get('url'):
            extra += f'<p><a href="{E(it["url"])}">Official page</a></p>'
        if it.get('phone'):
            extra += f'<p>📞 <a href="tel:{E(re.sub(r"[^0-9+]", "", it["phone"]))}">{E(it["phone"])}</a></p>'
        out.append(f'<article class="card"><h3>{E(title)}</h3>{lines}{extra}{srcs(it.get("sources"))}</article>')
    return '<div class="cards">' + ''.join(out) + '</div>' if out else ''


def expand(body):
    reps = {
        '{{timeline}}': timeline,
        '{{house2022}}': lambda: rollcall('house_2022_rollcall', 'House vote on the Affordable Insulin Now Act, March 31, 2022'),
        '{{senate2022}}': lambda: rollcall('senate_2022_vote314', 'Senate Vote 314 on a $35 insulin cap for private insurance, August 7, 2022'),
        '{{programs}}': lambda: cards(data('help_programs.json', {}).get('programs', []),
                                      ['name', ('run_by', 'Run by'), ('who_qualifies', 'Who qualifies'), ('cost', 'Cost'), ('how', 'How to get it')]),
        '{{statecaps}}': lambda: cards(data('state_caps.json', {}).get('states', []),
                                       ['state', ('cap', 'Cap'), ('covers', 'Covers'), ('effective', 'Since'), ('law', 'Law'), ('emergency_supply', 'Emergency supply')]),
        '{{drugs}}': lambda: cards(data('cost_vs_price.json', {}).get('drugs', []),
                                   ['drug', ('use', 'Used for'), ('production_cost', 'Cost to make'), ('us_price', 'U.S. price'), ('price_type', 'Price type'), ('other_countries', 'Other countries'), ('year', 'Year')]),
        '{{cases}}': lambda: cards(data('cases.json', {}).get('cases', []),
                                   ['name', ('brought_by', 'Brought by'), ('against', 'Against'), ('alleged', 'Alleged'), ('filed', 'Filed'), ('status', 'Status')]),
        '{{money}}': lambda: cards(data('money.json', {}).get('contributions', []),
                                   ['recipient', ('contributor', 'From'), ('date', 'Date'), ('amount', 'Amount')]),
        '{{history}}': lambda: '<ol class="timeline">' + ''.join(
            f'<li><time>{E(str(e.get("year","")))}</time><p>{E(e.get("what",""))}</p>{srcs(e.get("sources"))}</li>'
            for e in data('history.json', {}).get('events', [])) + '</ol>',
        '{{next}}': lambda: cards(data('next.json', {}).get('next', []), ['who', ('what', 'What')]),
        '{{contact}}': lambda: cards(data('next.json', {}).get('contact', []), ['label']),
    }
    for k, f in reps.items():
        if k in body:
            body = body.replace(k, f() or '<p class="empty">Being researched. Check back soon.</p>')
    return body


def shell(name, title, body):
    nav = ''.join(f'<li><a href="{n}.html"' + (' aria-current="page"' if n == name else '') + f'>{E(t)}</a></li>' for n, t in NAV)
    sis = ''.join(f'<li><a href="{u}">{E(t)}</a>: {E(d)}</li>' for u, t, d in SISTERS)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · Ephraim's Law</title>
<meta name="description" content="Ephraim's Law: insulin and drug prices in America, who blocked the fixes, and how to get insulin now. Every fact sourced.">
<link rel="stylesheet" href="style.css">{GC}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="index.html"><span aria-hidden="true">⚖️</span> Ephraim's Law</a>
<nav aria-label="Main"><ul>{nav}</ul></nav></header>
<main id="main">{body}</main>
<footer><p>Ephraim's Law is built and kept by Travis Vought in Marengo, Ohio, the Heart of America. Every claim links to its source. Corrections: <a href="mailto:travis@vethomeguard.org">travis@vethomeguard.org</a>.</p>
<h2>Sister guides</h2><ul class="sisters">{sis}</ul></footer>
</body></html>
'''


def main():
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    pages = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'src', '*.html'))):
        name = os.path.basename(f)[:-5]
        txt = open(f).read()
        m = re.match(r'<!-- title: (.*?) -->\n', txt)
        title = m.group(1) if m else name
        body = expand(txt[m.end():] if m else txt)
        open(os.path.join(ROOT, name + '.html'), 'w').write(shell(name, title, body))
        pages.append(name)
    sm = ''.join(f'<url><loc>https://ephraimslaw.org/{p}.html</loc></url>' for p in pages)
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    print(f'{len(pages)} pages')


if __name__ == '__main__':
    main()
