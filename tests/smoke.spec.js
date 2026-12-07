// Sayfa açılıyor mu, arama çalışıyor mu? Dış servisler (Nominatim, Overpass,
// Vikipedi) sahte yanıtlarla değiştirilir; böylece test hızlı ve kararlı kalır.
const path = require('path');
const { test, expect } = require('@playwright/test');

// Leaflet, sayfadaki CDN sürümüyle aynı (1.9.4); CDN'e bağımlı olmamak için yerelden verilir.
const LEAFLET = path.dirname(require.resolve('leaflet/dist/leaflet.js'));
// Kümeleme eklentisi de sayfadakiyle aynı sürüm (1.5.3).
const CLUSTER = path.dirname(require.resolve('leaflet.markercluster/dist/leaflet.markercluster.js'));

const CENTER = { lat: 41.2536, lon: 32.6915 };
const near = (i) => ({ lat: CENTER.lat + i * 0.001, lon: CENTER.lon + i * 0.001 });

const OSM = {
  elements: [
    { type: 'node', id: 1, ...near(1), tags: { historic: 'castle', name: 'Test Kalesi', wikidata: 'Q1' } },
    { type: 'node', id: 2, ...near(2), tags: { historic: 'bridge', name: 'Test Köprüsü', heritage: '2' } },
    { type: 'node', id: 3, ...near(3), tags: { historic: 'tomb', name: 'Test Türbesi' } },
    { type: 'node', id: 4, ...near(4), tags: { tourism: 'museum', name: 'Test Kent Müzesi' } },
    { type: 'way', id: 5, center: near(5), tags: { historic: 'city_gate', name: 'Test Kapısı' } },
  ],
};
const WIKI = {
  query: {
    pages: {
      10: { pageid: 10, title: 'Test Camii', description: 'Osmanlı dönemi cami', coordinates: [near(6)] },
    },
  },
};

async function mockApis(page, { place = true } = {}) {
  await page.route(/cdnjs\.cloudflare\.com\/ajax\/libs\/leaflet\/1\.9\.4\/leaflet\.min\.(js|css)$/, (r) =>
    r.fulfill({ path: path.join(LEAFLET, r.request().url().endsWith('.js') ? 'leaflet.js' : 'leaflet.css') })
  );
  await page.route(/cdnjs\.cloudflare\.com\/ajax\/libs\/leaflet\.markercluster\/1\.5\.3\/(MarkerCluster\.min\.css|leaflet\.markercluster\.min\.js)$/, (r) =>
    r.fulfill({ path: path.join(CLUSTER, r.request().url().endsWith('.js') ? 'leaflet.markercluster.js' : 'MarkerCluster.css') })
  );
  // Harita karoları ve yazı tipleri testte gereksiz.
  await page.route(/tile\.openstreetmap|basemaps|arcgisonline|fonts\.(googleapis|gstatic)/, (r) => r.abort());
  await page.route(/nominatim\.openstreetmap\.org\/search/, (r) =>
    r.fulfill({
      json: place
        ? [{ lat: String(CENTER.lat), lon: String(CENTER.lon), name: 'Safranbolu', display_name: 'Safranbolu, Karabük, Türkiye', address: { province: 'Karabük' } }]
        : [],
    })
  );
  await page.route(/\/api\/interpreter/, (r) => r.fulfill({ json: OSM }));
  await page.route(/wikipedia\.org\/w\/api\.php/, (r) => r.fulfill({ json: WIKI }));
}

// Haritadaki yer sayısı: tek işaretler + kümelerin üzerindeki sayılar.
async function markerTotal(page) {
  return page.evaluate(() =>
    [...document.querySelectorAll('.leaflet-marker-icon')].reduce(
      (n, el) => n + (el.classList.contains('marker-cluster') ? Number(el.textContent.trim()) || 0 : 1),
      0
    )
  );
}

function trackErrors(page) {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  return errors;
}

