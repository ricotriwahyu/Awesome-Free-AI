'use strict';
const $ = selector => document.querySelector(selector);
const format = n => n == null ? '—' : n.toLocaleString('en-US');
const readable = status => ['catalog','auth'].includes(status);
const labels = {catalog:'Responded', auth:'Auth required', unreachable:'No response', limited:'Throttled', unexpected:'Unexpected', error:'HTTP error'};
function node(tag, text, cls = '') {
  const e = document.createElement(tag);
  e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}
function link(title, url) {
  const a = node('a',title); a.href = url; return a;
}
function median(times) {
  if (!times.length) return null;
  times.sort((a,b) => a-b);
  const i = Math.floor(times.length/2);
  return Math.round((times[i] + times[Math.floor((times.length-1)/2)])/2);
}
function estimate(m, q, input, output) {
  const size = input + output;
  if (m.context && size > m.context) return {count:0,reason:'Input and output exceed the listed context window.'};
  if (q.tpm && size > q.tpm) return {count:0,reason:'One request exceeds the listed tokens-per-minute limit.'};
  let count = q.requests;
  const notes = [];
  if (q.tokens) {
    count = Math.min(count,Math.floor(q.tokens/size));
    notes.push(`${format(q.tokens)} tokens/${q.period}`);
  }
  if (q.rpm) notes.push(`${q.rpm} requests/minute`);
  if (q.budget && m.rates) {
    const cost = (m.rates[0]*input + m.rates[1]*output)/1e6;
    if (!Number.isFinite(cost) || cost <= 0) return {count:null,reason:'No reliable cost estimate.'};
    count = Math.floor(q.budget/cost);
    notes.push(`${Number(cost.toPrecision(5))} ${q.unit}/request`, `${m.rates.join(' / ')} ${q.unit} per million input / output tokens`);
  }
  return {count,reason:notes.join(' · ')};
}
function dashboard(data,health) {
  const samples = health.samples, last = samples.at(-1);
  const providers = Object.entries(data.providers).map(([id,p]) => {
    const records = samples.map(s => ({at:s.at,...s.checks[id]})).filter(c => c.status);
    const good = records.filter(c => readable(c.status));
    return {id,p,records,latest:records.at(-1),median:median(good.map(c=>c.ms)),
      ratio:records.length ? good.length/records.length : null,
      free:data.models.filter(m=>m.provider === id && m.tier === 'free')};
  });
  const monitored = providers.filter(p=>p.latest);
  const recent = monitored.filter(p=>readable(p.latest.status));
  $('#sampleTime').textContent = last ? `Last check: ${last.at.slice(0,16).replace('T',' ')} UTC · ${samples.length} check ${samples.length === 1 ? 'round' : 'rounds'} in the past 7 days` : 'Waiting for the first probe.';
  if (last && Date.now()-Date.parse(last.at)>10800000) $('#sampleTime').append(' · Last check is over 3 hours old.');
  const metrics = [
    ['Reachable last check',`${recent.length} / ${monitored.length}`],
    ['Free-tier routes',data.models.filter(m=>m.tier==='free').length],
    ['Latest median',recent.length ? `${median(recent.map(p=>p.latest.ms))} ms` : '—'],
    ['Not monitored',providers.length-monitored.length],
  ];
  for (const [label,value] of metrics) {
    const metric = node('div','','metric'); metric.append(node('span',label),node('strong',value)); $('#metrics').append(metric);
  }
  for (const {p,id,latest} of providers) {
    const item = link(p.name,health.endpoints[id] || p.docs);
    item.append(node('span',latest ? `${labels[latest.status]} · ${latest.code || 'timeout'} · ${latest.ms} ms` : 'Not monitored',!latest ? '' : readable(latest.status) ? 'ok':'bad'));
    $('#checks').append(item);
  }
  for (const sample of [...samples].reverse()) {
    for (const [slug,check] of Object.entries(sample.checks)) {
      if (!readable(check.status)) $('#failures').append(node('p',`${sample.at.slice(0,16).replace('T',' ')} UTC · ${data.providers[slug]?.name || slug} · ${labels[check.status]} ${check.code || ''}`));
    }
  }
  if (!$('#failures').children.length) $('#failures').textContent = 'No failed checks in the recorded samples.';

  const select = $('#calcRoute'), input = $('#inputTokens'), output = $('#outputTokens');
  const options = data.models.filter(m => data.providers[m.provider].quota?.requests || m.rates);
  for (const m of options) select.add(new Option(m.route,m.route));
  const requested = new URLSearchParams(location.search).get('route');
  if (options.some(m=>m.route===requested)) select.value = requested;
  function refresh() {
    const valid = input.checkValidity() && output.checkValidity();
    const calc = m => estimate(m,data.providers[m.provider].quota,input.valueAsNumber,output.valueAsNumber);
    const result = $('#estimate');
    result.replaceChildren();
    if (!valid) result.textContent = 'Enter whole token counts between 1 and 10,000,000.';
    else {
      const m = options[select.selectedIndex], p = data.providers[m.provider], prediction = calc(m);
      result.append(node('strong',`${format(prediction.count)} requests / ${p.quota.period}`),
        node('div',prediction.reason),node('div',p.limit),link('Check plan terms ↗',p.docs));
      if (data.feeds[m.provider]?.stale) result.append(node('div','This estimate uses a cached rate.','bad'));
    }
    const rows = providers.filter(x=>x.free.length);
    for (const x of rows) {
      const best = valid && x.p.quota?.period === 'day' ? x.free.map(m=>({m,...calc(m)})).filter(r=>r.count != null).sort((a,b)=>b.count-a.count)[0] : null;
      x.quota = best?.count; x.example = best?.m.route;
    }
    const rank = $('#rank').value;
    const score = x => ({latency:x.median==null ? -Infinity : -x.median, availability:x.ratio ?? -1, routes:x.free.length, quota:x.quota ?? -1})[rank];
    rows.sort((a,b) => score(b)-score(a) || (a.median ?? Infinity)-(b.median ?? Infinity));
    $('#leaders').replaceChildren(...rows.map((x,i) => {
      const row = node('tr');
      const unranked = (rank === 'quota' && x.quota == null) || (rank === 'availability' && x.ratio == null) || (rank === 'latency' && x.median == null);
      row.insertCell().append(link(`${unranked ? '—' : (i+1)+'.'} ${x.p.name}`,`models.html?tier=free&provider=${x.id}`));
      const state = row.insertCell();
      state.textContent = x.latest ? labels[x.latest.status] : 'Not monitored';
      state.className = x.latest ? (readable(x.latest.status) ? 'ok':'bad') : '';
      const bars = node('div','','bars');
      for (const r of x.records.slice(-24)) {
        const b = node('span','',readable(r.status) ? 'ok':'bad');
        b.title = `${r.at} · ${labels[r.status]} · ${r.ms} ms`; bars.append(b);
      }
      row.insertCell().append(bars);
      row.insertCell().textContent = x.ratio == null ? '—' : `${(x.ratio*100).toFixed(1)}% (${x.records.length})`;
      row.insertCell().textContent = x.median == null ? '—' : `${x.median} ms`;
      row.insertCell().textContent = x.free.length;
      const example = row.insertCell();
      if (x.example) {
        const button = node('button',format(x.quota)+' ↓'); button.title = x.example;
        button.onclick = () => { select.value = x.example; refresh(); location.hash = 'calculator'; $('#calculator').scrollIntoView(); };
        example.append(button);
      } else example.textContent = '—';
      return row;
    }));
  }
  input.oninput = output.oninput = select.onchange = $('#rank').onchange = refresh;
  refresh();
}

