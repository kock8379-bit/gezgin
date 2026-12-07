/* Gezgin – ziyaretçi yorumları (Giscus).
   Yorumlar bu deponun GitHub Discussions bölümünde saklanır; site statik kaldığı için
   ayrı bir sunucu ya da veritabanı gerekmez. Yorum yazmak için GitHub hesabıyla giriş
   gerekir: bu, spam'i büyük ölçüde keser. Silme/gizleme/kilitleme GitHub'daki tartışma
   sayfasından yapılır.

   Kurulum (bir kez): depoda Discussions açılır, giscus uygulaması kurulur ve
   aşağıdaki CATEGORY_ID doldurulur. CATEGORY_ID boşken yorum alanı hiç görünmez. */
(function(){
  const CFG={
    repo:'kock8379-bit/gezgin',
    repoId:'R_kgDOWJYsIg',
    category:'yorumlar',
    categoryId:'DIC_kwDOWJYsIs4DM3_x'
  };
  const ready=()=>!!(CFG.repo&&CFG.repoId&&CFG.categoryId);
  const TXT={
    tr:{h:'Yorumlar',btn:'💬 Yorumları gör / yorum yaz',note:'Yorum yazmak için GitHub hesabıyla giriş yapılır.'},
    en:{h:'Comments',btn:'💬 See comments / write one',note:'Sign in with GitHub to comment.'}
  };
  const L=lang=>{const T=window.I18N?.[lang];return TXT[lang]||(T?.cmH?{h:T.cmH,btn:T.cmBtn,note:T.cmNote}:TXT.en)};
  const nameTr=i=>String(Array.isArray(i.name)?i.name[0]:i.name||'').trim();
  // Aynı yer her açılışta aynı tartışmaya bağlansın: Türkçe ad + yaklaşık konum (~100 m)
  function placeTerm(i){
    const n=nameTr(i);if(!n||i.lat==null||i.lon==null)return'';
    return `${n} · ${(+i.lat).toFixed(3)},${(+i.lon).toFixed(3)}`;
  }
  function cityTerm(id,name){return `${name||id} (şehir rehberi)`}

  // Giscus'u verilen kutuya yükler. Her yüklemede kutu sıfırlanır.
  function load(box,term,lang){
    if(!box||!term||!ready())return;
    box.innerHTML='';
    const s=document.createElement('script');
    s.src='https://giscus.app/client.js';s.async=true;s.crossOrigin='anonymous';
    const a={repo:CFG.repo,'repo-id':CFG.repoId,category:CFG.category,'category-id':CFG.categoryId,
      mapping:'specific',term,strict:'1','reactions-enabled':'1','emit-metadata':'0',
      'input-position':'top',theme:'preferred_color_scheme',lang:(window.LANGS?.[lang]||[0,0,'en'])[2],loading:'lazy'};
    for(const k in a)s.setAttribute('data-'+k,a[k]);
    box.appendChild(s);
  }
  // Düğmeli alanın HTML'i: iframe ancak ziyaretçi isteyince yüklenir (hızlı açılış, gizlilik).
  function html(term,lang){
    if(!term||!ready())return'';
    const x=L(lang),e=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    return `<section class="gz-comments" data-term="${e(term)}" data-lang="${e(lang)}"><h4>${e(x.h)}</h4>`+
      `<button type="button" class="sec gz-c-btn">${e(x.btn)}</button><p class="gz-c-note">${e(x.note)}</p><div class="gz-c-box"></div></section>`;
  }
  document.addEventListener('click',e=>{
    const b=e.target.closest&&e.target.closest('.gz-c-btn');if(!b)return;
    const sec=b.closest('.gz-comments');b.remove();
    load(sec.querySelector('.gz-c-box'),sec.dataset.term,sec.dataset.lang);
  });
  window.Comments={ready,placeTerm,cityTerm,html,load,CFG};
})();
