// Playwright + Chrome: prueba el visor de producción con el manifiesto aislado del piloto.
const assert = require('node:assert/strict');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

async function main() {
  const preview = path.resolve(process.argv[2]);
  const catalog = path.join(__dirname, '..', 'Catalogo');
  const manifest = JSON.parse(await readFile(path.join(preview, 'manifest.json'), 'utf8'));
  manifest.assets.forEach((asset) => {
    for (const field of ['thumbnail', 'web']) asset[field] = `assets/${asset[field]}`;
  });
  const browser = await chromium.launch({
    channel: 'chrome',
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  });
  try {
    const page = await browser.newPage();
    page.on('pageerror', (error) => console.error(error.message));
    page.on('requestfailed', (request) => console.error(request.url(), request.failure()?.errorText));
    await page.route('http://city-preview.test/**', async (route) => {
      const uri = new URL(route.request().url()).pathname;
      if (uri === '/manifest.json') return route.fulfill({ json: manifest });
      if (uri.startsWith('/api/')) return route.fulfill({ status: 404 });
      const local = uri.startsWith('/assets/')
        ? path.join(preview, uri.slice(8))
        : path.join(catalog, uri.slice(1) || 'index.html');
      try {
        return await route.fulfill({ path: local });
      } catch {
        return route.fulfill({ status: 404 });
      }
    });
    const locations = [['http://city-preview.test/', 'HTTP']];
    if (process.argv.includes('--local')) {
      locations.push([pathToFileURL(path.join(preview, 'visor', 'index.html')).href, 'archivo local']);
    }
    for (const [url, protocol] of locations) {
      await page.goto(url);
      await page.waitForFunction(() => !document.getElementById('refresh').disabled);
      const notice = await page.locator('#load-note').textContent();
      assert.equal(notice, '', `${protocol}: ${notice}`);
      for (const asset of manifest.assets) {
        const card = page.locator('article').filter({ hasText: asset.id });
        await card.getByRole('button', { name: 'Ver en 3D' }).click();
        const radios = page.getByRole('group', { name: 'Acabado del vehículo' });
        const names = (asset.vehicleFinishes || []).map((finish) => finish.label);
        await page.waitForFunction(() => document.querySelector('model-viewer')?.loaded, null, { timeout: 45000 });
        if (names.length) await radios.getByText(names[0]).waitFor({ timeout: 45000 });
        assert.equal(await radios.getByRole('radio').count(), names.length);
        for (const name of names) {
          await radios.getByRole('radio', { name }).check();
          await page.waitForFunction((variant) => document.querySelector('model-viewer').variantName === variant, name);
        }
        await page.getByRole('button', { name: 'Cerrar', exact: true }).click();
        await radios.waitFor({ state: 'hidden' });
        console.log(`${asset.id}: ${names.length} acabados seleccionables (${protocol})`);
      }
    }
  } finally {
    await browser.close();
  }
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
