const $ = selector => document.querySelector(selector);
const query = $('#find'), feature = $('#feature');
const tiers = {free:'Free tier', monthly:'Monthly credits', evaluation:'Evaluation', trial:'One-time trials', local:'Local', all:'All routes'};
const params = new URLSearchParams(location.search);
let catalog, provider = params.get('provider') || '', tier = params.get('tier'), limit = 20;
const symbols = {
  openrouter:['OR','#ccaaff','openrouter'], groq:['GQ','#ff8966'], gemini:['GE','#86baff','googlegemini'],
  'cloudflare-ai':['CF','#ffa15a','cloudflare'], 'kilo-gateway':['KG','#f4e276'], nvidia:['NV','#a8d85c'],
  'zai-free':['Z','#efeff5'], 'vercel-ai-gateway':['V','#eeeef5'], 'cohere-chat':['CO','#81dfc4'],
  cerebras:['CE','#ffab6e'], siliconflow:['SF','#c8aafa'], 'ollama-local':['OL','#eeeeff','ollama'],
};
function badge(id) {
  const [letters,color,slug] = symbols[id] || ['AI','#c3a1ff'];
  const icon = node('span', slug ? '' : letters, 'badge');
  icon.setAttribute('aria-hidden','true');
  icon.style.color = color;
  if (slug) {
    icon.style.setProperty('--glyph', `url(assets/${slug}.svg)`);
    icon.append(node('span'));
  }
  return icon;
}
function node(tag, text, cls = '') {
  const el = document.createElement(tag);
  el.className = cls;
  el.textContent = text || '';
  return el;
}
function external(label, url, cls = '') {
  const a = node('a', label, cls);
  a.href = url; a.target = '_blank'; a.rel = 'noopener noreferrer';
  return a;
}
function copy(label, value) {
  const b = node('button', label);
  b.title = value;
  b.setAttribute('aria-label', `${label}: ${value}`);
  b.onclick = async () => {
    try {
      await navigator.clipboard.writeText(value);
      b.textContent = 'Copied!';
      setTimeout(() => b.textContent = label, 1600);
    } catch {
      window.prompt('Copy this public value:', value);
    }
  };
  return b;
}
function keyLink(id, info) {
  if (!info.key) return external('Install ↗','https://ollama.com/download','primary');
  return external(id === 'cloudflare-ai' ? 'Get token ↗' : 'Get key ↗',info.key,'primary');
}
function providerCard(id, info) {
  const el = node('article'), head = node('div','','provider-head');
  const prefix = info.prefix || id;
  head.append(badge(id),node('h3',info.name),node('small',info.custom ? 'Custom Chat' : 'Built-in'),keyLink(id, info));
  const actions = node('div','','actions');
  actions.append(node('code',info.base),copy('Copy base URL',info.base),copy(`Prefix: ${prefix}`,prefix));
  const links = node('div','','links');
  links.append(external('Limits ↗',info.docs));
  if (!info.custom) links.append(external('9Router ↗',catalog.registry + id + '.js'));
  const feed = catalog.feeds[id];
  if (feed) links.append(external(`Catalog · ${feed.checked || 'unavailable'} ↗`,feed.url));
  else links.append(node('span',`Reviewed ${catalog.reviewed}`));
  el.append(head,node('p',info.limit),node('p',info.note),actions,links);
  return el;
}
function choose(id) {
  provider = id;
  query.value = feature.value = '';
  if (id && tier !== 'all' && !catalog.models.some(m => m.provider === id && m.tier === tier)) tier = catalog.providers[id].tier || 'free';
  render();
  if (id && ($('#catalog').getBoundingClientRect().top < 0 || innerWidth < 851)) $('#catalog').scrollIntoView();
}
function render(more = false) {
  if (!catalog) return;
  limit = more ? limit + 20 : 20;
  const state = new URLSearchParams();
  if (tier !== 'free' || provider) state.set('tier',tier);
  if (provider) state.set('provider',provider);
  if (feature.value) state.set('feature',feature.value);
  if (query.value.trim()) state.set('q',query.value.trim());
  history.replaceState(null,'',location.pathname + (state.size ? '?' + state : '') + location.hash);
  for (const button of $('#tiers').children) button.setAttribute('aria-pressed',button.value === tier);
  const byTier = catalog.models.filter(m => tier === 'all' || tier === m.tier);
  for (const b of $('#providers').children) {
    const count = b.value ? byTier.filter(m => m.provider === b.value).length : byTier.length;
    b.querySelector('small').textContent = count || (b.value ? tiers[catalog.providers[b.value].tier || 'free'] : '0');
    b.setAttribute('aria-pressed',provider === b.value);
  }
  const results = byTier.filter(m => (!provider || m.provider === provider) &&
    (!feature.value || (feature.value === 'long' ? m.context >= 128000 : m[feature.value])) &&
    (m.route + ' ' + catalog.providers[m.provider].name).toLowerCase().includes(query.value.trim().toLowerCase()));
  if (!provider) {
    const order = Object.keys(catalog.providers), positions = new Map();
    const rank = new Map();
    for (const m of results) {
      const n = positions.get(m.provider) || 0;
      rank.set(m,n * order.length + order.indexOf(m.provider));
      positions.set(m.provider,n + 1);
    }
    results.sort((a,b) => rank.get(a) - rank.get(b));
  }
  $('#count').textContent = results.length;
  $('#providerInfo').replaceChildren(...(provider ? [providerCard(provider, catalog.providers[provider])] : []));
  $('#none').hidden = !!results.length;
  $('#more').hidden = results.length <= limit;
  $('#more').textContent = `Show ${Math.min(20,Math.max(0,results.length-limit))} more · ${Math.max(0,results.length-limit)} remaining`;
  $('#routes').replaceChildren(...results.slice(0,limit).map(m => {
    const row = node('div','','route'), text = node('div'), actions = node('div','','actions');
    const info = catalog.providers[m.provider], label = node('p'), name = node('button',info.name);
    name.onclick = () => choose(m.provider);
    label.append(name,node('small',tiers[m.tier],m.tier));
    const tags = [];
    if (info.custom) tags.push('Custom prefix');
    if (m.context) tags.push(`${m.context.toLocaleString('en-US')} context`);
    if (m.tools) tags.push('Tool calling');
    if (m.vision) tags.push('Image input');
    if (catalog.feeds[m.provider]?.stale) tags.push('Cached · check availability');
    label.append(tags.join(' · '));
    text.append(node('code',m.route),label);
    actions.append(keyLink(m.provider, info),copy('Copy ID',m.id),copy('Copy route',m.route));
    row.append(text,actions);
    return row;
  }));
}
query.oninput = feature.onchange = () => render();
$('#more').onclick = () => render(true);
$('#reset').onclick = () => { tier = 'free'; choose(''); };
fetch('models.json').then(r => r.json()).then(data => {
  catalog = data;
  if (!Object.hasOwn(data.providers,provider)) provider = '';
  if (!Object.hasOwn(tiers,tier)) tier = provider ? 'all' : 'free';
  query.value = params.get('q') || '';
  if (['long','tools','vision'].includes(params.get('feature'))) feature.value = params.get('feature');
  $('#total').textContent = `${data.models.length} routes · ${Object.keys(data.providers).length} providers`;
  for (const [id,label] of Object.entries(tiers)) {
    const b = node('button',label); b.value = id;
    b.append(node('small',String(data.models.filter(m => id === 'all' || m.tier === id).length)));
    b.onclick = () => { tier = id; choose(''); };
    $('#tiers').append(b);
  }
  for (const [id,info] of Object.entries({'':{name:'All providers'},...data.providers})) {
    const b = node('button',info.name); b.value = id;
    if (id) b.prepend(badge(id));
    b.append(node('small')); b.onclick = () => choose(id);
    $('#providers').append(b);
  }
  $('#status').textContent = `Choose a provider for setup and limits. Routes include the 9Router prefix. Capabilities are shown only when documented.`;
  const stale = Object.keys(data.feeds).filter(id => data.feeds[id].stale);
  if (stale.length) $('#status').append(node('strong', ' Refresh failed: ' + stale.map(id => data.providers[id].name).join(', ')));
  render();
  if (['#accounts','#setup','#catalog'].includes(location.hash)) $(location.hash).scrollIntoView();
}).catch(() => $('#status').textContent = 'Could not load the model list. Reload or use the JSON link.');
