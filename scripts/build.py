#!/usr/bin/env python3
"""Build Ephraim's Law: src/*.html bodies + data/*.json -> static pages in the repo root."""
import json, html, os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

NAV = [('index', 'Home'), ('insulin', 'The insulin fight'), ('votes', 'Who voted how'),
       ('money', 'Money trail'), ('prices', 'Drug prices'), ('cases', 'Investigations'),
       ('records', 'Permanent records'), ('help', 'Get insulin now'), ('history', 'History'), ('act', 'Take action')]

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



STATES = {'AL':'Alabama','AK':'Alaska','AZ':'Arizona','AR':'Arkansas','CA':'California','CO':'Colorado','CT':'Connecticut','DE':'Delaware','FL':'Florida','GA':'Georgia','HI':'Hawaii','ID':'Idaho','IL':'Illinois','IN':'Indiana','IA':'Iowa','KS':'Kansas','KY':'Kentucky','LA':'Louisiana','ME':'Maine','MD':'Maryland','MA':'Massachusetts','MI':'Michigan','MN':'Minnesota','MS':'Mississippi','MO':'Missouri','MT':'Montana','NE':'Nebraska','NV':'Nevada','NH':'New Hampshire','NJ':'New Jersey','NM':'New Mexico','NY':'New York','NC':'North Carolina','ND':'North Dakota','OH':'Ohio','OK':'Oklahoma','OR':'Oregon','PA':'Pennsylvania','RI':'Rhode Island','SC':'South Carolina','SD':'South Dakota','TN':'Tennessee','TX':'Texas','UT':'Utah','VT':'Vermont','VA':'Virginia','WA':'Washington','WV':'West Virginia','WI':'Wisconsin','WY':'Wyoming','AS':'American Samoa','DC':'District of Columbia','GU':'Guam','MP':'Northern Mariana Islands','PR':'Puerto Rico','VI':'U.S. Virgin Islands'}
PARTY = {'Republican':'R','Democrat':'D','Independent':'I'}


def who(p):
    pt = PARTY.get(p['party'], p['party'][:1])
    seat = 'Sen.' if p['chamber'] == 'Senate' else 'Rep.'
    return f"{seat} {p['name']} ({pt}-{p['state']})"


def person_page(p):
    acts = ''.join(f'<li><time>{E(a["date"])}</time><h3>{E(a["chamber"])}</h3><p>{E(a["what"])}</p>{srcs(a["sources"])}</li>' for a in p['actions'])
    if p['in_office']:
        tel = re.sub(r'[^0-9]', '', p['phone'])
        contact = '<h2>📣 Tell them what you think</h2><ul class="contact">'
        if p['phone']: contact += f'<li>📞 Call: <a href="tel:{tel}">{E(p["phone"])}</a></li>'
        if p['contact_form']: contact += f'<li>✉️ <a href="{E(p["contact_form"])}">Write through their official contact form</a></li>'
        if p['url']: contact += f'<li>🌐 <a href="{E(p["url"])}">Official website</a></li>'
        if p['office']: contact += f'<li>🏛️ {E(p["office"])}</li>'
        contact += '</ul>'
        contact += ('<div class="callout"><p><strong>What to say:</strong> "I\'m calling about insulin. On ' + E(p['actions'][0]['date']) +
                    ', ' + E(p['name']) + ' ' + ('voted against' if 'vote' in p['actions'][0]['what'].lower()[:12] else 'acted against') +
                    ' lowering what patients pay for insulin and medication. People ration drugs that cost a few dollars to make. I want ' + E(p['name']) +
                    ' to support a $35 insulin cap for everyone and lower drug prices." If you live in their state or district, say so; that counts most.</p></div>')
    else:
        contact = '<p class="empty">No longer in office. This record stays.</p>'
    body = (f'<p><a href="../records.html">← All permanent records</a></p><h1>{E(who(p))}</h1>'
            f'<p class="lead">{E(STATES.get(p["state"], p["state"]))} · {E(p["chamber"])} · {"In office" if p["in_office"] else "Former member"}</p>'
            '<p>Ephraim\'s Law holds that access to insulin and life-saving medication is a human right. This is the public record of what this member did against it.</p>'
            f'<h2>The record</h2><ol class="timeline">{acts}</ol>{contact}')
    return shell('records', who(p), body, prefix='../')


