# Builds talks_gc.js from tools/gc_talks.json (crawled General Conference talks, 1996 to today).
# Every ref comes from a scripture link in the talk itself (its footnotes), so each one is a verified citation.
# Usage: python3 tools/gc_export.py nt   (volumes to include: nt, ot, bofm, dc, pgp)
import json,re,sys,urllib.parse
VOLS=set(sys.argv[1:] or ["nt"])
BK={"nt":{"matt":"mat","mark":"mark","luke":"luke","john":"john","acts":"acts","rom":"rom","1-cor":"1cor","2-cor":"2cor","gal":"gal","eph":"eph","philip":"phil","col":"col","1-thes":"1thes","2-thes":"2thes","1-tim":"1tim","2-tim":"2tim","titus":"titus","philem":"phlm","heb":"heb","james":"jas","1-pet":"1pet","2-pet":"2pet","1-jn":"1jn","2-jn":"2jn","3-jn":"3jn","jude":"jude","rev":"rev"}}
SKIPT=re.compile(r"home teaching|visiting teaching|sustaining of|statistical report|audit",re.I)
def role(r):
  r=re.sub(r"\s+"," ",r).strip()
  r=re.sub(r"^Of the ","",r);r=re.sub(r"^Of ","",r)
  r=r.replace("Quorum of the Twelve Apostles","Quorum of the Twelve").replace("President of The Church of Jesus Christ of Latter-day Saints","President of the Church")
  return r[:1].upper()+r[1:] if r else ""
def refs(hs):
  out=[]
  for h in hs:
    m=re.match(r"/study/scriptures/(\w[\w-]*)/([\w-]+)/(\d+)(?:\?([^#]*))?",h)
    if not m:continue
    vol,b,c,q=m.groups()
    if vol not in VOLS or b not in BK.get(vol,{}):continue
    k=BK[vol][b];ids=urllib.parse.parse_qs(q or "").get("id",[""])[0]
    got=False
    for part in ids.split(","):
      mm=re.fullmatch(r"p(\d+)(?:-p(\d+))?",part.strip())
      if mm:
        a=int(mm.group(1));z=int(mm.group(2) or a)
        out.append(f"{k}.{c}:{a}"+(f"-{z}" if z>a else ""));got=True
    if not got:out.append(f"{k}.{c}")
  seen=[];[seen.append(r) for r in out if r not in seen]
  return seen
d=json.load(open("tools/gc_talks.json"))
rows=[]
for p,t in d.items():
  m=re.match(r"/study/general-conference/(\d{4})/(\d\d)/(.+)$",p)
  if not m or not t.get("t") or SKIPT.search(t["t"]):continue
  R=refs(t["refs"])
  if not R:continue
  rows.append([f"{m.group(1)}/{m.group(2)}/{m.group(3)}",t["t"],t["sp"],role(t["role"]),R])
rows.sort(key=lambda r:r[0],reverse=True)
js="// General Conference talks 1996 to today and the scriptures each one cites in its footnotes. Built by tools/gc_export.py; do not edit by hand.\nconst GC_TALKS="+json.dumps(rows,ensure_ascii=False,separators=(",",":"))+";\n"
open("talks_gc.js","w").write(js)
print(len(rows),"talks,",sum(len(r[4]) for r in rows),"refs,",len(js)//1024,"KB")
