function workbench(title, ...children) {
  $('#workTitle').textContent = title;
  $('#workContent').replaceChildren(...children);
  $('#workbench').showModal();
}

function compareModels(items) {
  const scroll = node('div','','tableWrap'), table = node('table');
  const fields = {
    'Route': m => m.route,
    'Provider': (m,p) => p.name,
    'Access': m => tiers[m.tier],
    'Card required': (m,p) => p.card,
    'Context': m => m.context ? m.context.toLocaleString('en-US') + ' tokens' : 'Not listed',
    'Tool calling': m => m.tools ? 'Listed' : 'Not confirmed',
    'Image input': m => m.vision ? 'Listed' : 'Not confirmed',
    'Reasoning': m => m.reasoning ? 'Listed' : 'Not confirmed',
    'Allowance': (m,p) => p.limit,
    'Input / output per 1M tokens': (m,p) => m.rates ? `${m.rates.join(' / ')} ${p.quota.unit}` : 'See plan terms',
    'Plan details': (m,p) => external('Source ↗',p.docs),
  };
  for (const [name, get] of Object.entries(fields)) {
    const row = table.insertRow();
    row.append(node('th',name));
    for (const m of items) row.insertCell().append(get(m,catalog.providers[m.provider]));
  }
  scroll.append(table);
  workbench('Compare models',scroll);
}

function clientConfig(m, client, viaRouter) {
  const p = catalog.providers[m.provider];
  const base = viaRouter ? 'http://localhost:20128/v1' : p.base;
  const id = viaRouter ? m.route : m.id;
  const env = viaRouter ? 'NINEROUTER_API_KEY' : m.provider.replaceAll('-','_').toUpperCase() + '_API_KEY';
  const local = !viaRouter && !p.key;
  const key = local ? 'ollama' : env;
  if (client === 'OpenCode') {
    const provider = {package:'@opencode/ai/providers/openai-compatible', settings:{baseURL:base}, models:{selected:{modelID:id}}};
    if (local) provider.settings.apiKey = 'ollama'; else provider.env = [env];
    return ['opencode.json',JSON.stringify({$schema:'https://opencode.ai/config.json',model:'aihub/selected',providers:{aihub:provider}},null,2)];
  }
  if (client === 'Continue') {
    const secret = local ? 'ollama' : '${{ secrets.' + env + ' }}';
    return ['config.yaml', `name: Awesome Free AI\nversion: 1.0.0\nschema: v1\nmodels:\n  - name: ${JSON.stringify(m.id)}\n    provider: openai\n    model: ${JSON.stringify(id)}\n    apiBase: ${JSON.stringify(base)}\n    apiKey: ${secret}`];
  }
  if (client === '9Router') {
    return ['9router-setup.txt',`Providers: ${p.custom ? 'OpenAI Compatible / Chat' : p.name}\nProvider base URL (for custom Chat): ${p.base}\nPrefix: ${p.prefix || m.provider}\nModel ID: ${m.id}\n${p.key ? 'Credential: your provider key in the dashboard' : 'Pull this model locally in Ollama'}\n\nClient base URL: http://localhost:20128/v1\nClient model: ${m.route}\nClient credential: your own 9Router key\n\n${p.note}`];
  }
  return [client.toLowerCase().replace(' ','-')+'-settings.txt',`${client} settings\nAPI Provider: OpenAI Compatible\nBase URL: ${base}\nModel ID: ${id}\nAPI Key: ${local ? key : 'enter the value of ' + key + ' in settings'}`];
}

function configure(m) {
  const p = catalog.providers[m.provider];
  const fields = node('div','','configFields'), client = node('select'), connection = node('select');
  client.setAttribute('aria-label','Client'); connection.setAttribute('aria-label','Connection');
  for (const name of ['9Router','OpenCode','Continue','Cline','Roo Code']) client.add(new Option(name,name));
  connection.add(new Option('Via 9Router','router')); connection.add(new Option('Direct provider','direct'));
  fields.append(client, connection);
  const preview = node('pre'), buttons = node('div','','actions'), help = node('p');
  function regenerate() {
    connection.hidden = client.value === '9Router';
    const via = connection.hidden || connection.value === 'router';
    const [filename, text] = clientConfig(m,client.value,via);
    preview.textContent = text;
    help.textContent = 'No secrets are included. ' + ({
      'OpenCode':'Merge the provider into opencode.json and set the indicated environment variable.',
      'Continue':'Merge the model into config.yaml and set the named Continue secret.',
      '9Router':'Use these fields in the dashboard. This is a setup sheet, not an import file.',
    }[client.value] || 'Copy these fields into the client’s provider settings.');
    if (!via && m.provider === 'cloudflare-ai') help.textContent += ' Replace {accountId} with your Cloudflare account ID.';
    if (!via && !p.key) help.textContent = 'Use your local Ollama server. The placeholder key is ignored.';
    const download = node('a','Download ' + filename,'primary');
    download.download = filename; download.href = 'data:text/plain;charset=utf-8,' + encodeURIComponent(text+'\n');
    buttons.replaceChildren(keyLink(m.provider,p),download,copy('Copy settings',text));
  }
  client.onchange = connection.onchange = regenerate;
  regenerate();
  workbench('Configure a client',node('p',m.route),fields,help,preview,buttons);
}
