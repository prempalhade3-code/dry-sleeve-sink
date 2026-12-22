"""Fill the page template from site/results.json. Every number in the copy is computed here."""
import json,math,sys
R=json.load(open('site/results.json'));o,c=R['designs']['optimal'],R['designs']['classic'];s=R['summary'];mm=lambda v:f'{v*1000:.0f}'
cut=lambda k,a='sleeve':(1-s['optimal'][a]/s[k][a])*100
f=lambda v:f'{v:.0f}' if v>=10 else f'{v:.1f}'
