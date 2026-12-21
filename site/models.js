const $ = selector => document.querySelector(selector);
const query = $('#find'), provider = $('#provider');
let catalog;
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
function providerCard(id, info) {
  const el = node('article'), head = node('div','','provider-head');
  const models = catalog.models.filter(m => m.provider === id);
  head.append(node('h3',info.name),node('small',`${models.length} routes`));
  const actions = node('div','','actions'), filter = node('button','Show models');
  filter.onclick = () => {
    query.value = ''; provider.value = id; render();
    $('#catalog').scrollIntoView();
  };
  actions.append(external(id === 'cloudflare-ai' ? 'Get token ↗' : 'Get key ↗',info.key,'primary'),filter);
  const detail = node('details');
  detail.append(node('summary','Base URL & setup'),node('code',info.base),node('p',info.note),copy('Copy base URL', info.base));
  const links = node('div','','links');
  links.append(external('Limits ↗',info.docs),external('9Router ↗',catalog.registry + id + '.js'));
  el.append(head,node('p',info.limit),links,actions,detail);
  return el;
}
function render() {
  if (!catalog) return;
  const results = catalog.models.filter(m => (!provider.value || m.provider === provider.value) &&
    (m.route + ' ' + catalog.providers[m.provider].name).toLowerCase().includes(query.value.trim().toLowerCase()));
  $('#count').textContent = results.length;
  $('#none').hidden = !!results.length;
  $('#routes').replaceChildren(...results.map(m => {
    const row = node('div','','route'), text = node('div'), actions = node('div','','actions');
    const tags = [catalog.providers[m.provider].name];
    if (m.context) tags.push(`${m.context.toLocaleString('en-US')} context`);
    if (m.tools) tags.push('Tool calling');
    if (m.vision) tags.push('Image input');
    text.append(node('code',m.route),node('p',tags.join(' · ')));
    actions.append(copy('Copy ID',m.id),copy('Copy route',m.route));
    row.append(text,actions);
    return row;
  }));
}
query.oninput = provider.onchange = render;
$('#reset').onclick = () => { query.value = provider.value = ''; render(); };
fetch('models.json').then(r => r.json()).then(data => {
  catalog = data;
  for (const [id,info] of Object.entries(data.providers)) {
    provider.add(new Option(info.name,id));
    $('#providers').append(providerCard(id, info));
  }
  $('#status').textContent = `OpenRouter ${data.stale ? 'refresh failed · last snapshot' : 'catalog'}: ${data.openRouterChecked || 'unavailable'} · Other providers reviewed: ${data.reviewed} · IDs omit the 9Router prefix; routes include it.`;
  render();
  if (location.hash === '#accounts') $('#accounts').scrollIntoView();
}).catch(() => $('#status').textContent = 'Could not load the model list. Reload or use the JSON link.');