test('ana sayfa hatasız açılıyor', async ({ page }) => {
  const errors = trackErrors(page);
  await mockApis(page);
  await page.goto('/');
  await expect(page).toHaveTitle(/Anadolu Rehberi/);
  await expect(page.locator('#heroQ')).toBeVisible();
  await expect(page.locator('#status')).toContainText('Nereyi geziyoruz?');
  expect(errors).toEqual([]);
});

test('arama sonuçları listede ve haritada gösteriliyor', async ({ page }) => {
  const errors = trackErrors(page);
  await mockApis(page);
  await page.goto('/');
  await page.fill('#heroQ', 'Safranbolu');
  await page.press('#heroQ', 'Enter');

  await expect(page.locator('#where')).toContainText('Safranbolu');
  const items = page.locator('#list .item');
  await expect(items).toHaveCount(6);
  await expect(page.locator('#list')).toContainText('Test Kalesi');
  await expect(page.locator('#list')).toContainText('Test Camii');
  await expect(page.locator('.marker-cluster')).not.toHaveCount(0); // kümeleme eklentisi yüklendi
  await expect.poll(() => markerTotal(page)).toBe(6);

  // Müzeler filtresi yalnızca müzeyi bırakmalı.
  await page.click('.chip[data-f="museum"]');
  await expect(items).toHaveCount(1);
  await expect(items.first()).toContainText('Test Kent Müzesi');
  expect(errors).toEqual([]);
});

test('bulunamayan yer için mesaj gösteriliyor', async ({ page }) => {
  await mockApis(page, { place: false });
  await page.goto('/');
  await page.fill('#heroQ', 'Yokboyleyer');
  await page.press('#heroQ', 'Enter');
  await expect(page.locator('#status')).toContainText('Bulunamadı');
});

// Yorumlar (Giscus): kategori kimliği girilmeden alan görünmez; girilince yer kartında
// düğme çıkar ve tıklanınca o yere özel tartışmayı yükler. Giscus'un kendisi sahte yanıtla geçilir.
test('yer kartında yorum alanı açılıyor', async ({ page }) => {
  const errors = trackErrors(page);
  await mockApis(page);
  await page.route(/wikimedia\.org|wikidata\.org|wikipedia\.org\/api/, (r) => r.abort());
  await page.route(/giscus\.app\/client\.js/, (r) => r.fulfill({ contentType: 'text/javascript', body: '' }));
  await page.goto('/');
  await page.fill('#heroQ', 'Safranbolu');
  await page.press('#heroQ', 'Enter');
  await expect(page.locator('#list .item')).toHaveCount(6);

  // Kurulum tamamlanmadıysa yorum alanı hiç yok.
  await page.evaluate(() => { window.Comments.CFG.categoryId = ''; });
  await page.locator('#list .item', { hasText: 'Test Kalesi' }).click();
  await expect(page.locator('#sheet .actions')).toBeVisible();
  await expect(page.locator('#sheet .gz-comments')).toHaveCount(0);
  await page.keyboard.press('Escape');

  await page.evaluate(() => { window.Comments.CFG.categoryId = 'TEST'; });
  await page.locator('#list .item', { hasText: 'Test Kalesi' }).click();
  const btn = page.locator('#sheet .gz-c-btn');
  await expect(btn).toBeVisible();
  await btn.click();
  const s = page.locator('#sheet .gz-c-box script');
  await expect(s).toHaveAttribute('data-term', /^Test Kalesi · 41\.25\d,32\.69\d$/);
  await expect(s).toHaveAttribute('data-mapping', 'specific');
  await expect(s).toHaveAttribute('data-lang', 'tr');
  expect(errors).toEqual([]);
});

test('şehir sayfası hatasız açılıyor', async ({ page }) => {
  const errors = trackErrors(page);
  await page.route(/wikimedia\.org|wikipedia\.org/, (r) => r.abort());
  await page.goto('/istanbul/');
  await expect(page.locator('h1')).toContainText('İstanbul');
  await expect(page.locator('#yorumlar .gz-c-btn')).toBeVisible();
  expect(errors).toEqual([]);
});
