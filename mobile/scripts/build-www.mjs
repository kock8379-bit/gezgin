// Web sitesinin dosyalarını uygulamanın içine gömmek için mobile/www klasörüne kopyalar.
// Uygulama böylece rehberleri ve yer bilgilerini internet olmadan da açabilir.
// native.js (uygulamaya özel eklentiler) app.js'ten hemen önce eklenir.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),SITE=path.resolve(HERE,'../..'),OUT=path.resolve(HERE,'../www');
const FILES=['index.html','app.js','data.js','extra.js','i18n.js','hours.js','covers.js','comments.js','manifest.json',
  'icon.svg','icon-192.png','icon-512.png','gizlilik.html','events.json','world.js'];
fs.rmSync(OUT,{recursive:true,force:true});fs.mkdirSync(OUT,{recursive:true});
for(const f of FILES)fs.copyFileSync(path.join(SITE,f),path.join(OUT,f));
fs.cpSync(path.join(SITE,'i18n'),path.join(OUT,'i18n'),{recursive:true});
if(fs.existsSync(path.join(SITE,'world')))fs.cpSync(path.join(SITE,'world'),path.join(OUT,'world'),{recursive:true});
fs.copyFileSync(path.join(HERE,'../native.js'),path.join(OUT,'native.js'));
let html=fs.readFileSync(path.join(OUT,'index.html'),'utf8');
const m=html.match(/<script defer src="app\.js\?v=(\d+)"><\/script>/);
if(!m)throw new Error('index.html içinde app.js etiketi bulunamadı');
html=html.replace(m[0],`<script defer src="native.js?v=${m[1]}"></script>\n${m[0]}`);
// Uygulamada şehir sayfaları gömülmez: altbilgideki şehir bağlantıları aynı sayfada o şehrin rehberini açsın
html=html.replace(/<a href="([a-z]+)\/">/g,(s,id)=>`<a href="#rehberler" data-guide="${id}">`);
fs.writeFileSync(path.join(OUT,'index.html'),html);
const n=fs.readdirSync(OUT).length;
console.log(`www hazır: ${n} öğe, app.js sürümü ${m[1]}`);
