// Создаём варианты только для изображений, которые уже попали в публичную сборку.
import { readFile, readdir, writeFile, mkdir, stat } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { createHash } from 'node:crypto';
import sharp from 'sharp';

const root = resolve(process.argv[2] || '_site');
await stat(join(root, 'sitemap.xml'));
const hash = data => createHash('sha256').update(data).digest('hex').slice(0, 16);
const sizes = new Map();
const pages = [];
const indexFiles = await readdir(root, {recursive:true});
const dest = join(root, 'thumbs');
await mkdir(dest, {recursive:true});

for (const name of indexFiles.filter(n => n.endsWith('index.html'))) {
  const file = join(root,name);
  const html = await readFile(file,'utf8');
  pages.push({file,html});
  for (const [,url] of html.matchAll(/<img\b[^>]*?\ssrc="(?:\.\.?\/)*(\/?(?:media|assets)\/[\w.-]+)"/g)) {
    const key = '/' + url.replace(/^\//,'');
    if (key.startsWith('/media/') || /^\/assets\/(clinic|kitchen|product|portrait|launch|pilot)\.webp$/.test(key))
      sizes.set(key, '');
  }
}

for (const url of sizes.keys()) {
  const data = await readFile(join(root,url));
  const {width,pages:frames,orientation} = await sharp(data).metadata();
  if (frames>1 || orientation>1) continue;
  const candidates = [];
  for (const w of [360,480,640,720,960,1280]) {
    if (w>=width) break;
    const variant = await sharp(data).resize(w).webp({quality:84,effort:5}).toBuffer();
    if (variant.length>=data.length*0.94) continue;
    const name = hash(variant)+'.webp';
    await writeFile(join(dest,name),variant);
    candidates.push('/thumbs/'+name+' '+w+'w');
  }
  if (candidates.length) sizes.set(url,[...candidates,url+' '+width+'w'].join(', '));
}

// У поиска с десятой публикации свой каталог. Его адрес зависит от содержимого.
const catalogs = new Map();
for (const name of await readdir(join(root,'assets'))) {
  if (!/^blog-[a-f0-9]{12}\.json$/.test(name)) continue;
  const records = JSON.parse(await readFile(join(root,'assets',name),'utf8'));
  for (const record of records) record.srcset = sizes.get(record.cover) || '';
  const content = JSON.stringify(records);
  const target = '/assets/blog-'+hash(content).slice(0,12)+'.json';
  await writeFile(join(root,target),content);
  catalogs.set('/assets/'+name,target);
}
// Все стили одного шаблона лежат рядом. Сохраняем их порядок и пути к шрифтам.
const themes = new Map();
async function bundle(html) {
  const styles = [...html.matchAll(/<link rel="stylesheet" href="(?:\.\.?\/)*\/?assets\/([\w.-]+\.css)(?:\?[^"]*)?">/g)];
  if (styles.length<2 || /<link rel="stylesheet"[^>]+media=/.test(html)) return html;
  const files = styles.map(s=>s[1]);
  const key = files.join(',');
  if (!themes.has(key)) {
    const data = (await Promise.all(files.map(name=>readFile(join(root,'assets',name),'utf8')))).join('\n');
    if (/@import|@charset|@namespace/i.test(data)) throw Error('Проверьте порядок стилей '+key);
    const url = '/assets/theme-'+hash(data)+'.css';
    await writeFile(join(root,url),data);
    themes.set(key,url);
  }
  const preload = files.includes('editorial.css') ?
    '<link rel="preload" href="/assets/inter-tight-cyrillic.woff2" as="font" type="font/woff2" crossorigin>' : '';
  for (const [i,style] of styles.entries()) {
    html = html.replace(style[0], i ? '' : preload+'<link rel="stylesheet" href="'+themes.get(key)+'">');
  }
  return html;
}
const portraitSize = '(max-width:1500px) 42vw, 680px';
for (const {file,html} of pages) {
  const updated = (await bundle(html)).replace(/<link rel="preload" href="(?:\.\.?\/)*assets\/(portrait|launch|pilot)\.webp"[^>]*>/g,
    (tag,name) => {
      const set = sizes.get('/assets/'+name+'.webp');
      return set ? tag.replace('<link ', '<link imagesrcset="'+set+'" imagesizes="'+portraitSize+'" ') : tag;
    }).replace(/<img\b[^>]*>/g, tag => {
    const raw = tag.match(/\ssrc="([^"]+)"/)?.[1];
    if (!raw || tag.includes('srcset=')) return tag;
    const url = '/' + raw.replace(/^(?:\.\.?\/)*\/?/,'');
    const srcset = sizes.get(url);
    if (!srcset) return tag;
    let size;
    if (tag.includes('class="print"')) {
      size = tag.includes('loading="lazy"')
        ? 'auto, (max-width:560px) 91vw, (max-width:1050px) 44vw, 29vw'
        : '(max-width:760px) 91vw, (max-width:1500px) 47vw, 720px';
    } else if (/^\/assets\/(portrait|launch|pilot)\.webp$/.test(url)) {
      size = portraitSize;
    } else if (url.startsWith('/assets/')) {
      size = tag.includes('loading="lazy"') ? 'auto, (max-width:760px) 91vw, 48vw'
        : '(max-width:760px) 90vw, 46vw';
    } else return tag;
    return tag.replace('<img ', '<img sizes="'+size+'" srcset="'+srcset+'" ');
  }).replace(/data-catalog="([^"]+)"/g, (attr,url) =>
      catalogs.has(url) ? 'data-catalog="'+catalogs.get(url)+'"' : attr);
  if (updated!==html) await writeFile(file,updated);
}
console.log('Адаптивных изображений:',[...sizes.values()].filter(Boolean).length);
console.log('Наборов стилей:',themes.size);
