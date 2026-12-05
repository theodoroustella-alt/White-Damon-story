// Steall static site generator. Zero dependencies. Usage: node build.mjs [--serve]
import { readFileSync, writeFileSync, mkdirSync, rmSync, cpSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = dirname(fileURLToPath(import.meta.url));
const DIST = join(ROOT, 'dist');
const readJson = (p) => JSON.parse(readFileSync(join(ROOT, p), 'utf8'));

const cfg = readJson('steall.config.json');
const categories = readJson('data/categories.json');
const { products } = readJson('data/products.json');
const copy = Object.fromEntries(cfg.site.languages.map((l) => [l, readJson(`content/${l}.json`)]));
const LANGS = cfg.site.languages;

// ---------- helpers ----------
const esc = (s = '') => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fill = (s, vars) => String(s).replace(/\{(\w+)\}/g, (_, k) => (vars[k] ?? `{${k}}`));
const write = (path, html) => { const f = join(DIST, path); mkdirSync(dirname(f), { recursive: true }); writeFileSync(f, html); };
const fmtDate = (iso, lang) => new Date(iso + 'T12:00:00').toLocaleDateString(lang === 'el' ? 'el-GR' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
const money = (n) => `€${Number(n).toFixed(2).replace(/\.00$/, '')}`;
const base = (lang) => `/${lang}`;
const catBySlug = Object.fromEntries(categories.map((c) => [c.slug, c]));
const tierFee = (id) => cfg.orders.serviceFeeTiers.find((t) => t.id === id)?.fee ?? null;

// ---------- layout ----------
function layout({ lang, path, title, description, body, ogImage }) {
  const t = copy[lang];
  const other = LANGS.find((l) => l !== lang);
  const url = (l) => cfg.site.url + `/${l}${path}`;
  const img = cfg.site.url + (ogImage || cfg.site.ogImage);
  const navLinks = [
    [`${base(lang)}/`, t.nav.home],
    [`${base(lang)}/how-it-works/`, t.nav.howItWorks],
    [`${base(lang)}/order/`, t.nav.order],
  ];
  const logo = cfg.brand.logo.image
    ? `<img src="${esc(cfg.brand.logo.image)}" alt="${esc(cfg.brand.logo.text)}" height="28">`
    : esc(cfg.brand.logo.text);
  return `<!doctype html>
<html lang="${lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(description)}">
<link rel="canonical" href="${url(lang)}">
${LANGS.map((l) => `<link rel="alternate" hreflang="${l}" href="${url(l)}">`).join('\n')}
<link rel="alternate" hreflang="x-default" href="${url(cfg.site.defaultLang)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="${esc(cfg.site.name)}">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(description)}">
<meta property="og:url" content="${url(lang)}">
<meta property="og:image" content="${esc(img)}">
<meta property="og:locale" content="${lang === 'el' ? 'el_GR' : 'en_GB'}">
<meta name="twitter:card" content="summary_large_image">
${cfg.brand.fonts.googleFontsUrl ? `<link rel="stylesheet" href="${esc(cfg.brand.fonts.googleFontsUrl)}">` : ''}
<link rel="stylesheet" href="/assets/tokens.css">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body>
<header class="site-header">
  <div class="wrap bar">
    <a class="logo" href="${base(lang)}/">${logo}</a>
    <a class="lang" href="/${other}${path}" hreflang="${other}">${esc(t.nav.langSwitch)}</a>
    <nav class="nav" aria-label="${esc(t.nav.menu)}">
      ${navLinks.map(([h, l]) => `<a href="${h}"${h === `${base(lang)}${path}` ? ' aria-current="page"' : ''}>${esc(l)}</a>`).join('')}
    </nav>
  </div>
</header>
<main class="wrap">
${body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p>${esc(fill(t.footer.rights, { year: new Date().getFullYear() }))} · ${esc(t.footer.madeIn)}</p>
    <p><a href="${base(lang)}/terms/">${esc(t.nav.terms)}</a> · <a href="${base(lang)}/privacy/">${esc(t.nav.privacy)}</a> · <a href="mailto:${esc(cfg.contact.email)}">${esc(cfg.contact.email)}</a></p>
  </div>
</footer>
<script src="/assets/app.js" defer></script>
</body>
</html>`;
}

// ---------- components ----------
function productImage(p, lang) {
  return p.image
    ? `<img src="/assets/products/${esc(p.image)}" alt="${esc(p.name[lang])}" loading="lazy">`
    : `<div class="img-ph" role="img" aria-label="${esc(p.name[lang])}"></div>`;
}
function productCard(p, lang) {
  const t = copy[lang];
  return `<a class="card" href="${base(lang)}/product/${p.slug}/">
  ${productImage(p, lang)}
  <h3>${esc(p.name[lang])}</h3>
  <p class="muted">${esc(p.description[lang])}</p>
  ${p.placeholder ? `<span class="badge">${esc(t.product.placeholderBadge)}</span>` : ''}
</a>`;
}
function optionCards(lang) {
  const o = copy[lang].options;
  return `<div class="grid two">${['steal', 'concierge'].map((k) => `
  <section class="panel">
    <span class="badge">${esc(o[k].tag)}</span>
    <h3>${esc(o[k].name)}</h3>
    <p>${esc(o[k].short)}</p>
    <ul>${o[k].includes.map((i) => `<li>${esc(i)}</li>`).join('')}</ul>
  </section>`).join('')}</div>`;
}
const crumbs = (lang, trail) => `<nav class="crumbs" aria-label="${esc(copy[lang].nav.breadcrumb)}"><ol>${[[`${base(lang)}/`, copy[lang].nav.home], ...trail].map(([h, l], i, a) => i === a.length - 1 ? `<li aria-current="page">${esc(l)}</li>` : `<li><a href="${h}">${esc(l)}</a></li>`).join('')}</ol></nav>`;
const list = (items, tag = 'ul') => `<${tag}>${items.map((i) => `<li>${esc(i)}</li>`).join('')}</${tag}>`;
const deadline = (lang) => fmtDate(cfg.orders.lastChristmasOrderDate, lang);

// ---------- pages ----------
function home(lang) {
  const t = copy[lang];
  const body = `
<section class="hero">
  <h1>${esc(t.home.heroTitle)}</h1>
  <p class="lead">${esc(t.home.heroText)}</p>
  <p><a class="btn" href="#categories">${esc(t.home.ctaBrowse)}</a> <a class="btn ghost" href="${base(lang)}/how-it-works/">${esc(t.home.ctaHow)}</a></p>
  <p class="notice">${esc(fill(t.home.deadlineNotice, { date: deadline(lang) }))}</p>
</section>
<section><h2>${esc(t.home.twoWaysTitle)}</h2>${optionCards(lang)}</section>
<section id="categories"><h2>${esc(t.home.categoriesTitle)}</h2>
  <div class="grid">${categories.map((c) => `<a class="card" href="${base(lang)}/category/${c.slug}/"><div class="img-ph"></div><h3>${esc(c.name[lang])}</h3><p class="muted">${esc(c.description[lang])}</p></a>`).join('')}</div>
</section>`;
  return layout({ lang, path: '/', title: t.meta.title, description: t.meta.description, body });
}

function categoryPage(lang, c) {
  const t = copy[lang];
  const items = products.filter((p) => p.category === c.slug);
  const body = `
${crumbs(lang, [[null, c.name[lang]]])}
<h1>${esc(c.name[lang])}</h1>
<p class="lead">${esc(c.description[lang])}</p>
${items.length ? `<div class="grid">${items.map((p) => productCard(p, lang)).join('')}</div>` : `<p>${esc(t.category.empty)}</p>`}`;
  return layout({ lang, path: `/category/${c.slug}/`, title: `${c.name[lang]} – Steall`, description: c.description[lang], body });
}

function productPage(lang, p) {
  const t = copy[lang], o = t.options, pt = t.product;
  const c = catBySlug[p.category];
  const orderUrl = (opt) => `${base(lang)}/order/?product=${p.slug}&option=${opt}`;

  let steal = '';
  if (p.steal?.enabled) {
    const s = p.steal;
    const price = s.price === null ? pt.tbd : s.price === 0 ? pt.free : money(s.price);
    steal = `
<section class="panel">
  <span class="badge">${esc(o.steal.tag)}</span>
  <h2>${esc(o.steal.name)}</h2>
  <p>${esc(o.steal.short)}</p>
  <dl>
    <dt>${esc(pt.price)}</dt><dd>${esc(price)}</dd>
    <dt>${esc(pt.specs)}</dt><dd>${esc(s.specs?.[lang] || pt.tbd)}</dd>
    <dt>${esc(pt.copyCenter)}</dt><dd>${s.copyCenter ? esc(`${s.copyCenter.name}, ${s.copyCenter.address}`) : esc(pt.copyCenterTbd)}</dd>
  </dl>
  ${s.file && (s.price === 0)
    ? `<a class="btn" href="/files/${esc(s.file)}" download>${esc(o.steal.cta)}</a>`
    : s.file
      ? `<a class="btn" href="${orderUrl('steal')}">${esc(o.steal.cta)}</a>`
      : `<span class="btn disabled" aria-disabled="true">${esc(o.steal.cta)}</span> <small class="muted note">${esc(pt.fileSoon)}</small>`}
</section>`;
  } else {
    steal = `<section class="panel"><span class="badge">${esc(o.steal.tag)}</span><h2>${esc(o.steal.name)}</h2><p class="muted">${esc(pt.unavailableDiy)}</p></section>`;
  }

  let concierge = '';
  if (p.concierge?.enabled) {
    const k = p.concierge;
    const fee = tierFee(k.serviceTier);
    concierge = `
<section class="panel">
  <span class="badge">${esc(o.concierge.tag)}</span>
  <h2>${esc(o.concierge.name)}</h2>
  <p>${esc(o.concierge.short)}</p>
  <dl>
    <dt>${esc(pt.productCost)}</dt><dd>${k.productCost === null ? esc(pt.tbd) : esc(money(k.productCost))}</dd>
    <dt>${esc(pt.serviceFee)}</dt><dd>${fee === null ? esc(pt.tbd) : esc(money(fee))}</dd>
    ${k.personalisation ? `<dt>${esc(pt.personalisation)}</dt><dd>${esc(k.personalisation[lang])}</dd>` : ''}
  </dl>
  <a class="btn" href="${orderUrl('concierge')}">${esc(o.concierge.cta)}</a>
</section>`;
  }

  const body = `
${crumbs(lang, [[`${base(lang)}/category/${c.slug}/`, c.name[lang]], [null, p.name[lang]]])}
<div class="product">
  <div>${productImage(p, lang)}</div>
  <div>
    <h1>${esc(p.name[lang])}</h1>
    ${p.placeholder ? `<span class="badge">${esc(pt.placeholderBadge)}</span>` : ''}
    <p class="lead">${esc(p.description[lang])}</p>
    <p class="muted">${esc(pt.personalUse)}</p>
  </div>
</div>
<div class="grid two">${steal}${concierge}</div>`;
  return layout({ lang, path: `/product/${p.slug}/`, title: `${p.name[lang]} – Steall`, description: p.description[lang], body });
}

function howPage(lang) {
  const h = copy[lang].how;
  const body = `
<h1>${esc(h.title)}</h1><p class="lead">${esc(h.intro)}</p>
<section class="panel"><h2>${esc(h.stealTitle)}</h2>${list(h.stealSteps, 'ol')}</section>
<section class="panel"><h2>${esc(h.conciergeTitle)}</h2>${list(h.conciergeSteps, 'ol')}</section>
<section class="notice"><strong>${esc(h.deadlineTitle)}</strong> ${esc(fill(h.deadlineText, { date: deadline(lang) }))}</section>`;
  return layout({ lang, path: '/how-it-works/', title: `${h.title} – Steall`, description: copy[lang].meta.description, body });
}

function orderPage(lang) {
  const t = copy[lang], f = t.order;
  const byCat = categories.map((c) => {
    const items = products.filter((p) => p.category === c.slug);
    return items.length ? `<optgroup label="${esc(c.name[lang])}">${items.map((p) => `<option value="${p.slug}">${esc(p.name[lang])}</option>`).join('')}</optgroup>` : '';
  }).join('');
  const body = `
<h1>${esc(f.title)}</h1>
<p class="lead">${esc(f.intro)}</p>
<p id="sent" class="notice" hidden><strong>${esc(f.thanksTitle)}</strong> ${esc(f.thanksText)}</p>
<form id="order-form" name="order" method="POST" action="${base(lang)}/order/?sent=1" data-netlify="true" netlify-honeypot="bot-field"
  data-wa="${esc(cfg.contact.whatsapp)}" data-lang="${lang}">
  <input type="hidden" name="form-name" value="order">
  <input type="hidden" name="lang" value="${lang}">
  <p hidden><label>Don't fill this: <input name="bot-field"></label></p>
  <p class="muted">${esc(f.requiredNote)}</p>
  <label>${esc(f.name)} *<input name="name" required autocomplete="name"></label>
  <label>${esc(f.email)} *<input name="email" type="email" required autocomplete="email"></label>
  <label>${esc(f.phone)}<input name="phone" type="tel" autocomplete="tel"></label>
  <label>${esc(f.product)} *<select name="product" required><option value="">${esc(f.chooseProduct)}</option>${byCat}</select></label>
  <fieldset><legend>${esc(f.option)} *</legend>
    <label class="inline"><input type="radio" name="option" value="concierge" required> ${esc(t.options.concierge.name)}</label>
    <label class="inline"><input type="radio" name="option" value="steal"> ${esc(t.options.steal.name)}</label>
  </fieldset>
  <label>${esc(f.details)}<textarea name="details" rows="4"></textarea></label>
  <div data-concierge-only>
    <label>${esc(f.delivery)}<select name="delivery">${cfg.orders.deliveryMethods.map((d) => `<option value="${d.id}">${esc(d.label[lang])}</option>`).join('')}</select></label>
    <label>${esc(f.deliveryNote)}<textarea name="delivery_note" rows="2"></textarea></label>
    <label class="check"><input type="checkbox" name="consent_proof" required> <span>${esc(f.consentProof)}</span></label>
    <label class="check"><input type="checkbox" name="consent_no_returns" required> <span>${esc(f.consentNoReturns)}</span></label>
  </div>
  <label class="check"><input type="checkbox" name="consent_privacy" required> <span>${esc(f.consentPrivacy)} (<a href="${base(lang)}/privacy/">${esc(t.nav.privacy)}</a>)</span></label>
  <p><button class="btn" type="submit">${esc(f.submit)}</button>
  <button class="btn ghost" type="button" id="wa-btn">${esc(f.whatsapp)}</button></p>
</form>`;
  return layout({ lang, path: '/order/', title: `${f.title} – Steall`, description: f.intro, body });
}

function textPage(lang, key) {
  const t = copy[lang][key];
  const body = `<h1>${esc(t.title)}</h1><p class="notice">${esc(t.draftNotice)}</p>
${t.sections.map((s) => `<section><h2>${esc(s.h)}</h2>${s.p.map((x) => `<p>${esc(fill(x, { date: deadline(lang), email: cfg.contact.email }))}</p>`).join('')}</section>`).join('')}`;
  return layout({ lang, path: `/${key}/`, title: `${t.title} – Steall`, description: copy[lang].meta.description, body });
}

// ---------- assets ----------
function tokensCss() {
  const c = cfg.brand.colors, f = cfg.brand.fonts;
  return `/* GENERATED from steall.config.json – edit the config, not this file. */
:root{
${Object.entries(c).map(([k, v]) => `  --c-${k.replace(/[A-Z]/g, (m) => '-' + m.toLowerCase())}: ${v};`).join('\n')}
  --f-heading: ${f.heading};
  --f-body: ${f.body};
  --radius: ${cfg.brand.radius};
  --max: ${cfg.brand.maxWidth};
}`;
}

// ---------- build ----------
function build() {
  rmSync(DIST, { recursive: true, force: true });
  mkdirSync(DIST, { recursive: true });
  if (existsSync(join(ROOT, 'src/assets'))) cpSync(join(ROOT, 'src/assets'), join(DIST, 'assets'), { recursive: true });
  if (existsSync(join(ROOT, 'files'))) cpSync(join(ROOT, 'files'), join(DIST, 'files'), { recursive: true });
  writeFileSync(join(DIST, 'assets/tokens.css'), tokensCss());

  const urls = [];
  const add = (lang, path, html) => { write(`${lang}${path}index.html`, html); urls.push(`/${lang}${path}`); };
  for (const lang of LANGS) {
    add(lang, '/', home(lang));
    for (const c of categories) add(lang, `/category/${c.slug}/`, categoryPage(lang, c));
    for (const p of products) add(lang, `/product/${p.slug}/`, productPage(lang, p));
    add(lang, '/how-it-works/', howPage(lang));
    add(lang, '/order/', orderPage(lang));
    add(lang, '/terms/', textPage(lang, 'terms'));
    add(lang, '/privacy/', textPage(lang, 'privacy'));
  }

  // root: language redirect (Netlify redirects handle it first; this is the fallback)
  write('index.html', `<!doctype html><html lang="${cfg.site.defaultLang}"><head><meta charset="utf-8"><title>${esc(cfg.site.name)}</title>
<link rel="canonical" href="${cfg.site.url}/${cfg.site.defaultLang}/">
<script>var l=(navigator.language||'').slice(0,2)==='en'?'en':'${cfg.site.defaultLang}';location.replace('/'+l+'/');</script>
<meta http-equiv="refresh" content="0;url=/${cfg.site.defaultLang}/"></head><body><a href="/${cfg.site.defaultLang}/">Steall</a></body></html>`);
  write('404.html', layout({ lang: cfg.site.defaultLang, path: '/', title: copy[cfg.site.defaultLang].notFound.title, description: '', body: `<h1>${esc(copy[cfg.site.defaultLang].notFound.title)}</h1><p><a href="/${cfg.site.defaultLang}/">${esc(copy[cfg.site.defaultLang].notFound.home)}</a></p>` }));
  write('robots.txt', `User-agent: *\nAllow: /\nSitemap: ${cfg.site.url}/sitemap.xml\n`);
  write('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n${urls.map((u) => {
    const rest = u.replace(/^\/\w\w/, '');
    return `<url><loc>${cfg.site.url}${u}</loc>${LANGS.map((l) => `<xhtml:link rel="alternate" hreflang="${l}" href="${cfg.site.url}/${l}${rest}"/>`).join('')}</url>`;
  }).join('\n')}\n</urlset>\n`);
  console.log(`Built ${urls.length} pages -> dist/`);
}

// ---------- validation ----------
function validate() {
  const errs = [];
  const slugs = new Set(categories.map((c) => c.slug));
  const seen = new Set();
  for (const p of products) {
    if (seen.has(p.slug)) errs.push(`duplicate product slug: ${p.slug}`);
    seen.add(p.slug);
    if (!slugs.has(p.category)) errs.push(`${p.slug}: unknown category "${p.category}"`);
    for (const l of LANGS) if (!p.name?.[l] || !p.description?.[l]) errs.push(`${p.slug}: missing ${l} name/description`);
    if (p.concierge?.enabled && !cfg.orders.serviceFeeTiers.some((t) => t.id === p.concierge.serviceTier)) errs.push(`${p.slug}: unknown serviceTier`);
  }
  const keys = (o, pre = '') => Object.entries(o).flatMap(([k, v]) => (v && typeof v === 'object' && !Array.isArray(v) ? keys(v, pre + k + '.') : [pre + k]));
  const [a, ...rest] = LANGS.map((l) => new Set(keys(copy[l])));
  rest.forEach((s, i) => { for (const k of a) if (!s.has(k)) errs.push(`content/${LANGS[i + 1]}.json missing key ${k}`); for (const k of s) if (!a.has(k)) errs.push(`content/${LANGS[0]}.json missing key ${k}`); });
  if (errs.length) { console.error('Validation errors:\n- ' + errs.join('\n- ')); process.exit(1); }
}

validate();
build();

if (process.argv.includes('--serve')) {
  const { createServer } = await import('node:http');
  const types = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', xml: 'application/xml', txt: 'text/plain', png: 'image/png', jpg: 'image/jpeg', svg: 'image/svg+xml' };
  createServer((req, res) => {
    let p = decodeURIComponent(req.url.split('?')[0]);
    if (p.endsWith('/')) p += 'index.html';
    const f = join(DIST, p);
    if (!f.startsWith(DIST) || !existsSync(f)) { res.writeHead(404); return res.end('Not found'); }
    res.writeHead(200, { 'content-type': types[f.split('.').pop()] || 'application/octet-stream' });
    res.end(readFileSync(f));
  }).listen(8080, () => console.log('http://localhost:8080  (rebuild with: node build.mjs)'));
}
