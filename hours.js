/* Anadolu Rehberi – OSM opening_hours değerinden "şu an açık mı" hesabı.
   Yaygın biçimleri anlar (ör. "Tu-Su 09:00-17:00; Mo off", "Apr-Oct Mo-Su 08:00-19:00", "24/7").
   Anlamadığı bir şey görürse null döner; o zaman etiket gösterilmez, yanlış bilgi vermek yerine susar. */
(function(){
const WD=['Su','Mo','Tu','We','Th','Fr','Sa'];
const MO=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const MRX=MO.join('|'),DRX='Mo|Tu|We|Th|Fr|Sa|Su|PH|SH';
const tm=s=>{const m=/^(\d{1,2}):(\d{2})$/.exec(s);if(!m||+m[2]>59||+m[1]>48)return NaN;return +m[1]*60+ +m[2]};

function parseRule(src){
  let s=src.trim().replace(/"[^"]*"/g,'').trim();
  const r={months:null,days:null,spans:null,off:false};
  // ay seçici: "Apr-Oct", "Apr 15-Oct 31", "Nov-Mar,May"
  const mm=new RegExp(`^((?:${MRX})(?: \\d{1,2})?(?:-(?:${MRX})?(?: ?\\d{1,2})?)?(?:,(?:${MRX})(?: \\d{1,2})?(?:-(?:${MRX})?(?: ?\\d{1,2})?)?)*)(?::|\\s|$)`).exec(s);
  if(mm){r.months=[];for(const part of mm[1].split(',')){
      const p=new RegExp(`^(${MRX})(?: (\\d{1,2}))?(?:-(${MRX})?(?: ?(\\d{1,2}))?)?$`).exec(part);if(!p)return null;
      const a=MO.indexOf(p[1])+1,ad=p[2]?+p[2]:1,b=p[3]?MO.indexOf(p[3])+1:(p[4]?a:a),bd=p[4]?+p[4]:(p[3]||!p[2]?31:ad);
      r.months.push([a*100+ad,b*100+bd])}
    s=s.slice(mm[0].length).trim()}
  // gün seçici: "Mo-Fr", "Tu,Th", "PH"
  const dm=new RegExp(`^((?:${DRX})(?:-(?:${DRX}))?(?:,(?:${DRX})(?:-(?:${DRX}))?)*)(?::|\\s|$)`).exec(s);
  if(dm){const days=new Set();let real=false;
    for(const part of dm[1].split(',')){const [a,b]=part.split('-');
      if(a==='PH'||a==='SH'){if(b)return null;continue}
      if(b==='PH'||b==='SH')return null;
      real=true;const i=WD.indexOf(a),j=WD.indexOf(b??a);for(let k=i;;k=(k+1)%7){days.add(k);if(k===j)break}}
    if(!real)return {skip:true}; // yalnızca resmî tatil kuralı: tatil takvimini bilmiyoruz, atla
    r.days=days;s=s.slice(dm[0].length).trim()}
  if(!s||s==='open'){r.spans=[[0,1440]]}
  else if(/^(off|closed)$/.test(s)){r.off=true;r.spans=[]}
  else{r.spans=[];
    for(const part of s.split(/\s*,\s*/)){const p=part.split('-');if(p.length!==2)return null;
      const a=tm(p[0]),b0=tm(p[1]);if(isNaN(a)||isNaN(b0)||a>=1440)return null;
      const b=b0<=a?b0+1440:b0;r.spans.push([a,b])}}
  return r;
}

function parse(str){
  if(!str||typeof str!=='string')return null;
  const s=str.trim().replace(/[–—]/g,'-').replace(/\s+/g,' ').replace(/\|\|/g,';');
  if(/^24\/7$/.test(s))return {always:true};
  const rules=[];
  for(const part of s.split(/\s*;\s*/).filter(Boolean)){
    const subs=part.split(/(?<=\d|off|closed)\s*,\s*(?=[A-Z])/);
    for(let k=0;k<subs.length;k++){const r=parseRule(subs[k]);if(!r)return null;if(r.skip)continue;r.add=k>0;rules.push(r)}}
  return rules.length?{rules}:null;
}

const inMonths=(ms,md)=>ms.some(([a,b])=>a<=b?md>=a&&md<=b:md>=a||md<=b);
// o günün açık aralıkları (dakika; gece yarısını geçen aralıkların sonu 1440'tan büyük)
function spansOn(p,y,m,d){
  const dt=new Date(Date.UTC(y,m-1,d)),wd=dt.getUTCDay(),md=(dt.getUTCMonth()+1)*100+dt.getUTCDate();
  let out=[];
  for(const r of p.rules){
    if(r.months&&!inMonths(r.months,md))continue;
    if(r.days&&!r.days.has(wd))continue;
    out=r.add?out.concat(r.spans):r.spans.slice()}
  return out;
}
function partsIn(date,tz){
  try{const f=new Intl.DateTimeFormat('en-GB',{timeZone:tz,year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric',hourCycle:'h23'});
    const o={};for(const x of f.formatToParts(date))o[x.type]=+x.value;return {y:o.year,m:o.month,d:o.day,min:(o.hour%24)*60+o.minute}}
  catch{return {y:date.getFullYear(),m:date.getMonth()+1,d:date.getDate(),min:date.getHours()*60+date.getMinutes()}}
}
const hhmm=x=>{x=((x%1440)+1440)%1440;return `${String(Math.floor(x/60)).padStart(2,'0')}:${String(x%60).padStart(2,'0')}`};
const shift=(y,m,d,k)=>{const t=new Date(Date.UTC(y,m-1,d+k));return [t.getUTCFullYear(),t.getUTCMonth()+1,t.getUTCDate(),t.getUTCDay()]};

/* {open:true, closes:'17:00'|null} ya da {open:false, opens:'09:00', inDays:0|1|…, wd:0-6} ya da null */
function state(str,date=new Date(),tz){
  const p=parse(str);if(!p)return null;
  if(p.always)return {open:true,closes:null};
  const {y,m,d,min}=partsIn(date,tz);
  const today=spansOn(p,y,m,d),[py,pm,pd]=shift(y,m,d,-1);
  const cur=today.find(([a,b])=>min>=a&&min<b)||spansOn(p,py,pm,pd).filter(([,b])=>b>1440).map(([a,b])=>[a-1440,b-1440]).find(([a,b])=>min>=a&&min<b);
  if(cur){
    let end=cur[1];
    // bitişik aralıkları birleştir (ör. 00:00-24:00 ardından ertesi gün 00:00-…)
    if(end>=1440){const [ny,nm,nd]=shift(y,m,d,1),nx=spansOn(p,ny,nm,nd);if(nx.some(([a])=>a===end-1440)&&end-cur[0]>=1440)return {open:true,closes:null}}
    return {open:true,closes:end-cur[0]>=1440?null:hhmm(end)}}
  for(let k=0;k<8;k++){const [ny,nm,nd,wd]=shift(y,m,d,k);
    const st=spansOn(p,ny,nm,nd).map(([a])=>a).filter(a=>k>0||a>min).sort((a,b)=>a-b)[0];
    if(st!=null)return {open:false,opens:hhmm(st),inDays:k,wd}}
  return {open:false,opens:null};
}
window.OH={parse,state};
})();
