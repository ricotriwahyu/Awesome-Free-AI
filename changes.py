"""Track directory changes, not inferred release dates or provider outages."""
import hashlib
import json
from datetime import UTC, datetime
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import urlencode
from xml.etree import ElementTree as ET

SITE = Path('site')
PENDING = Path('.new-routes.json')
HOME = 'https://ricotriwahyu.github.io/Awesome-Free-AI/'


def diff(old, new):
    before = {m['route']: m for m in old['models']}
    after = {m['route']: m for m in new['models']}
    events = []
    for route in sorted(before.keys() | after.keys()):
        a, b = before.get(route), after.get(route)
        provider = (b or a)['provider']
        if new.get('feeds', {}).get(provider, {}).get('stale'):
            continue
        if not a or not b or a['tier'] != b['tier']:
            events.append({'route': route, 'provider': provider, 'from': a and a['tier'], 'to': b and b['tier']})
        elif a.get('rates') and b.get('rates') and a['rates'] != b['rates']:
            events.append({'route': route, 'provider': provider, 'from': a['tier'], 'to': b['tier'],
                           'note': f"Rates per million input/output tokens: {a['rates']} → {b['rates']}"})
    for slug, info in new['providers'].items():
        prior = old['providers'].get(slug)
        if prior and prior['limit'] != info['limit']:
            events.append({'provider':slug, 'route':info['name'], 'note':prior['limit'] + ' → ' + info['limit']})
    return events


def record(previous, data, stamp=None):
    stamp = stamp or datetime.now(UTC).isoformat(timespec='seconds')
    path = SITE / 'changes.json'
    history = json.loads(path.read_text(encoding='utf-8')) if path.exists() else []
    events = diff(previous, data) if previous else []
    for event in events:
        event['at'] = stamp
    history = (events + history)[:2000]
    path.write_text(json.dumps(history, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    root = ET.Element('rss',version='2.0')
    channel = ET.SubElement(root,'channel')
    ET.SubElement(channel,'title').text = 'Awesome Free AI · New free routes'
    ET.SubElement(channel,'link').text = HOME + 'insights.html#changes'
    ET.SubElement(channel,'description').text = 'Newly listed or newly free routes in the directory.'
    for event in [e for e in history if e.get('to') == 'free' and e.get('from') != 'free'][:100]:
        item = ET.SubElement(channel, 'item')
        ET.SubElement(item,'title').text = 'Free tier: ' + event['route']
        ET.SubElement(item,'link').text = HOME + 'models.html?' + urlencode({'q': event['route']})
        ET.SubElement(item,'pubDate').text = format_datetime(datetime.fromisoformat(event['at']))
        ET.SubElement(item,'guid',isPermaLink='false').text = hashlib.sha256((event['at']+event['route']).encode()).hexdigest()
    ET.ElementTree(root).write(SITE / 'alerts.xml', encoding='utf-8', xml_declaration=True)
    fresh = [e['route'] for e in events if e.get('to') == 'free' and e.get('from') != 'free']
    PENDING.write_text(json.dumps(fresh), encoding='utf-8')
