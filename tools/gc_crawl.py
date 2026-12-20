import re,json,os,sys,time,html,urllib.request
from concurrent.futures import ThreadPoolExecutor
OUT=sys.argv[1]
BASE="https://www.churchofjesuschrist.org"
UA={"User-Agent":"Mozilla/5.0 (study app citation index)"}
def get(u,tries=4):
  for i in range(tries):
    try:
      with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40) as r:return r.read().decode("utf-8","replace")
    except Exception as e:
      if getattr(e,"code",0)==404:return None
      time.sleep(2*(i+1))
  return None
data=json.load(open(OUT)) if os.path.exists(OUT) else {}
SKIP=re.compile(r"-session$|statistical-report|audit|sustaining-of-(the-)?church-officers|^the-sustaining-of|church-officers",re.I)
confs=[(y,m) for y in range(1996,2027) for m in ("04","10")]
def talk(path):
  if path in data and data[path].get("ok"):return
  s=get(BASE+path+"?lang=eng")
  if not s:return
  t=re.findall(r'<h1[^>]*>(.*?)</h1>',s,re.S);t=html.unescape(re.sub(r"<[^>]+>","",t[0])).strip() if t else ""
  a=re.findall(r'class="author-name"[^>]*>(.*?)</p>',s,re.S) or re.findall(r'id="author1"[^>]*>([^<]*)<',s);a=[re.sub(r"<[^>]+>","",x) for x in a];a=html.unescape(a[0]).replace("\xa0"," ").strip() if a else ""
  a=re.sub(r"^By\s+","",a)
  ro=re.findall(r'class="author-role"[^>]*>(.*?)</p>',s,re.S) or re.findall(r'id="author2"[^>]*>([^<]*)<',s);ro=[re.sub(r"<[^>]+>","",x) for x in ro];ro=html.unescape(ro[0]).replace("\xa0"," ").strip() if ro else ""
  refs=[html.unescape(h) for h in re.findall(r'href="(/study/scriptures/[^"]+)"',s)]
  data[path]={"t":t,"sp":a,"role":ro,"refs":refs,"ok":1}
for y,m in confs:
  key=f"/study/general-conference/{y}/{m}"
  if any(k.startswith(key+"/") for k in data) and y<2026:
    pass
  c=get(BASE+key+"?lang=eng")
  if not c:print("no conf",y,m,flush=True);continue
  L=sorted(set(re.findall(r'href="(/study/general-conference/%d/%s/[^"?#]+)'%(y,m),c)))
  L=[p for p in L if not SKIP.search(p.rsplit("/",1)[1])]
  with ThreadPoolExecutor(4) as ex:list(ex.map(talk,L))
  json.dump(data,open(OUT,"w"))
  print(y,m,len(L),len(data),flush=True)
print("done",len(data))
