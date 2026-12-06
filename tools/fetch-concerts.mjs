// Gezgin – günlük konser listesi
// Ticketmaster Discovery API'den konserleri çekip events.json dosyasına yazar.
// GitHub Actions her gün çalıştırır; anahtar TM_KEY gizli değişkeninde durur.
import { writeFile } from 'node:fs/promises';

const KEY = process.env.TM_KEY;
const DAYS = 90;            // kaç gün ileriye bakılacak
const OUT = new URL('../events.json', import.meta.url);

// Türkiye'nin tamamı + Türkiye'den sık gidilen birkaç şehir
const QUERIES = [
  { countryCode: 'TR' },
  ...[
    ['Londra', 51.5072, -0.1276], ['Paris', 48.8566, 2.3522], ['Berlin', 52.52, 13.405],
    ['Amsterdam', 52.3676, 4.9041], ['Roma', 41.9028, 12.4964], ['Barselona', 41.3874, 2.1686],
    ['Viyana', 48.2082, 16.3738], ['Atina', 37.9838, 23.7275], ['Prag', 50.0755, 14.4378],
    ['Budapeşte', 47.4979, 19.0402], ['Münih', 48.1351, 11.582], ['Köln', 50.9375, 6.9603],
  ].map(([, lat, lon]) => ({ latlong: `${lat},${lon}`, radius: 40, unit: 'km' })),
];

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function get(params) {
  const u = new URL('https://app.ticketmaster.com/discovery/v2/events.json');
  for (const [k, v] of Object.entries({ apikey: KEY, classificationName: 'music', size: 200, sort: 'date,asc', locale: '*', ...params })) u.searchParams.set(k, v);
  for (let i = 0; i < 4; i++) {
    await sleep(250);                       // 5 istek/sn sınırının altında kal
    const r = await fetch(u);
    if (r.status === 429) { await sleep(2000 * (i + 1)); continue; }
    if (!r.ok) throw new Error(`${r.status} ${u.searchParams.get('countryCode') || u.searchParams.get('latlong')}`);
    return r.json();
  }
  throw new Error('429 tekrarlandı');
}

const iso = d => d.toISOString().slice(0, 19) + 'Z';
function slim(e) {
  const v = e._embedded?.venues?.[0] || {};
  const lat = +v.location?.latitude, lon = +v.location?.longitude;
  if (!lat || !lon) return null;
  const g = e.classifications?.[0]?.genre?.name;
  const img = (e.images || []).filter(i => i.width >= 200).sort((a, b) => a.width - b.width)[0]?.url;
  return {
    id: e.id, n: e.name, lat: +lat.toFixed(5), lon: +lon.toFixed(5),
    ld: e.dates?.start?.localDate, d: e.dates?.start?.dateTime || e.dates?.start?.localDate,
    v: v.name || '', c: v.city?.name || '', g: g && g !== 'Undefined' ? g : '', img, u: e.url,
  };
}

async function main() {
  if (!KEY) { console.log('TM_KEY yok; events.json güncellenmedi.'); return; }
  const all = new Map();
  const start = new Date(); start.setUTCHours(0, 0, 0, 0);
  // Derin sayfalama sınırı (1000 sonuç) yüzünden aralığı 15 günlük parçalara böl
  for (const q of QUERIES) {
    for (let off = 0; off < DAYS; off += 15) {
      const a = new Date(start.getTime() + off * 864e5), b = new Date(start.getTime() + Math.min(off + 15, DAYS) * 864e5 - 1000);
      for (let page = 0; page < 5; page++) {
        const d = await get({ ...q, startDateTime: iso(a), endDateTime: iso(b), page });
        for (const e of d._embedded?.events || []) { const s = slim(e); if (s && s.ld) all.set(s.id, s); }
        if (page + 1 >= (d.page?.totalPages || 0)) break;
      }
    }
  }
  const events = [...all.values()].sort((x, y) => x.ld.localeCompare(y.ld));
  await writeFile(OUT, JSON.stringify({ updated: new Date().toISOString(), days: DAYS, events }));
  console.log(`${events.length} konser yazıldı.`);
}
main().catch(e => { console.error(e); process.exit(1); });