def records():
    d = data('records.json', {})
    ppl = d.get('people', [])
    os.makedirs(os.path.join(ROOT, 'records'), exist_ok=True)
    for p in ppl:
        open(os.path.join(ROOT, 'records', p['bioguide'] + '.html'), 'w').write(person_page(p))
    groups = {}
    for p in ppl:
        groups.setdefault(p['state'], []).append(p)
    out = '<label for="q">Find your state or a name</label> <input id="q" type="search" autocomplete="off">'
    out += '<p><span id="count">' + str(len(ppl)) + '</span> people on record.</p>'
    for st in sorted(groups, key=lambda s: STATES.get(s, s)):
        items = ''.join(f'<li data-q="{E((p["name"]+" "+STATES.get(p["state"],"")+" "+p["state"]).lower())}"><a href="records/{p["bioguide"]}.html">{E(who(p))}</a>'
                        + ('' if p['in_office'] else ' <span class="former">former</span>') + f' · {len(p["actions"])} action{"s" if len(p["actions"])>1 else ""}</li>' for p in groups[st])
        out += f'<section class="state"><h2>{E(STATES.get(st, st))}</h2><ul>{items}</ul></section>'
    out += """<script>(function(){var q=document.getElementById('q'),c=document.getElementById('count');q.addEventListener('input',function(){var v=q.value.toLowerCase().trim(),n=0;document.querySelectorAll('.state').forEach(function(s){var any=0;s.querySelectorAll('li').forEach(function(li){var m=!v||li.dataset.q.indexOf(v)>-1;li.hidden=!m;if(m){any++;n++}});s.hidden=!any});c.textContent=n;});})();</script>"""
    return out


def capsrcs(items):
    out = []
    for s in items or []:
        if s.get('url'):
            kind = s.get('kind', '')
            out.append(f'<a href="{E(s["url"])}">{E(s.get("label") or s["url"])}</a>' + (f' ({E(kind)})' if kind else ''))
    return ('<p class="src"><span aria-hidden="true">📎</span> Sources: ' + '; '.join(out) + '</p>') if out else ''


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def statecaps():
    d = data('state_caps.json', {})
    rows = d.get('states', [])
    if not rows:
        return ''
    fields = [('cap', 'Cap'), ('covers', 'What it covers'), ('plans', 'Which plans'), ('effective', 'In effect'),
              ('law', 'Law'), ('emergency_supply', 'Emergency supply'), ('notes', 'Notes'),
              ('places_checked', 'Official sites checked'), ('unconfirmed', 'Not yet confirmed')]
    def card(it):
        lines = ''.join(f'<p><strong>{E(lbl)}:</strong> {E(str(it[k]))}</p>' for k, lbl in fields if it.get(k))
        badge = ('<span class="badge yes">✅ State cap</span>' if it.get('status') == 'cap'
                 else '<span class="badge no">❌ No state cap</span>')
        return (f'<article class="card" id="cap-{slug(it["state"])}"><h3>{E(it["state"])}</h3><p>{badge}</p>{lines}'
                f'{capsrcs(it.get("sources"))}<p class="src">Checked {E(it.get("checked", ""))}.</p></article>')
    have = [r for r in rows if r.get('status') == 'cap']
    none = [r for r in rows if r.get('status') != 'cap']
    jump = ' · '.join(f'<a href="#cap-{slug(r["state"])}">{E(r["state"])}</a>' for r in rows)
    out = f'<div role="navigation" aria-label="Jump to a state"><p class="src">Jump to: {jump}</p></div>'
    if d.get('notes'):
        out += f'<p>{E(d["notes"])}</p>'
    out += f'<h3>{len(have)} with a state cap</h3><div class="cards">' + ''.join(card(r) for r in have) + '</div>'
    out += f'<h3>{len(none)} with no state cap</h3><div class="cards">' + ''.join(card(r) for r in none) + '</div>'
    return out


def expand(body):
    reps = {
        '{{timeline}}': timeline,
        '{{records}}': records,
        '{{house2022}}': lambda: rollcall('house_2022_rollcall', 'House vote on the Affordable Insulin Now Act, March 31, 2022'),
        '{{senate2022}}': lambda: rollcall('senate_2022_vote314', 'Senate Vote 314 on a $35 insulin cap for private insurance, August 7, 2022'),
        '{{programs}}': lambda: cards(data('help_programs.json', {}).get('programs', []),
                                      ['name', ('run_by', 'Run by'), ('who_qualifies', 'Who qualifies'), ('cost', 'Cost'), ('how', 'How to get it')]),
        '{{statecaps}}': statecaps,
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


def shell(name, title, body, prefix=''):
    nav = ''.join(f'<li><a href="{prefix}{n}.html"' + (' aria-current="page"' if n == name else '') + f'>{E(t)}</a></li>' for n, t in NAV)
    sis = ''.join(f'<li><a href="{u}">{E(t)}</a>: {E(d)}</li>' for u, t, d in SISTERS)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · Ephraim's Law</title>
<meta name="description" content="Ephraim's Law: insulin and drug prices in America, who blocked the fixes, and how to get insulin now. Every fact sourced.">
<link rel="stylesheet" href="{prefix}style.css">{GC}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="{prefix}index.html"><span aria-hidden="true">⚖️</span> Ephraim's Law</a>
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
