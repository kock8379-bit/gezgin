/* Gezgin – telefon uygulamasına özel eklentiler (yalnızca iOS/Android uygulamasında yüklenir).
   Web sitesinde bu dosya hiç yüklenmez. Capacitor eklentilerine window.Capacitor.Plugins üzerinden erişilir.
   - Günün hazinesi: her sabah 10:00'da yerel bildirimle bir tarihi yer önerir (isteğe bağlı)
   - Yol tarifi iOS'ta Apple Haritalar'da açılır
   - Listeye ekleme ve "gezdim" işaretinde hafif titreşim
   - Uygulama açılışında açılış ekranını gizler */
(function(){
  const C=window.Capacitor;if(!C||!C.isNativePlatform||!C.isNativePlatform())return;
  const P=C.Plugins||{},IOS=C.getPlatform()==='ios';
  const store={get:(k,d)=>{try{return localStorage.getItem(k)??d}catch{return d}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch{}}};
  const G=()=>window.Gezgin;
  const NKEY='gz-daily',DAYS=30,HOUR=10;
  document.documentElement.classList.add('native',IOS?'ios':'android');

  /* ---- Konum: telefonun kendi konum servisiyle (iOS Core Location) ----
     Web görünümünün konum sorusunun yerine uygulamanın kendi izin penceresi çıkar. */
  if(P.Geolocation){
    const geo={
      getCurrentPosition(ok,err,o){(async()=>{
        try{
          let s=await P.Geolocation.checkPermissions();
          if(s.location!=='granted'&&s.coarseLocation!=='granted')s=await P.Geolocation.requestPermissions({permissions:['location']});
          if(s.location!=='granted'&&s.coarseLocation!=='granted')throw{code:1};
          const p=await P.Geolocation.getCurrentPosition({enableHighAccuracy:!!o?.enableHighAccuracy,timeout:o?.timeout||15000,maximumAge:o?.maximumAge||0});
          ok({coords:p.coords,timestamp:p.timestamp});
        }catch(e){err&&err({code:e?.code===1||/denied|permission/i.test(e?.message||'')?1:2,message:String(e?.message||e)})}
      })()},
      watchPosition(){return 0},clearWatch(){}
    };
    try{Object.defineProperty(navigator,'geolocation',{value:geo,configurable:true})}catch{}
  }

  /* ---- Günün hazinesi: önümüzdeki 30 gün için her güne farklı bir yer planlanır ---- */
  async function schedule(){
    const LN=P.LocalNotifications,g=G();if(!LN||!g)return;
    const pend=await LN.getPending().catch(()=>({notifications:[]}));
    if(pend.notifications?.length)await LN.cancel({notifications:pend.notifications.map(n=>({id:n.id}))});
    if(store.get(NKEY,'0')!=='1')return;
    const list=g.showcase();if(!list.length)return;
    const start=Math.floor(Date.now()/864e5),out=[];
    for(let d=0;d<DAYS;d++){
      const at=new Date();at.setDate(at.getDate()+d);at.setHours(HOUR,0,0,0);if(at<=new Date())continue;
      const p=list[(start+d)%list.length];
      out.push({id:1000+d,title:g.t('nfTitle'),body:g.t('nfBody',p.name),schedule:{at,allowWhileIdle:true},extra:{place:p.id}});
    }
    if(out.length)await LN.schedule({notifications:out});
  }
  async function setDaily(on){
    const LN=P.LocalNotifications,g=G();if(!LN)return false;
    if(on){
      let perm=await LN.checkPermissions().catch(()=>({display:'denied'}));
      if(perm.display!=='granted')perm=await LN.requestPermissions().catch(()=>({display:'denied'}));
      if(perm.display!=='granted'){g?.toast(g.t('nfDenied'));return false}
    }
    store.set(NKEY,on?'1':'0');await schedule().catch(()=>{});
    g?.toast(g.t(on?'nfOn':'nfOff'));return true;
  }
  if(P.LocalNotifications){
    P.LocalNotifications.addListener('localNotificationActionPerformed',a=>{
      const id=a?.notification?.extra?.place;if(id)setTimeout(()=>G()?.open(id),300)});
  }

  /* ---- Ayarlar paneline "Günün hazinesi" anahtarı ---- */
  function settings(box){
    if(!box||!P.LocalNotifications||box.querySelector('#gzDaily'))return;const g=G();
    const row=document.createElement('label');row.className='nrow';
    row.innerHTML=`<input type="checkbox" id="gzDaily" role="switch"${store.get(NKEY,'0')==='1'?' checked':''}><span></span>`;
    row.querySelector('span').textContent=g.t('nfToggle');
    const ref=box.querySelector('.meta');box.insertBefore(row,ref||null);
    row.querySelector('input').addEventListener('change',async e=>{const ok=await setDaily(e.target.checked);if(!ok)e.target.checked=false});
  }

  /* ---- Yol tarifi: iOS'ta tek hedefli tarifleri Apple Haritalar'da aç ---- */
  document.addEventListener('click',e=>{
    const a=e.target.closest('a[href^="https://www.google.com/maps/dir/"]');if(!a)return;
    const u=new URL(a.href),dst=u.searchParams.get('destination');
    if(IOS&&dst&&!u.searchParams.get('waypoints')){
      e.preventDefault();const mode=u.searchParams.get('travelmode')==='walking'?'w':'d';
      const url=`maps://?daddr=${encodeURIComponent(dst)}&dirflg=${mode}`;
      (P.AppLauncher?P.AppLauncher.openUrl({url}):Promise.reject()).catch(()=>{location.href=`https://maps.apple.com/?daddr=${encodeURIComponent(dst)}&dirflg=${mode}`});
    }
  },true);

  /* ---- Hafif titreşim ---- */
  document.addEventListener('click',e=>{
    if(e.target.closest('[data-fav],[data-vis],#routeBtn,[data-lang]'))P.Haptics?.impact({style:'LIGHT'}).catch(()=>{});
  },true);

  /* ---- Dil değişince bildirim metinlerini yeni dilde yeniden planla ---- */
  let lastLang=null;
  const watchLang=()=>{const l=G()?.lang();if(l&&l!==lastLang){const first=lastLang===null;lastLang=l;if(!first)schedule().catch(()=>{})}};
  setInterval(watchLang,3000);

  /* ---- Yan stil ---- */
  const st=document.createElement('style');
  st.textContent='.nrow{display:flex;align-items:center;gap:12px;margin:14px 0;font-weight:600;cursor:pointer}.nrow input{width:22px;height:22px;accent-color:var(--brand,#7a2e1d);flex:none}'+
    'html.native .install-hint{display:none!important}';
  document.head.appendChild(st);

  window.GezginNative={
    settings,
    ready(){watchLang();schedule().catch(()=>{});P.SplashScreen?.hide().catch(()=>{});
      P.App?.addListener('appStateChange',s=>{if(s.isActive)schedule().catch(()=>{})})}
  };
})();
