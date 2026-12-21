"""Publish 9Router metadata only. No account credentials or inference calls."""
import json
import re
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen

CATALOG = 'https://openrouter.ai/api/v1/models'
OUTPUT = Path('site/models.json')
REGISTRY = 'https://github.com/decolua/9router/blob/master/open-sse/providers/registry/'
PROVIDERS = {
    'openrouter': {
        'name': 'OpenRouter', 'key': 'https://openrouter.ai/settings/keys',
        'base': 'https://openrouter.ai/api/v1', 'docs': 'https://openrouter.ai/docs/api/reference/limits',
        'limit': '50 free-model requests/day on a base account. Shared quota across free models.',
        'note': 'Free variants only. The openrouter/free route chooses a model automatically. Optional features may cost extra.',
    },
    'groq': {
        'name': 'Groq', 'key': 'https://console.groq.com/keys',
        'base': 'https://api.groq.com/openai/v1', 'docs': 'https://console.groq.com/docs/rate-limits',
        'limit': 'Free plan: 10 requests/minute and 100/day per listed model. Token limits also apply.',
        'note': 'Choose Groq in Providers. If an ID is missing, check your account’s available models before adding a custom model.',
    },
    'gemini': {
        'name': 'Gemini', 'key': 'https://aistudio.google.com/app/apikey',
        'base': 'https://generativelanguage.googleapis.com/v1beta/openai/',
        'docs': 'https://ai.google.dev/gemini-api/docs/pricing',
        'limit': 'Free API tier on eligible projects. Limits vary by model, project and region.',
        'note': 'Choose Gemini, not Gemini CLI. The base URL below is for the OpenAI-compatible interface. Native 9Router connections handle the endpoint.',
    },
    'cloudflare-ai': {
        'name': 'Cloudflare Workers AI', 'key': 'https://dash.cloudflare.com/profile/api-tokens',
        'base': 'https://api.cloudflare.com/client/v4/accounts/{accountId}/ai/v1',
        'docs': 'https://developers.cloudflare.com/workers-ai/platform/pricing/',
        'limit': '10,000 neurons/day shared by the Workers AI account. Cost per token varies by model.',
        'note': 'Use a Workers AI token and your Cloudflare account ID. Replace {accountId} when using the base URL directly.',
    },
}
CURATED = {
    'groq': ['openai/gpt-oss-120b', 'openai/gpt-oss-20b', 'qwen/qwen3.8-27b'],
    'gemini': ['gemini-4-hydrogen', 'gemini-3.8-flash', 'gemini-3.6-flash'],
    'cloudflare-ai': ['@cf/meta/llama-3.3-70b-instruct-fp8-fast', '@cf/mistralai/mistral-small-3.1-24b-instruct'],
}


def zero(value):
    try:
        return Decimal(str(value)) == 0
    except InvalidOperation:
        return False


def free_routes(rows, today):
    result = {}
    for row in rows:
        model = row.get('id') if isinstance(row, dict) else None
        if not isinstance(model, str) or not re.fullmatch(r'[A-Za-z0-9_~./:-]{1,180}', model):
            continue
        if not (model.endswith(':free') or model == 'openrouter/free'):
            continue
        pricing = row.get('pricing') or {}
        if not isinstance(pricing, dict) or not all(zero(pricing.get(k)) for k in ('prompt', 'completion')):
            continue
        if not zero(pricing.get('request', '0')) or (row.get('expiration_date') or '9999')[:10] <= today:
            continue
        arch = row.get('architecture') or {}
        if 'text' not in (arch.get('output_modalities') or []):
            continue
        context = row.get('context_length')
        result[model] = {'provider': 'openrouter', 'id': model, 'route': 'openrouter/' + model,
                         'context': context if type(context) is int else None,
                         'tools': 'tools' in (row.get('supported_parameters') or []),
                         'vision': 'image' in (arch.get('input_modalities') or [])}
    return sorted(result.values(), key=lambda x: (x['id'] != 'openrouter/free', x['id']))


def update(online):
    now = datetime.now(UTC).date().isoformat()
    previous = json.loads(OUTPUT.read_text(encoding='utf-8')) if OUTPUT.exists() else {}
    openrouter = [r for r in previous.get('models', []) if r['provider'] == 'openrouter']
    checked = previous.get('openRouterChecked')
    stale = previous.get('stale', True)
    if online:
        try:
            with urlopen(Request(CATALOG, headers={'Accept': 'application/json'}), timeout=20) as response:
                payload = json.loads(response.read(12_000_000))
            if not isinstance(payload, dict) or not isinstance(payload.get('data'), list):
                raise ValueError('Invalid catalog')
            latest = free_routes(payload['data'], now)
            if not latest:
                raise ValueError('No matching routes')
            openrouter, checked, stale = latest, now, False
        except (OSError, HTTPException, ValueError, TypeError, AttributeError) as exc:
            print('::warning::OpenRouter catalog unavailable:', type(exc).__name__)
            stale = True
    models = openrouter + [{'provider': p, 'id': m, 'route': f'{p}/{m}'} for p, ids in CURATED.items() for m in ids]
    data = {'providers': PROVIDERS, 'models': models, 'openRouterChecked': checked,
            'stale': stale, 'reviewed': '2026-12-21', 'registry': REGISTRY}
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Published',len(models),'routes across',len(PROVIDERS),'providers')
    return data