function showChanges(changes) {
  const additions = changes.filter(e=>e.to==='free' && e.from!=='free');
  $('#newCount').textContent = additions.length;
  function eventRow(e, added) {
    const line = node('div','','event');
    line.append(node('time',e.at.slice(0,10)),added ? link(e.route,'models.html?q='+encodeURIComponent(e.route)) : node('code',e.route));
    line.append(node('span',e.note || (added ? (e.from ? 'Now free' : 'Added to catalog') : e.to ? `${e.from} → ${e.to}` : 'Removed from catalog')));
    return line;
  }
  function show(count) {
    $('#newList').replaceChildren(...additions.slice(0,count).map(e=>eventRow(e,true)));
    $('#showAll').hidden = additions.length <= count;
  }
  show(8);
  $('#showAll').onclick = () => show(additions.length);
  if (!additions.length) $('#newList').textContent = 'No new free listings since tracking began.';
  const removals = changes.filter(e=>e.note || (e.from && e.from !== e.to && e.to!=='free'));
  for (const e of removals) $('#removedList').append(eventRow(e,false));
}

async function load(name) {
  const response = await fetch(name+'.json');
  if (!response.ok) throw new Error(name);
  return response.json();
}
Promise.all([load('models'),load('health'),load('changes')]).then(([data,health,changes])=>{
  dashboard(data,health); showChanges(changes);
  $('#notice').hidden = true;
  if (['#health','#calculator','#changes','#graveyard','#alerts'].includes(location.hash)) $(location.hash).scrollIntoView();
}).catch(()=>$('#notice').textContent='Could not load all data. Please refresh the page.');
