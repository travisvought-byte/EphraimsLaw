#!/usr/bin/env python3
"""Build data/records.json: every member of Congress on the blocking side of an insulin/drug-access action,
with their actions (sourced) and official contact info from unitedstates/congress-legislators."""
import json, os, re, sys, yaml
import xml.etree.ElementTree as ET
R='/home/claude/ephraimslaw-research'
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cur=yaml.safe_load(open('/tmp/leg-current.yaml')); hist=yaml.safe_load(open('/tmp/leg-hist.yaml'))
by_bio={}; by_lis={}
for p,current in [(x,False) for x in hist]+[(x,True) for x in cur]:
    i=p['id']; t=p['terms'][-1]
    rec={'bioguide':i['bioguide'],'name':p['name'].get('official_full') or f"{p['name']['first']} {p['name']['last']}",
         'party':t.get('party',''),'state':t.get('state',''),'chamber':'Senate' if t['type']=='sen' else 'House',
         'district':t.get('district'),'in_office':current,
         'phone':t.get('phone','') if current else '','contact_form':t.get('contact_form','') if current else '',
         'url':t.get('url','') if current else '','office':t.get('address','') if current else ''}
    by_bio[i['bioguide']]=rec
    if i.get('lis'): by_lis[i['lis']]=rec
actions=[]
# House 2022 roll 102
x=ET.parse(f'{R}/raw/roll102.xml').getroot()
actions.append({'id':'house-2022-affordable-insulin-now','date':'2022-03-31','chamber':'House',
 'what':'Voted no on the Affordable Insulin Now Act (H.R. 6833), which capped what insured patients pay for insulin at $35 a month. It passed the House 232-193.',
 'sources':[{'label':'House Clerk roll call 102 (2022)','url':'https://clerk.house.gov/Votes/2022102'},{'label':'Congress.gov H.R. 6833','url':'https://www.congress.gov/bill/117th-congress/house-bill/6833'}],
 'members':[rv.find('legislator').get('name-id') for rv in x.iter('recorded-vote') if rv.find('vote').text=='Nay']})
# Senate 2022 vote 314
s=ET.parse(f'{R}/raw/s314.xml').getroot()
actions.append({'id':'senate-2022-vote-314','date':'2022-08-07','chamber':'Senate',
 'what':'Voted no on keeping a $35 monthly insulin cap for people with private insurance in the Inflation Reduction Act (Senate Vote 314). It needed 60 votes and got 57.',
 'sources':[{'label':'Senate roll call vote 314, 117th Congress','url':'https://www.senate.gov/legislative/LIS/roll_call_votes/vote1172/vote_117_2_00314.htm'}],
 'members':['LIS:'+m.find('lis_member_id').text for m in s.iter('member') if m.find('vote_cast').text=='Nay']})
# Paul objection 2026
actions.append({'id':'senate-2026-insulin-act-objection','date':'2026-12-18','chamber':'Senate',
 'what':'Objected to passing the bipartisan INSULIN Act by unanimous consent, which stopped it. The bill would have capped insulin at $35 a month for people with private insurance and started a pilot program for the uninsured. He said it "misdiagnoses the root causes of high prices with more unnecessary intervention."',
 'sources':[{'label':'The Hill via AOL, Dec. 18, 2026','url':'https://www.aol.com/articles/rand-paul-blocks-bipartisan-effort-230055000.html'},{'label':'Nacionale News','url':'https://www.nacionale.com/en/articles/what-bill-did-rand-paul-block-35-insulin-cap-private-insurance-insulin-act'}],
 'members':['P000603']})
# extra actions from research
if os.path.exists(f'{R}/actions.json'):
    TEXT={
     'senate-2022-kennedy-discount-insulin':'Voted no on the Kennedy amendment to the Inflation Reduction Act, which would have offered discounted insulin to low- and middle-income Americans. It was rejected 50-50.',
     'senate-2025-sanders-half-price-drugs':'Voted no on an amendment to cut the price of prescription drugs under Medicare in half. It was rejected 47-53.',
     'senate-2026-sanders-most-favored-nation':'Voted no on waiving budget rules for an amendment to cut U.S. prescription drug prices by matching what other rich countries pay ("most favored nation" pricing). It failed 49-49; it needed 60.'}
    for a in json.load(open(f'{R}/actions.json')).get('actions',[]):
        if a['id'] not in TEXT: continue
        ids=[m.get('bioguide') for m in a.get('members',[]) if m.get('bioguide')]
        srcs=[s for s in a.get('sources',[]) if str(s.get('url','')).startswith('http')]
        if ids and srcs:
            actions.append({'id':a['id'],'date':a['date'],'chamber':a.get('chamber','Senate'),'what':TEXT[a['id']],'sources':srcs,'members':ids})
people={}
missing=[]
for a in actions:
    for mid in a['members']:
        rec=by_lis.get(mid[4:]) if mid.startswith('LIS:') else by_bio.get(mid)
        if not rec: missing.append((a['id'],mid)); continue
        p=people.setdefault(rec['bioguide'],dict(rec,actions=[]))
        p['actions'].append({k:a[k] for k in ('id','date','chamber','what','sources')})
for p in people.values(): p['actions'].sort(key=lambda a:a['date'],reverse=True)
out=sorted(people.values(),key=lambda p:(p['state'],p['name']))
json.dump({'built':'2026-12-21','actions':[{k:a[k] for k in ('id','date','chamber','what','sources')} for a in actions],'people':out},open(os.path.join(ROOT,'data','records.json'),'w'),ensure_ascii=False,indent=1)
print(len(out),'people;',sum(p['in_office'] for p in out),'in office; missing',missing[:5],len(missing))
