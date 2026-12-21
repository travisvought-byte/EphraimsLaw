#!/usr/bin/env python3
import glob, os, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad=0
for f in glob.glob(os.path.join(ROOT,'*.html')):
    t=open(f).read()
    if 'goatcounter' not in t: print('no goatcounter',f); bad+=1
    if 'Heart of It All' in t: print('wrong Ohio name',f); bad+=1
    if '<img' in t and 'alt=' not in t: print('img without alt',f); bad+=1
    HTMLParser().feed(t)
print('ok' if not bad else f'{bad} problems'); sys.exit(1 if bad else 0)
