/* Gezgin "Eski Adıyla" katmanı: haritada şehirlerin tarihteki adlarını gösterir.
   Açılıp kapanır; seçim yalnızca bu cihazda hatırlanır. Veri elle derlendi (yaygın kabul gören adlar). */
(function(){
const TX={
tr:{btn:'📜 Eski adlar',on:'Eski adlar açık',today:'Bugün',was:'Eski adları',tip:'Haritada şehirlerin tarihteki adları gösteriliyor. Bir ada dokun.',
  e:{a:'Antik çağ',r:'Roma dönemi',b:'Bizans dönemi',o:'Osmanlı dönemi',m:'Orta Çağ',y:'Yakın dönem',k:'Sömürge dönemi',s:'Sovyet dönemi'}},
en:{btn:'📜 Old names',on:'Old names on',today:'Today',was:'Former names',tip:'Showing the historical names of cities. Tap a name.',
  e:{a:'Antiquity',r:'Roman era',b:'Byzantine era',o:'Ottoman era',m:'Middle Ages',y:'Modern era',k:'Colonial era',s:'Soviet era'}}};
/* [enlem, boylam, bugünkü ad TR, EN, [[eski ad, dönem], ...], önem 1-2, (haritada yazılacak adın sırası; yoksa sonuncusu)] */
const D=[
[41.008,28.978,'İstanbul','Istanbul',[['Byzantion','a'],['Konstantinopolis','b'],['Kostantiniyye','o']],1,1],
[38.419,27.129,'İzmir','Izmir',[['Smyrna','a']],1],
[39.933,32.860,'Ankara','Ankara',[['Ankyra','a'],['Ancyra','r'],['Engürü','o']],1,0],
[36.887,30.703,'Antalya','Antalya',[['Attaleia','a']],1],
[40.183,29.061,'Bursa','Bursa',[['Prusa','a']],1],
[40.429,29.721,'İznik','İznik',[['Nikaia','a']],2],
[40.766,29.917,'İzmit','İzmit',[['Nikomedia','a']],2],
[41.677,26.556,'Edirne','Edirne',[['Hadrianopolis','r']],1],
[41.002,39.717,'Trabzon','Trabzon',[['Trapezus','a']],1],
[41.287,36.330,'Samsun','Samsun',[['Amisos','a']],2],
[42.026,35.151,'Sinop','Sinop',[['Sinope','a']],2],
[38.722,35.487,'Kayseri','Kayseri',[['Mazaka','a'],['Kaisareia','r']],1],
[37.871,32.485,'Konya','Konya',[['Ikonion','a']],1],
[39.750,37.015,'Sivas','Sivas',[['Sebasteia','r']],2],
[40.653,35.833,'Amasya','Amasya',[['Amaseia','a']],2],
[38.355,38.309,'Malatya','Malatya',[['Melitene','a']],2],
[39.905,41.265,'Erzurum','Erzurum',[['Theodosiopolis','b']],2],
[37.910,40.240,'Diyarbakır','Diyarbakır',[['Amida','a']],1],
[37.159,38.796,'Şanlıurfa','Şanlıurfa',[['Edessa','a']],1],
[36.202,36.160,'Antakya','Antakya',[['Antiokheia','a']],1],
[36.917,34.893,'Tarsus','Tarsus',[['Tarsos','a']],2],
[39.420,29.983,'Kütahya','Kütahya',[['Kotyaion','a']],2],
[39.776,30.520,'Eskişehir','Eskişehir',[['Dorylaion','a']],2],
[38.757,30.538,'Afyonkarahisar','Afyonkarahisar',[['Akroinon','b']],2],
[37.035,27.430,'Bodrum','Bodrum',[['Halikarnassos','a']],2],
[39.121,27.180,'Bergama','Bergama',[['Pergamon','a']],2],
[40.410,26.670,'Gelibolu','Gelibolu',[['Kallipolis','a']],2],
[41.281,31.418,'Karadeniz Ereğli','Karadeniz Ereğli',[['Herakleia Pontike','a']],2],
[41.747,32.386,'Amasra','Amasra',[['Amastris','a']],2],
[40.913,38.390,'Giresun','Giresun',[['Kerasous','a']],2],
[40.984,37.879,'Ordu','Ordu',[['Kotyora','a']],2],
[41.074,28.247,'Silivri','Silivri',[['Selymbria','a']],2],
[36.544,31.999,'Alanya','Alanya',[['Korakesion','a'],['Alaiye','m']],2,0],
[36.622,29.116,'Fethiye','Fethiye',[['Telmessos','a'],['Meğri','o']],2,0],
[36.587,36.173,'İskenderun','İskenderun',[['Alexandretta','a']],2],
[37.066,37.383,'Gaziantep','Gaziantep',[['Ayıntap','o']],2],
[37.585,36.937,'Kahramanmaraş','Kahramanmaraş',[['Germanikeia','b'],['Maraş','o']],2,0],
[38.675,39.223,'Elazığ','Elazığ',[['Mamuretülaziz','o']],2],
[38.502,43.373,'Van','Van',[['Tuşpa','a']],2],
[38.625,34.714,'Nevşehir','Nevşehir',[['Muşkara','o']],2],
[48.857,2.352,'Paris','Paris',[['Lutetia','r']],1],
[51.507,-0.128,'Londra','London',[['Londinium','r']],1],
[48.208,16.373,'Viyana','Vienna',[['Vindobona','r']],1],
[47.497,19.040,'Budapeşte','Budapest',[['Aquincum','r']],1],
[44.787,20.457,'Belgrad','Belgrade',[['Singidunum','r']],1],
[42.698,23.322,'Sofya','Sofia',[['Serdica','r']],1],
[42.150,24.750,'Plovdiv','Plovdiv',[['Philippopolis','a'],['Filibe','o']],2,0],
[50.938,6.960,'Köln','Cologne',[['Colonia Agrippina','r']],1],
[49.993,8.247,'Mainz','Mainz',[['Mogontiacum','r']],2],
[49.750,6.637,'Trier','Trier',[['Augusta Treverorum','r']],2],
[50.733,7.100,'Bonn','Bonn',[['Bonna','r']],2],
[48.573,7.752,'Strazburg','Strasbourg',[['Argentoratum','r']],2],
[47.377,8.540,'Zürih','Zurich',[['Turicum','r']],2],
[53.960,-1.080,'York','York',[['Eboracum','r']],2],
[51.380,-2.360,'Bath','Bath',[['Aquae Sulis','r']],2],
[45.764,4.836,'Lyon','Lyon',[['Lugdunum','r']],1],
[43.296,5.370,'Marsilya','Marseille',[['Massalia','a']],1],
[43.710,7.262,'Nice','Nice',[['Nikaia','a']],2],
[44.838,-0.579,'Bordeaux','Bordeaux',[['Burdigala','r']],2],
[38.722,-9.139,'Lizbon','Lisbon',[['Olisipo','r']],1],
[41.385,2.173,'Barselona','Barcelona',[['Barcino','r']],1],
[41.649,-0.889,'Zaragoza','Zaragoza',[['Caesaraugusta','r']],2],
[37.389,-5.984,'Sevilla','Seville',[['Hispalis','r']],2],
[39.857,-4.024,'Toledo','Toledo',[['Toletum','r']],2],
[38.917,-6.344,'Mérida','Mérida',[['Emerita Augusta','r']],2],
[36.527,-6.289,'Cádiz','Cádiz',[['Gadir','a'],['Gades','r']],2,0],
[40.852,14.268,'Napoli','Naples',[['Neapolis','a']],1],
[45.464,9.190,'Milano','Milan',[['Mediolanum','r']],1],
[45.070,7.686,'Torino','Turin',[['Augusta Taurinorum','r']],2],
[46.051,14.506,'Ljubljana','Ljubljana',[['Emona','r']],2],
[42.650,18.094,'Dubrovnik','Dubrovnik',[['Ragusa','m']],2],
[41.323,19.441,'Dıraç','Durrës',[['Dyrrhachium','r']],2],
[41.117,20.802,'Ohri','Ohrid',[['Lychnidos','a']],2],
[44.173,28.638,'Köstence','Constanța',[['Tomis','a']],2],
[43.214,27.915,'Varna','Varna',[['Odessos','a']],2],
[42.659,27.736,'Nesebır','Nesebar',[['Mesembria','a']],2],
[45.357,36.468,'Kerç','Kerch',[['Pantikapaion','a']],2],
[54.352,18.646,'Gdańsk','Gdańsk',[['Danzig','y']],2],
[54.710,20.511,'Kaliningrad','Kaliningrad',[['Königsberg','y']],1],
[48.149,17.107,'Bratislava','Bratislava',[['Pressburg','y'],['Pozsony','y']],2,0],
[59.939,30.316,'St. Petersburg','St Petersburg',[['Petrograd','y'],['Leningrad','s']],1],
[48.708,44.513,'Volgograd','Volgograd',[['Tsaritsyn','y'],['Stalingrad','s']],1],
[56.327,44.006,'Nijniy Novgorod','Nizhny Novgorod',[['Gorky','s']],2],
[56.838,60.597,'Yekaterinburg','Yekaterinburg',[['Sverdlovsk','s']],2],
[43.238,76.889,'Almatı','Almaty',[['Verny','y'],['Alma-Ata','s']],2],
[59.913,10.752,'Oslo','Oslo',[['Christiania','y']],1],
[31.951,35.931,'Amman','Amman',[['Philadelphia','r']],2],
[33.894,35.502,'Beyrut','Beirut',[['Berytus','r']],2],
[32.887,13.191,'Trablus','Tripoli',[['Oea','r']],2],
[35.767,-5.800,'Tanca','Tangier',[['Tingis','r']],2],
[40.713,-74.006,'New York','New York',[['Nieuw Amsterdam','k']],1],
[19.433,-99.133,'Meksiko','Mexico City',[['Tenochtitlan','m']],1],
[35.676,139.650,'Tokyo','Tokyo',[['Edo','m']],1],
[35.012,135.768,'Kyoto','Kyoto',[['Heian-kyō','m']],2],
[37.566,126.978,'Seul','Seoul',[['Hanseong','m']],2],
[39.904,116.407,'Pekin','Beijing',[['Khanbaliq','m']],1],
[19.076,72.878,'Mumbai','Mumbai',[['Bombay','k']],1],
[13.083,80.271,'Chennai','Chennai',[['Madras','k']],2],
[22.573,88.364,'Kalküta','Kolkata',[['Calcutta','k']],2],
[12.972,77.595,'Bengaluru','Bengaluru',[['Bangalore','k']],2],
[16.840,96.173,'Yangon','Yangon',[['Rangoon','k']],2],
[10.823,106.630,'Ho Chi Minh','Ho Chi Minh City',[['Saigon','y']],1],
[-6.208,106.846,'Cakarta','Jakarta',[['Batavia','k']],1],
[-17.829,31.052,'Harare','Harare',[['Salisbury','k']],2],
[-4.441,15.266,'Kinşasa','Kinshasa',[['Léopoldville','k']],2]];
const KEY='gz-eskiad';
let Z,map,T,grp=null,btn,on=false;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function css(){const s=document.createElement('style');s.textContent=`
.eaBtn{position:absolute;z-index:500;top:12px;right:12px;min-height:38px;padding:0 14px;border-radius:19px;border:0;font-weight:700;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.25);background:var(--card);color:var(--ink)}
.eaBtn[aria-pressed=true]{background:#7a2e1d;color:#fbeee0}
.ea{transform:translate(-50%,-50%);white-space:nowrap;text-align:center;pointer-events:auto;cursor:pointer}
.ea b{display:block;font:italic 700 15px/1.1 Georgia,'Times New Roman',serif;color:#6b2a14;text-shadow:0 0 3px #fff8ee,0 0 3px #fff8ee,0 0 6px #fff8ee}
.ea s{display:block;text-decoration:none;font:600 10px/1.2 system-ui,sans-serif;color:#5b4a3f;text-shadow:0 0 3px #fff,0 0 3px #fff}
.ea.k2 b{font-size:13px}
.eaPop{font:14px/1.45 system-ui,sans-serif;min-width:170px}.eaPop h4{margin:0 0 4px;font:700 16px system-ui,sans-serif}
.eaPop li{margin:2px 0}.eaPop i{font-family:Georgia,serif;font-weight:700;color:#6b2a14}.eaPop small{color:#7a6a5f}`;document.head.appendChild(s)}
function build(){
  grp=L.layerGroup();
  for(const [la,lo,tr,en,ns,k,ix] of D){
    const today=Z.lang()==='tr'?tr:en,top=ns[ix??ns.length-1][0];
    const m=L.marker([la,lo],{icon:L.divIcon({className:'',html:`<div class="ea k${k}"><b>${esc(top)}</b><s>${esc(T.today)}: ${esc(today)}</s></div>`,iconSize:[0,0]}),zIndexOffset:-500,keyboard:true,title:`${top} → ${today}`});
    m._k=k;
    m.bindPopup(`<div class="eaPop"><h4>${esc(today)}</h4><small>${esc(T.was)}</small><ul style="margin:4px 0 0;padding-left:18px">${ns.map(([n,e])=>`<li><i>${esc(n)}</i> <small>· ${esc(T.e[e]||'')}</small></li>`).join('')}</ul></div>`);
    grp.addLayer(m)}
  return grp}
function seviye(){if(!grp)return;const z=map.getZoom();grp.eachLayer(m=>{const el=m.getElement?.();if(el)el.style.display=(m._k===1?z>=5:z>=7)?'':'none'})}
function set(v,kaydet){on=v;btn.setAttribute('aria-pressed',v);btn.textContent=T.btn;
  if(v){(grp||build()).addTo(map);seviye();if(kaydet)Z.toast?.(T.tip)}else if(grp)grp.remove();
  if(kaydet)try{localStorage.setItem(KEY,v?'1':'0')}catch(e){}}
function start(){Z=window.GZ;map=Z?.map;if(!map||!window.L)return;T=TX[Z.lang()==='tr'?'tr':'en'];css();
  const w=document.querySelector('.mapwrap');if(!w)return;
  btn=document.createElement('button');btn.type='button';btn.className='eaBtn';btn.setAttribute('aria-pressed','false');btn.textContent=T.btn;
  btn.onclick=()=>set(!on,true);w.appendChild(btn);map.on('zoomend',seviye);
  let k='0';try{k=localStorage.getItem(KEY)||'0'}catch(e){}if(k==='1')set(true,false)}
if(window.GZ)start();else window.addEventListener('gz-ready',start,{once:true});
})();
