// Проверяем именно собранный каталог, до загрузки в Pages. Счётчик на localhost выключен.
import { createServer } from 'node:http';
import { readFile, appendFile, writeFile } from 'node:fs/promises';
import { extname, resolve, sep } from 'node:path';
import { gzipSync } from 'node:zlib';
import { once } from 'node:events';
import lighthouse from 'lighthouse';
import desktop from 'lighthouse/core/config/desktop-config.js';
import { launch } from 'chrome-launcher';

const root = resolve(process.argv[2] || '_site');
const types = {'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript',
  '.json':'application/json','.webp':'image/webp','.woff2':'font/woff2'};
const server = createServer(async (req, res) => {
  if (!['GET', 'HEAD'].includes(req.method)) {
    res.writeHead(405, {Allow:'GET, HEAD'}).end();
    return;
  }
  try {
    const path = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
    const file = resolve(root, '.' + path + (path.endsWith('/') ? 'index.html' : ''));
    if (!file.startsWith(root + sep)) throw Error('Путь вне сборки');
    let body = await readFile(file);
    const ext = extname(file);
    res.setHeader('Content-Type', types[ext] || 'application/octet-stream');
    res.setHeader('Content-Security-Policy', "default-src 'self' data:; connect-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; form-action 'none'");
    if (/^\.(html|css|js|json)$/.test(ext) && req.headers['accept-encoding']?.includes('gzip')) {
      body = gzipSync(body);
      res.setHeader('Content-Encoding', 'gzip');
    }
    res.end(req.method === 'HEAD' ? undefined : body);
  } catch {
    res.writeHead(404).end();
  }
});
const seoCases = ['/seo-prodvizhenie/', '/simferopol/'];
const cases = ['/', '/tri-mesyatsa/', '/sozdanie-sayta-s-seo/', ...seoCases, '/blog/'];
const median = values => values.toSorted((a,b) => a-b)[1];
const limits = {lcp:2500, cls:0.1, tbt:600, kib:600};
const rows = ['## Скорость локальной сборки', '',
  'Медианы трёх запусков Lighthouse. Метрика отключена на локальном адресе.',
  'Пределы для выпуска — LCP 2500 мс, CLS 0,1, TBT 600 мс и 600 КиБ. Цель для TBT — 200 мс.', '',
  '| Адрес | Профиль | Баллы | LCP, мс | CLS | TBT, мс | КиБ | Итог |',
  '|---|---|---|---|---|---|---|---|'];
const runs = [];
let chrome;
try {
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const origin = 'http://127.0.0.1:' + server.address().port;
  // В CI используем уже запущенный через Playwright браузер.
  if (!process.env.QA_CHROMIUM_PORT) {
    chrome = await launch({chromeFlags:['--headless=new','--disable-extensions','--disable-background-networking',
      '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1']});
  }
  const port = chrome?.port ?? Number(process.env.QA_CHROMIUM_PORT);
  for (const [mode, paths] of [['mobile', cases], ['desktop', ['/', ...seoCases, '/blog/']]]) {
    for (const path of paths) {
      const samples = [];
      for (let i=0; i<3; i++) {
        const {lhr} = await lighthouse(origin+path, {port,onlyCategories:['performance'],
          logLevel:'error',output:'json',maxWaitForLoad:30000}, mode==='desktop'?desktop:undefined);
        const a = lhr.audits;
        const network = a['network-requests']?.details?.items || [];
        if (network.some(r => /^https?:/.test(r.url) && !r.url.startsWith(origin+'/')))
          throw Error('Внешний запрос в локальном замере ' + path);
        if (lhr.runtimeError || lhr.finalDisplayedUrl!==origin+path ||
            !network.some(r => r.url===origin+path && r.statusCode===200) ||
            network.some(r => r.url.startsWith(origin+'/') && r.statusCode>=400))
          throw Error(lhr.runtimeError?.message || 'Страница недоступна ' + path);
        const sample = {path,mode,score:lhr.categories.performance.score*100,
          lcp:a['largest-contentful-paint'].numericValue,cls:a['cumulative-layout-shift'].numericValue,
          tbt:a['total-blocking-time'].numericValue,kib:a['total-byte-weight'].numericValue/1024};
        if (!Object.keys(limits).every(k => Number.isFinite(sample[k]))) throw Error('Нет метрик ' + path);
        samples.push(sample);
        runs.push(sample);
      }
      const m = Object.fromEntries([...Object.keys(limits),'score'].map(k => [k,median(samples.map(s=>s[k]))]));
      const bad = Object.keys(limits).filter(k => m[k]>limits[k]);
      const verdict = bad.length ? 'Превышение ' + bad.join(', ') : m.tbt>200 || m.score<90 ? 'Проверить' : 'OK';
      const row = `| ${path} | ${mode} | ${Math.round(m.score)} | ${Math.round(m.lcp)} | ${m.cls.toFixed(3)} | ${Math.round(m.tbt)} | ${Math.round(m.kib)} | ${verdict} |`;
      rows.push(row);
      console.log(row);
      if (bad.length) process.exitCode = 1;
    }
  }
} finally {
  server.close();
  if (chrome) await chrome.kill();
  if (process.env.GITHUB_STEP_SUMMARY) await appendFile(process.env.GITHUB_STEP_SUMMARY,rows.join('\n')+'\n');
  if (process.argv[3]) await writeFile(process.argv[3],JSON.stringify(runs,null,2));
}
