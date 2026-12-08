// Usa o Chromium do dono (perfil chrome-imagens, porta 9222) para abrir consultas do Google Trends e gravar
// as respostas da API da própria página (explore, multiline, relatedsearches).
// Uso: node trends_cdp.js <saida_dir> <consultas.json>   (consultas: [{nome, url}])
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const [out, lista] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const consultas = JSON.parse(fs.readFileSync(lista, 'utf8'));
  const browser = await chromium.connectOverCDP('http://127.0.0.1:9222');
  const ctx = browser.contexts()[0];
  for (const { nome, url } of consultas) {
    const page = await ctx.newPage();
    const got = [];
    page.on('response', async (r) => {
      const u = r.url();
      if (!/\/trends\/api\/(explore|widgetdata\/(multiline|relatedsearches|comparedgeo))/.test(u)) return;
      try { got.push({ url: u, status: r.status(), body: (await r.text()).replace(/^\)\]\}',?\n?/, '') }); } catch (e) {}
    });
    const resp = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForTimeout(10000);
    for (let i = 0; i < 6; i++) { await page.mouse.wheel(0, 900); await page.waitForTimeout(1500); }
    await page.screenshot({ path: path.join(out, `${nome}.png`), fullPage: true });
    fs.writeFileSync(path.join(out, `${nome}.json`),
      JSON.stringify({ url, status: resp && resp.status(), consultado: new Date().toISOString(), got }, null, 1));
    console.log(nome, 'status', resp && resp.status(), 'respostas', got.map((g) => `${g.url.match(/api\/(\w+(\/\w+)?)/)[1]}:${g.status}`).join(' '));
    await page.close();
    if (resp && resp.status() === 429) break;
    await new Promise((r) => setTimeout(r, 20000));
  }
  await browser.close().catch(() => {});
})();
