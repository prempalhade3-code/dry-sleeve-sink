"""Fill the page template from site/results.json. Every number in the copy is computed here."""
import json,math,sys
R=json.load(open('site/results.json'));o,c=R['designs']['optimal'],R['designs']['classic'];s=R['summary'];mm=lambda v:f'{v*1000:.0f}'
cut=lambda k,a='sleeve':(1-s['optimal'][a]/s[k][a])*100
f=lambda v:f'{v:.0f}' if v>=10 else f'{v:.1f}'
U=lambda d:1e-4/(math.pi*d**2/4);back=lambda a:min(R['split']['theory'],key=lambda q:abs(q[0]-a))[1]*100
sph={q[0]:q for q in R['split']['sph']};ab={q[0]:q[1] for q in R['ablate']}
T=json.load(open('results/text.json')) if len(sys.argv)<2 else {}
row=lambda n,a,b,w:f'<tr><td>{n}</td><td>{a}</td><td>{b}</td><td>{w}</td></tr>'
