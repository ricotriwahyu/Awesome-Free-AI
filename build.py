"""Validate the curated directory and publish searchable, portable snapshots."""

import csv
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

SITE = Path('site')
CONFIG = json.loads(Path('config.json').read_text(encoding='utf-8'))
REPO = CONFIG['repo']
HOME = f'https://ricotriwahyu.github.io/{REPO}/'
GIT = f'https://github.com/ricotriwahyu/{REPO}'
TODAY = datetime.now(UTC).date().isoformat()


def probe(url):
    try:
        req = Request(url, headers={'User-Agent': f'{REPO} link checker (+{GIT})'})
        with urlopen(req, timeout=12) as response:
            return response.status
    except HTTPError as exc:
        return exc.code
    except (OSError, HTTPException, ValueError):
        return 0


def read_rows():
    with open('resources.tsv', encoding='utf-8', newline='') as source:
        rows = list(csv.DictReader(source, delimiter='\t'))
    if not rows or len({r['name'].casefold() for r in rows}) != len(rows):
        raise ValueError('Directory must contain unique entries')
    for r in rows:
        url = urlsplit(r['url'])
        if (None in r or not all(r.values()) or url.scheme != 'https' or not url.hostname
                or url.username or not re.fullmatch('[a-z0-9-]+', r['icon'])
                or not re.fullmatch('[a-fA-F0-9]{6}', r['color'])
                or r['card'] not in {'No', 'Unknown', 'Required'}
                or date.fromisoformat(r['reviewed']).isoformat() > TODAY
                or any(v.startswith(('=', '+', '-', '@')) for v in r.values())):
            raise ValueError(f'Invalid entry: {r["name"]}')
        if not (SITE / 'assets' / (r['icon'] + '.svg')).exists():
            r['icon'] = ''
    return rows


def refresh(rows, previous, online):
    history = {r['url']: r for r in previous.get('items', [])}
    if online:
        with ThreadPoolExecutor(6) as pool:
            codes = list(pool.map(probe, [r['url'] for r in rows]))
        if not any(200 <= c < 300 for c in codes):
            raise RuntimeError('All sources unreachable; keeping previous export')
    for i, row in enumerate(rows):
        old = history.get(row['url'], {})
        row['added'] = old.get('added', TODAY)
        row['status'] = codes[i] if online else old.get('status')
        row['checked'] = TODAY if online else old.get('checked')
        row['lastReachable'] = (TODAY if online and 200 <= codes[i] < 300 else old.get('lastReachable'))
        if row['status'] in (404, 410):
            print('::warning::Review missing link:', row['url'])
    return rows


def publish(rows, previous):
    removed = {r['name']: r for r in previous.get('removed', [])}
    for item in previous.get('items', []):
        removed.setdefault(item['name'], {'name': item['name'], 'removed': TODAY})
    for item in rows:
        removed.pop(item['name'], None)
    data = {'date': TODAY, 'items': rows, 'removed': list(removed.values())}
    (SITE / 'resources.json').write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    with (SITE / 'resources.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    categories = sorted({item['category'] for item in rows})
    lines = [f'# {CONFIG["brand"]}', '', CONFIG['intro'], '',
             f'**[Browse the directory]({HOME})** · [JSON](site/resources.json) · [CSV](site/resources.csv) · [Suggest a tool]({GIT}/issues/new?template=resource.yml)', '',
             f'![Directory preview](preview.png)', '',
             f'**{len(rows)} resources** across **{len(categories)} categories** · Updated {TODAY} UTC', '',
             'Daily checks track link availability. Limits and card requirements are reviewed manually. Unknown means the requirement was not confirmed. Follow the source links for current terms. Local tools may require your own hardware.', '']
    for category in categories:
        lines.extend([f'## {category}', '', '| Resource | Free allowance | Card | Reviewed |', '| --- | --- | --- | --- |'])
        for r in rows:
            if r['category'] == category:
                lines.append('| [{name}]({url}) | {limit} | {card} | {reviewed} |'.format(**r))
        lines.append('')
    lines.extend(['## Contributing', '', 'Submit a source-backed correction through Issues, or edit `resources.tsv` and open a pull request. Include an official HTTPS link, plan limits, and review date. Remove discontinued offers from the TSV to archive them on the next build.', '',
                  'Use Python 3.11+. Run `python build.py` for an offline build, `python build.py --check` for live link checks, then `python -m http.server 8000 --directory site`. Open http://localhost:8000. Optional: `python assets.py` refreshes icons and fonts.', '',
                  'The code is MIT licensed. Brand marks belong to their owners. Glyphs: [Simple Icons](https://simpleicons.org/). Inter and Space Grotesk are bundled with their font licenses in `site/assets`.', ''])
    Path('README.md').write_text('\n'.join(lines), encoding='utf-8')
    template = Path('index.template').read_text(encoding='utf-8')
    for key, value in {**CONFIG, 'git': GIT, 'count': str(len(rows)), 'categories': str(len(categories))}.items():
        template = template.replace('{{' + key + '}}', value)
    (SITE / 'index.html').write_text(template, encoding='utf-8')
    print(len(rows), 'resources;', len(categories), 'categories;', sum(r['status'] == 200 for r in rows), 'HTTP 200')


if __name__ == '__main__':
    path = SITE / 'resources.json'
    previous = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    publish(refresh(read_rows(), previous, '--check' in sys.argv), previous)
