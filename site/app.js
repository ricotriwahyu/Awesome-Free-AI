'use strict';
const $ = selector => document.querySelector(selector);
const paths = {
  Video: 'M3 5h12v14H3zM15 10l6-4v12l-6-4',
  Music: 'M9 18V6l12-3v12M9 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0M21 15a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  Research: 'M3 5q4-2 9 1 5-3 9-1v14q-4-2-9 1-5-3-9-1zM12 6v14',
  Translation: 'M3 6h12M9 3v3M5 9l6 7m2-10q-1 7-10 12M13 21l4-11 4 11m-6-4h4',
  Agents: 'M12 3v4M3 7h18v13H3zM8 12v2m8-2v2M9 17h6',
  'Vector stores': 'M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0',
  Vision: 'M2 12q10-15 20 0-10 15-20 0M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  Evaluation: 'M3 3v18h18M8 16v-6m5 6V5m5 11v-4',
  brand: 'M10 3Q10 12 1 13Q10 14 10 23Q11 14 20 13Q11 12 10 3zM19 2v6m-3-3h6',
  Assistants: 'M4 4h16v13H9l-5 4zM8 9h8m-8 4h4',
  'Model APIs': 'M9 3H5v18h4M15 3h4v18h-4M9 12h6',
  'Local models': 'M3 4h18v13H3zM12 17v4M8 21h8',
  Coding: 'm7 7-5 5 5 5M17 7l5 5-5 5M14 4l-4 16',
  Images: 'M3 3h18v18H3zM3 17l6-6 4 4 3-3 5 5M15 7h1v1h-1z',
  Writing: 'M4 17 17 4l3 3-13 13H4zM13 20h7',
  Audio: 'M3 9v6m4-9v12m5-15v18m5-14v10m4-7v4',
  Documents: 'M5 3h10l4 4v14H5zM9 11h6m-6 4h6',
  bookmark: 'M6 3h12a1 1 0 0 1 1 1v17l-7-5-7 5V4a1 1 0 0 1 1-1z',
  plus: 'M5 12h14M12 5v14', external: 'M6 18 18 6M7 6h11v11',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',
  sort: 'M3 6h18M3 12h13M3 18h8', down: 'm6 9 6 6 6-6',
  tune: 'M3 7h4m4 0h10M3 17h10m4 0h4M7 5h4v4H7zM13 15h4v4h-4z',
  download: 'M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  Hosting: 'M7 18a5 5 0 1 1 0-10 6 6 0 0 1 12 2 4 4 0 0 1 0 8z',
  Databases: 'M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0v12a8 3 0 0 0 16 0V6M4 12a8 3 0 0 0 16 0',
  Compute: 'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m14 0h3M2 15h3m14 0h3',
  'AI & ML': 'm10 4 2 6 6 2-6 2-2 6-2-6-6-2 6-2zM19 2v6m-3-3h6M19 17v5m-2.5-2.5h5',
  'Dev tools': 'm7 7-5 5 5 5M17 7l5 5-5 5M14 4l-4 16',
  Email: 'M3 5h18v14H3zM3 6l9 7 9-7', Monitoring: 'M2 12h5l3-9 4 18 3-9h5',
  Design: 'm4 4 13 3 4 9-5 5-9-4zM4 4l8 8m-1 1a2 2 0 1 0 4 0 2 2 0 1 0-4 0',
  Storage: 'M3 4h18v6H3zM3 14h18v6H3zM6 7h1m-1 10h1',
  Networking: 'M12 7V3m0 4 8 12H4zM4 17v4m16-4v4',
  Learning: 'M2 5q5-2 10 1 5-3 10-1v14q-5-2-10 1-5-3-10-1zM12 6v14',
  limit: 'M3 18a10 10 0 1 1 18 0H3zm9-4 5-5',
};
function icon(name) {
  if (name === 'github') return '<img width="18" height="18" src="assets/github.svg" style="filter:invert(1)" alt="">';
  return `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${name === 'brand' ? 2.5 : 1.7}" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name] || paths['AI & ML']}"/></svg>`;
}
document.querySelectorAll('[data-i]').forEach(el => el.innerHTML = icon(el.dataset.i));
function el(tag, cls, text) {
  const node = document.createElement(tag);
  node.className = cls;
  if (text != null) node.textContent = text;
  return node;
}
const key = `saved:${document.body.dataset.brand}`;
let saved = new Set();
try { saved = new Set(JSON.parse(localStorage.getItem(key) || '[]')); } catch {}
let data, category = '', onlySaved = false;
const sort = $('#order'), query = $('#query'), grid = $('#grid');
const filters = {
  'No credit card': r => r.card === 'No',
  'Open source': r => r.model === 'Open source',
  'Hide one-time offers': r => !r.oneTime,
  'Link reachable': r => r.status >= 200 && r.status < 300,
  'Needs review': r => [404, 410].includes(r.status),
};
const access = {all:'All access', hosted:'Hosted', offline:'Offline after setup', freeApi:'Free API', bringModel:'Bring a model'};
const requested = new URLSearchParams(location.search).get('filter');
let mode = Object.hasOwn(access, requested) ? requested : 'all';
function setMode(value) {
  mode = value;
  history.replaceState(null, '', location.pathname + (value === 'all' ? '' : '?filter=' + value));
  render();
}
for (const [value, label] of Object.entries(access)) {
  const b = el('button','',label); b.value = value;
  b.onclick = () => setMode(value);
  $('#quick').append(b);
}
for (const label of Object.keys(filters)) {
  const opt = el('label', '', label), box = el('input', '');
  box.type = 'checkbox'; box.value = label; box.onchange = render;
  opt.prepend(box); $('#options').append(opt);
}
function logo(r) {
  const box = el('div', 'logo');
  box.style.setProperty('--logo', `#${r.color}`);
  if (r.icon) {
    box.style.setProperty('--icon', `url(assets/${r.icon}.svg)`);
    box.append(el('span', ''));
  } else box.textContent = r.name[0];
  return box;
}
function details(r) {
  const title = el('h2', '', r.name), facts = el('dl', ''), link = el('a', 'primary', 'View official source ↗');
  title.id = 'detail-title'; link.href = r.url; link.target = '_blank'; link.rel = 'noopener';
  const status = !r.checked ? 'Not checked' : r.status >= 200 && r.status < 300 ? 'Reachable' : [404,410].includes(r.status) ? 'Missing · needs review' : 'Unconfirmed';
  for (const [k,v] of Object.entries({'Free limit':r.limit, 'Card':r.card, 'Type':r.model, 'Reviewed':r.reviewed, 'Link check':`${status} ${r.checked || ''}`, 'Added':r.added})) {
    facts.append(el('dt', '', k), el('dd', '', v));
  }
  const notes = [];
  if (r.offline) notes.push('Works locally after downloading the required models or language files.');
  if (r.bringModel) notes.push('Supply your own model or inference endpoint. Hosted providers may charge separately.');
  if (r.freeApi) notes.push('Includes a free API allowance. Account and rate limits apply.');
  if (r.oneTime) notes.push('These free credits do not renew.');
  $('#detail').replaceChildren(logo(r), title, el('p', '', r.description), facts, ...notes.map(n => el('p','note',n)), link);
  $('dialog').showModal();
}
function card(r) {
  const article = el('article',''), top = el('div','cardtop'), save = el('button','save');
  save.innerHTML = icon('bookmark');
  save.setAttribute('aria-label', `Save ${r.name}`);
  save.setAttribute('aria-pressed', saved.has(r.name));
  save.onclick = () => {
    if (saved.has(r.name)) saved.delete(r.name); else saved.add(r.name);
    try { localStorage.setItem(key, JSON.stringify([...saved])); } catch {}
    if (onlySaved) render();
    else { save.setAttribute('aria-pressed', saved.has(r.name)); $('#saved small').textContent = saved.size; }
  };
  top.append(logo(r), el('span','tag',r.category), save);
  const title = el('button', 'title', r.name), limit = el('div','limit', r.limit);
  title.insertAdjacentHTML('beforeend', icon('external')); title.onclick = () => details(r);
  limit.insertAdjacentHTML('afterbegin', icon('limit'));
  const tags = [r.model];
  if (r.offline) tags.push('Offline');
  if (r.bringModel) tags.push('Bring a model');
  if (r.freeApi) tags.push('Free API');
  if (r.oneTime) tags.push('One-time');
  article.append(top, title, el('p','',r.description), limit, el('span','access',tags.join('  ·  ')));
  return article;
}
function render() {
  if (!data) return;
  const terms = query.value.toLowerCase().trim().split(/\s+/);
  const active = [...document.querySelectorAll('#options :checked')].map(box => filters[box.value]);
  $('#filters').classList.toggle('applied', !!active.length);
  $('#saved small').textContent = saved.size;
  $('#saved').classList.toggle('active', onlySaved);
  $('#explore').classList.toggle('active', !onlySaved);
  for (const b of $('#quick').children) b.setAttribute('aria-pressed', b.value === mode);
  const matchesMode = r => mode === 'all' || (mode === 'hosted' ? r.model === 'Hosted' : r[mode]);
  const rows = data.items.filter(r => matchesMode(r) && (!onlySaved || saved.has(r.name)) && active.every(fn => fn(r)) &&
    terms.every(t => [r.name,r.category,r.description,r.limit,r.model].join(' ').toLowerCase().includes(t)));
  const cats = [...new Set(data.items.map(r => r.category))];
  const catsEl = $('#categories');
  if (!catsEl.children.length) {
    for (const name of ['', ...cats]) {
      const button = el('button','', name || 'All tools');
      button.insertAdjacentHTML('afterbegin', icon(name || 'grid'));
      button.append(el('small','')); button.dataset.category = name;
      button.onclick = () => { category = name; render(); };
      catsEl.append(button);
    }
  }
  for (const button of catsEl.children) {
    const name = button.dataset.category;
    button.querySelector('small').textContent = name ? rows.filter(r => r.category === name).length : rows.length;
    button.classList.toggle('selected', category === name);
    button.setAttribute('aria-pressed', category === name);
  }
  const visible = rows.filter(r => !category || r.category === category);
  if (sort.value === 'Name A–Z') visible.sort((a,b) => a.name.localeCompare(b.name));
  if (sort.value === 'Newest') visible.sort((a,b) => b.added.localeCompare(a.added));
  if (sort.value === 'Last reviewed') visible.sort((a,b) => b.reviewed.localeCompare(a.reviewed));
  $('#heading').textContent = category || (onlySaved ? 'Saved tools' : 'All tools');
  $('#count').textContent = visible.length;
  $('#empty').hidden = !!visible.length;
  grid.replaceChildren(...visible.map(card));
}
$('#filters').onclick = () => {
  $('#options').hidden = !$('#options').hidden;
  $('#filters').setAttribute('aria-expanded', !$('#options').hidden);
};
function reset(showSaved) {
  onlySaved = showSaved; category = ''; query.value = ''; sort.selectedIndex = 0;
  document.querySelectorAll('#options input').forEach(box => box.checked = false);
  setMode('all');
}
$('#saved').onclick = () => reset(true);
$('#explore').onclick = $('#reset').onclick = () => reset(false);
query.oninput = sort.onchange = render;
document.addEventListener('keydown', e => {
  if (e.key === '/' && !e.ctrlKey && !e.metaKey && !$('dialog').open && document.activeElement !== query) {
    e.preventDefault(); query.focus();
  }
});
fetch('resources.json').then(r => r.json()).then(result => {
  data = result;
  saved = new Set(data.items.filter(r => saved.has(r.name)).map(r => r.name));
  $('#freshness').textContent = `Updated ${data.date} UTC · Limits reviewed manually · Links checked daily`;
  if (data.removed.length) {
    const archive = el('details',''); archive.append(el('summary','','Removed listings'));
    data.removed.forEach(r => archive.append(el('p','',`${r.name} · ${r.removed}`)));
    $('main').append(archive);
  }
  render();
}).catch(() => grid.textContent = 'Could not load tools. Reload the page or download the CSV.');
