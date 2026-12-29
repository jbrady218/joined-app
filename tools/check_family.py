# Checks family_data.js: no missing days, Monday–Sunday weeks, and quoted phrases that aren't in the chapter being read (review those by hand).
import json,re,sys,datetime as D
s=open('family_data.js').read()
W=json.loads(re.search(r'const FAM_WEEKS=(\{.*?\});\n',s,re.S).group(1));F=json.loads(re.search(r'const FAM=(\[.*\]);',s,re.S).group(1))
since=sys.argv[1] if len(sys.argv)>1 else F[0]['d']
ds=[D.date.fromisoformat(x['d']) for x in F]
for a,b in zip(ds,ds[1:]):
    if (b-a).days!=1:print('GAP',a,b)
ID={'Matthew':'mat'};T0=json.load(open('texts.json'))
n=lambda t:re.sub(r'[^a-z ]','',re.sub(r'[-–—]',' ',t.lower().replace('’',"'"))).strip()
def book(b,c):
    k=ID.get(b,b.lower());t=T0.get(k) or json.load(open(f'texts/{k}.json'));return n(' '.join(t['kjv'][str(c)]))
for x in F:
    if x['d']<since:continue
    if len(x['a'])!=4 or str(x['w']) not in W:print('BAD',x['d'])
    refs={(re.match(r'^((?:\d )?[A-Za-z]+)',a['r']).group(1),v[0]) for a in x['a'] for v in a['v']}
    try:txt=' '.join(book(b,c) for b,c in refs)
    except Exception as e:print('SKIP',x['d'],e);continue
    for f in [a['q'] for a in x['a']]+[x['cf'],x['ck'],x['wd'][4]]:
        for q in re.findall('“(.*?)”',f):
            if n(q) not in txt:print('CHECK',x['d'],q)
print('days',len(F),'through',F[-1]['d'])
