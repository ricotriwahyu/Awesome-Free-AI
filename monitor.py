"""Hourly, unauthenticated endpoint checks. Never send inference requests."""
import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from http.client import HTTPException
from pathlib import Path
from time import perf_counter
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from models import PROVIDERS

PATH = Path('site/health.json')
ENDPOINTS = {slug: info['base'].rstrip('/') + '/models' for slug, info in PROVIDERS.items()
             if slug not in ('cloudflare-ai', 'ollama-local')}
ENDPOINTS.update({'gemini': 'https://generativelanguage.googleapis.com/v1beta/models',
                  'cohere-chat': 'https://api.cohere.ai/v1/models'})
PROTECTED = {'groq':401, 'gemini':403, 'zai-free':401, 'cohere-chat':401, 'cerebras':403, 'siliconflow':401}


def probe(slug):
    start = perf_counter()
    code, state = 0, 'unreachable'
    try:
        req = Request(ENDPOINTS[slug], headers={'Accept':'application/json', 'User-Agent':'Awesome-Free-AI/2.0'})
        with urlopen(req, timeout=10) as response:
            code = response.status
            state = 'catalog' if response.headers.get_content_type() == 'application/json' and response.read(128).lstrip().startswith(b'{') else 'unexpected'
    except HTTPError as exc:
        code = exc.code
        if PROTECTED.get(slug) == code and exc.headers.get_content_type() == 'application/json':
            state = 'auth'
        elif code == 429:
            state = 'limited'
        else:
            state = 'error'
        exc.close()
    except (OSError, HTTPException):
        pass
    return {'status': state, 'code': code, 'ms': round((perf_counter()-start)*1000)}


if __name__ == '__main__':
    now = datetime.now(UTC).replace(microsecond=0)
    source = 'GitHub Actions' if os.getenv('GITHUB_ACTIONS') == 'true' else 'local'
    previous = json.loads(PATH.read_text()) if PATH.exists() else {}
    history = previous.get('samples', []) if previous.get('source') == source else []
    with ThreadPoolExecutor(5) as pool:
        checks = dict(zip(ENDPOINTS, pool.map(probe, ENDPOINTS)))
    history = [h for h in history if datetime.fromisoformat(h['at']) >= now - timedelta(days=7)]
    history.append({'at': now.isoformat(), 'checks': checks})
    PATH.write_text(json.dumps({'source':source, 'endpoints': ENDPOINTS, 'samples':history}, separators=(',',':')) + '\n')
    print({k: v['status'] for k,v in checks.items()})
