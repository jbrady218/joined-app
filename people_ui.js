// ---------- People of the Doctrine and Covenants ----------
// A page listing everyone named in the D&C (data in dc_lives*.js), and a "Life" tab on each person's card:
// where they appear in the D&C, what they did, where they are buried, and family who served in Church leadership.
const PG_GROUPS=[["smith","The Smith family"],["witness","Witnesses and first members"],["presidency","First Presidency and Apostles"],["zion","Building Zion in Missouri"],["mission","Missionaries of 1831–32"],["kirtland","Kirtland"],["nauvoo","Nauvoo"],["west","The trek west"]];
let PG={q:"",g:"all"};
const DC_SEC_CACHE={};
// Sections of the D&C where a person's card links, each with the first verse that names them
function dcSecsFor(k){if(DC_SEC_CACHE[k])return DC_SEC_CACHE[k];if(!TEXTS.dc)return [];const V=TEXTS.dc[Object.keys(TEXTS.dc)[0]],o=[];
  BOOKS.dc.chs.forEach(c=>{const vs=V[c];if(!vs)return;for(let i=0;i<vs.length;i++){if(termsAt("dc",c,i+1,vs[i]).includes(k)){o.push([c,i+1]);break;}}});
  return DC_SEC_CACHE[k]=o;}
function lifeHTML(k){const L=LIVES[k];if(!L)return "";const sec=(h,b)=>b?`<div class="sec"><h3>${esc(h)}</h3>${b}</div>`:"";const ps=a=>(a||[]).map(p=>`<p>${esc(p)}</p>`).join("");
  const facts=[["Born",L.born],["Died",L.died],["Buried",L.buried]].filter(x=>x[1]);
  const secs=dcSecsFor(k);
  const fam=(L.family||[]).map(([n,rel,call,key])=>{const inner=`<strong>${esc(n)}</strong><span>${esc(rel)}${call?" · "+esc(call):""}</span>`;
    return key&&TERMS[key]?`<button class="lf-fam lf-go" data-lifeterm="${key}">${inner}</button>`:`<div class="lf-fam">${inner}</div>`;}).join("");
  return (L.role?`<div class="sec"><p class="lf-role">${esc(L.role)}</p></div>`:"")
   +(facts.length?`<div class="sec"><dl class="lf-facts">${facts.map(([a,b])=>`<dt>${a}</dt><dd>${esc(b)}</dd>`).join("")}</dl></div>`:"")
   +(secs.length?sec("In the Doctrine and Covenants",`<div class="row">${secs.map(([c,v])=>`<button class="chip" data-goto='{"type":"verse","ref":"dc.${c}:${v}"}'>D&amp;C ${c}:${v}</button>`).join("")}</div>`):"")
   +sec("What "+(L.she?"she":"he")+" did",ps(L.did))+sec("Later life",ps(L.later))
   +sec("Family in Church leadership",fam?`<div class="lf-fams">${fam}</div>`:`<p class="muted">No descendants are recorded in our sources as serving in general Church leadership.</p>`)
   +(L.note?sec("Good to know",`<p>${esc(L.note)}</p>`):"")
   +((L.src||[]).length?sec("Sources",`<div class="links">${L.src.map(([a,u])=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(a)} ↗</a>`).join("")}</div>`):"");}
function pgRows(){const q=PG.q.trim().toLowerCase();
  return Object.entries(LIVES).filter(([k,L])=>TERMS[k]&&(PG.g==="all"||L.group===PG.g))
   .filter(([k,L])=>!q||[TERMS[k].name,L.role,L.buried,L.born,L.died,...(L.family||[]).map(f=>f[0])].some(f=>(f||"").toLowerCase().includes(q)));}
function pgCard([k,L]){const t=TERMS[k],nf=(L.family||[]).length;
  return `<button class="wd-card pg-card" data-lifego="${k}"><span class="wd-top"><strong>${esc(t.name)}</strong>${nf?`<span class="wd-diff pg-fam" title="Family who served in Church leadership">family in leadership</span>`:""}</span>
   ${L.role?`<span class="wd-def">${esc(L.role)}</span>`:""}
   ${L.buried?`<span class="wd-in">Buried: ${esc(L.buried.split(/(?<=\.)\s/)[0])}</span>`:""}</button>`;}
function pgList(){const rows=pgRows();if(!rows.length)return `<p class="sknote">Nothing matches. Try another name or clear the filter.</p>`;
  if(PG.g!=="all"||PG.q.trim())return `<p class="wd-count muted">${rows.length} ${rows.length===1?"person":"people"}</p>`+rows.map(pgCard).join("");
  return PG_GROUPS.map(([g,n])=>{const r=rows.filter(([k,L])=>L.group===g);return r.length?`<section class="dcg"><div class="dcg-h"><h3>${esc(n)}</h3><span class="dcg-y">${r.length}</span></div><div class="wd-list">${r.map(pgCard).join("")}</div></section>`:"";}).join("");}
function renderPeople(){const ch=(v,l)=>`<button class="scr-tab" data-pgroup="${v}" aria-selected="${PG.g===v}">${l}</button>`;
  $("#reader").innerHTML=`<div class="home4 wdh"><a class="back" href="#vol-dc">← Doctrine and Covenants</a><h1 class="h4-h study-h">People of the Doctrine and Covenants</h1>
  <p class="hlede">Everyone the revelations name: what they did, where they are buried, and family who later served in Church leadership. Tap a person to see their life and every section that names them.</p>
  <div class="search wd-search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><input id="pq" type="search" value="${esc(PG.q)}" placeholder="Search a name, a place or a family member" autocomplete="off" aria-label="Search people"></div>
  <div class="scr-tabs wd-langs pg-groups" role="tablist" aria-label="Group">${ch("all","All")}${PG_GROUPS.filter(([g])=>Object.values(LIVES).some(L=>L.group===g)).map(([g,n])=>ch(g,n)).join("")}</div>
  <div id="plist" class="wd-list">${pgList()}</div></div>`;}
// Open a person's card on the Life tab, in the D&C section where they first appear
async function goLife(k){TAB.term="Life";await ensureText("dc");const s=dcSecsFor(k)[0];
  if(!s){goTerm(k);return;}const h=hashFor("dc",s[0]),go=()=>setTimeout(()=>{if(view==="read"){TAB.term="Life";open({type:"term",key:k});}},40);
  if(location.hash===h)go();else{const once=()=>{window.removeEventListener("hashchange",once);go();};window.addEventListener("hashchange",once);location.hash=h;}}
document.addEventListener("click",e=>{
  const g=e.target.closest("[data-pgroup]");if(g){PG.g=g.dataset.pgroup;renderPeople();return;}
  const lg=e.target.closest("[data-lifego]");if(lg){goLife(lg.dataset.lifego);return;}
  const lt=e.target.closest("[data-lifeterm]");if(lt){TAB.term="Life";open({type:"term",key:lt.dataset.lifeterm});return;}});
document.addEventListener("input",e=>{if(e.target.id==="pq"){PG.q=e.target.value;$("#plist").innerHTML=pgList();}});
