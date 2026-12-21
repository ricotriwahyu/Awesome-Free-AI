"""Publish 9Router metadata only. No account credentials or inference calls."""
import json
import re
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from math import isfinite
from http.client import HTTPException
from pathlib import Path
from urllib.request import Request, urlopen

CATALOGS = {
    'openrouter': 'https://openrouter.ai/api/v1/models',
    'kilo-gateway': 'https://ai-gateway.kilo.ai/api/v1/models',
    'vercel-ai-gateway': 'https://vercel.com/ai-gateway/models?freeTier=true',
}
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
    'kilo-gateway': {
        'name': 'Kilo Gateway', 'prefix': 'kgw', 'key': 'https://app.kilo.ai/profile',
        'base': 'https://ai-gateway.kilo.ai/api/v1', 'docs': 'https://kilo.ai/docs/gateway/authentication',
        'limit': 'Free routes only. Capacity varies. Some providers may use prompts for training.',
        'note': 'Open Personal access tokens in your Kilo profile and create a token with inference access. Choose Kilo Gateway in 9Router. The native connector uses its own endpoint.',
    },
    'nvidia': {
        'name': 'NVIDIA NIM', 'key': 'https://build.nvidia.com/settings/api-keys',
        'base': 'https://integrate.api.nvidia.com/v1', 'docs': 'https://build.nvidia.com/explore/discover',
        'limit': 'Free serverless endpoints for development. Capacity and availability vary by model.',
        'note': 'Select a model with Free Endpoint Available in the NVIDIA catalog. Partner endpoints and production deployments have different terms.',
    },
    'zai-free': {
        'name': 'Z.AI Flash', 'custom': True, 'key': 'https://z.ai/manage-apikey/apikey-list',
        'base': 'https://api.z.ai/api/paas/v4', 'docs': 'https://docs.z.ai/guides/overview/pricing',
        'limit': 'Zero-price Flash models only. FlashX and newer Flash variants can be paid.',
        'note': 'Use a standard Z.AI platform key with a custom OpenAI-compatible Chat provider, not the GLM Coding subscription connector.',
    },
    'vercel-ai-gateway': {
        'name': 'Vercel AI Gateway', 'prefix': 'vercel', 'tier': 'monthly',
        'key': 'https://vercel.com/d?to=%2F%5Bteam%5D%2F%7E%2Fai-gateway%2Fapi-keys&title=AI+Gateway+API+Keys',
        'base': 'https://ai-gateway.vercel.sh/v1', 'docs': 'https://vercel.com/docs/ai-gateway/pricing',
        'limit': '$5/month shared across eligible models. Metered routes consume this balance.',
        'note': 'Use the AI Gateway key for your team. Only chat entries explicitly marked eligible for the free tier are shown. Some free routes have contributor terms.',
    },
    'cohere-chat': {
        'name': 'Cohere', 'tier': 'evaluation', 'custom': True,
        'key': 'https://dashboard.cohere.com/api-keys', 'base': 'https://api.cohere.ai/compatibility/v1',
        'docs': 'https://docs.cohere.com/docs/rate-limits',
        'limit': 'Trial keys: 1,000 calls/month across endpoints. Chat limited to 20 requests/minute.',
        'note': 'Use an evaluation-only trial key. Set up the documented OpenAI compatibility URL as a custom Chat connection; this differs from the built-in Cohere URL.',
    },
    'cerebras': {
        'name': 'Cerebras', 'tier': 'trial', 'key': 'https://cloud.cerebras.ai/platform',
        'base': 'https://api.cerebras.ai/v1', 'docs': 'https://inference-docs.cerebras.ai/support/rate-limits',
        'limit': '$5 one-time trial for eligible new accounts. Verified payment method required. Expires after 30 days.',
        'note': 'This is not a monthly free plan. Check your trial balance and available shared inference models before sending requests.',
    },
    'siliconflow': {
        'name': 'SiliconFlow', 'tier': 'trial', 'key': 'https://cloud.siliconflow.com/account/ak',
        'base': 'https://api.siliconflow.com/v1', 'docs': 'https://www.siliconflow.com/pricing',
        'limit': '$1 introductory credit. Model usage is metered and the allowance does not renew.',
        'note': 'Use the international platform. The listed DeepSeek example is from the provider quickstart; confirm remaining credit in the console.',
    },
    'ollama-local': {
        'name': 'Ollama Local', 'tier': 'local', 'key': None,
        'base': 'http://localhost:11434/v1', 'docs': 'https://docs.ollama.com/api/openai-compatibility',
        'limit': 'No cloud API key or provider quota. Uses your own RAM, storage and compute.',
        'note': 'Install Ollama and pull the exact model tag on the machine running 9Router. The native connector uses the local Ollama API. Model licenses vary.',
    },
}
CURATED = {
    'groq': ['openai/gpt-oss-120b', 'openai/gpt-oss-20b', 'qwen/qwen3.8-27b'],
    'gemini': ['gemini-4-hydrogen', 'gemini-3.8-flash', 'gemini-3.6-flash'],
    'cloudflare-ai': [
        '@cf/meta/llama-3.3-70b-instruct-fp8-fast', '@cf/mistralai/mistral-small-3.1-24b-instruct',
        '@cf/meta/llama-3.2-11b-vision-instruct', '@cf/meta/llama-4-scout-17b-16e-instruct',
        '@cf/qwen/qwen2.5-coder-32b-instruct', '@cf/qwen/qwen3.8-27b',
        '@cf/aisingapore/gemma-sea-lion-v4-27b-it', '@cf/ibm-granite/granite-4.0-h-micro',
        '@cf/zai-org/glm-4.7-flash', '@cf/google/gemma-4-26b-a4b-it',
    ],
    'nvidia': [
        'nvidia/nemotron-3.5-lightning-30b-a3b', 'nvidia/nemotron-3.5-super-vl-120b-a12b',
        'nvidia/nemotron-3-ultra-550b-a55b', 'nvidia/nemotron-3.5-bolt-e4b',
        'nvidia/nemotron-3-nano-omni-30b-a3b-reasoning', 'poolside/laguna-xs-2.1',
        'thinkingmachines/inkling-2-mini', 'thinkingmachines/inkling-2-small',
        'minimaxai/minimax-m3.1-flash', 'stepfun-ai/step-5-preview',
    ],
    'zai-free': ['glm-4.7-flash', 'glm-4.5-flash', 'glm-4.6v-flash'],
    'cohere-chat': [
        'command-a-plus-05-2026', 'command-a-03-2025', 'command-a-reasoning-08-2025',
        'command-a-vision-07-2025', 'command-a-translate-08-2025',
        'command-r-08-2024', 'command-r-plus-08-2024', 'command-r7b-12-2024',
    ],
    'cerebras': ['gpt-oss-120b', 'qwen-3.8-27b', 'inkling-2-small'],
    'siliconflow': ['deepseek-ai/DeepSeek-R1'],
    'ollama-local': [
        'qwen3:0.6b', 'qwen3:1.7b', 'qwen3:4b', 'qwen3:8b', 'llama3.2:1b', 'llama3.2:3b',
        'gemma3:1b', 'gemma3:4b', 'gemma3:12b', 'gemma3:27b', 'gpt-oss:20b', 'gpt-oss:120b',
        'qwen2.5-coder:0.5b', 'qwen2.5-coder:1.5b', 'qwen2.5-coder:3b', 'qwen2.5-coder:7b',
        'deepseek-r1:1.5b', 'deepseek-r1:7b', 'deepseek-r1:8b', 'deepseek-r1:14b',
    ],
}

MODEL_ID = re.compile(r'[A-Za-z0-9_~./:-]{1,180}')
CF_TOOLS = {'llama-3.3-70b-instruct-fp8-fast', 'mistral-small-3.1-24b-instruct', 'llama-4-scout-17b-16e-instruct',
            'qwen3.8-27b', 'granite-4.0-h-micro', 'glm-4.7-flash', 'gemma-4-26b-a4b-it'}
CF_VISION = {'llama-3.2-11b-vision-instruct', 'llama-4-scout-17b-16e-instruct', 'qwen3.8-27b', 'gemma-4-26b-a4b-it'}

# Context tokens and neurons per million input/output tokens, respectively.
# https://developers.cloudflare.com/workers-ai/platform/pricing/
CF_COSTS = {
    'llama-3.3-70b-instruct-fp8-fast': (24000, 26668, 204805),
    'mistral-small-3.1-24b-instruct': (128000, 31876, 50488),
    'llama-3.2-11b-vision-instruct': (128000, 4410, 61493),
    'llama-4-scout-17b-16e-instruct': (131000, 24545, 77273),
    'qwen2.5-coder-32b-instruct': (32768, 60000, 90909),
    'qwen3.8-27b': (262144, 40909, 290909),
    'gemma-sea-lion-v4-27b-it': (128000, 31876, 50488),
    'granite-4.0-h-micro': (131000, 1542, 10158),
    'glm-4.7-flash': (131072, 5500, 36400),
    'gemma-4-26b-a4b-it': (256000, 9091, 27273),
}
CARD_SOURCES = {
    'openrouter': 'https://openrouter.ai/pricing',
    'gemini': 'https://ai.google.dev/gemini-api/docs/billing',
    'kilo-gateway': PROVIDERS['kilo-gateway']['docs'],
    'ollama-local': PROVIDERS['ollama-local']['docs'],
}
for slug, info in PROVIDERS.items():
    info['card'] = 'No' if slug in CARD_SOURCES else 'Required' if slug == 'cerebras' else 'Unknown'
    info['cardSource'] = CARD_SOURCES.get(slug, info['docs'])

PROVIDERS['openrouter']['quota'] = dict(period='day', requests=50, rpm=20)
PROVIDERS['groq']['quota'] = dict(period='day', requests=100, rpm=10, tokens=200000, tpm=8000)
PROVIDERS['cohere-chat']['quota'] = dict(period='month', requests=1000, rpm=20)
PROVIDERS['cloudflare-ai']['quota'] = dict(period='day', budget=10000, unit='neurons')
PROVIDERS['vercel-ai-gateway']['quota'] = dict(period='month', budget=5, unit='USD')


def route(provider, model):
    info = PROVIDERS[provider]
    item = {'provider': provider, 'id': model, 'route': info.get('prefix', provider) + '/' + model,
            'tier': info.get('tier', 'free')}
    if provider == 'cloudflare-ai':
        name = model.rsplit('/', 1)[1]
        context, cost_in, cost_out = CF_COSTS[name]
        item.update(tools=name in CF_TOOLS, vision=name in CF_VISION, context=context,
                    rates=[cost_in, cost_out], reasoning=name in {'qwen3.8-27b','glm-4.7-flash','gemma-4-26b-a4b-it'})
    if provider == 'cohere-chat':
        item.update(translation='translate' in model, vision='vision' in model, reasoning='reasoning' in model)
    if 'coder' in model:
        item['coding'] = True
    if provider == 'zai-free' and model == 'glm-4.5-flash':
        item.update(coding=True, reasoning=True)
    return item


def zero(value):
    try:
        return Decimal(str(value)) == 0
    except InvalidOperation:
        return False


def free_routes(rows, today, provider='openrouter'):
    result = {}
    for row in rows:
        model = row.get('id') if isinstance(row, dict) else None
        if not isinstance(model, str) or not MODEL_ID.fullmatch(model):
            continue
        if provider == 'kilo-gateway':
            if row.get('isFree') is not True:
                continue
        elif not (model.endswith(':free') or model == 'openrouter/free'):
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
        result[model] = {**route(provider, model),
                         'context': context if type(context) is int else None,
                         'tools': 'tools' in (row.get('supported_parameters') or []),
                         'reasoning': 'reasoning' in (row.get('supported_parameters') or []),
                         'vision': 'image' in (arch.get('input_modalities') or [])}
    return sorted(result.values(), key=lambda x: (x['id'] not in ('openrouter/free', 'kilo-auto/free'), x['id']))


def vercel_routes(page):
    # The public pricing table, unlike /v1/models, indicates free credit eligibility.
    # Decode its embedded JSON as data; never execute page scripts.
    decoder = json.JSONDecoder()
    chunks = [decoder.raw_decode(s)[0] for s in page.split('self.__next_f.push([1,')[1:] if s.startswith('"')]
    stream = ''.join(chunks)
    start = stream.index('[{"providerScope":')
    rows, _ = decoder.raw_decode(stream[start:])
    result = {}
    for row in rows:
        model = row.get('copyString')
        if row.get('type') != 'chat' or row.get('availableToFreeTier') is not True:
            continue
        if not isinstance(model, str) or not MODEL_ID.fullmatch(model):
            continue
        item = route('vercel-ai-gateway', model)
        if row.get('isFree') is True and zero(row.get('inputCost')) and zero(row.get('outputCost')):
            item['tier'] = 'free'
        tags = row.get('tags') if isinstance(row.get('tags'), list) else []
        context = row.get('contextSize')
        if item['tier'] == 'monthly':
            try:
                rates = [float(row[k]) for k in ('inputCost','outputCost')]
                if all(isfinite(v) and v >= 0 for v in rates) and sum(rates):
                    item['rates'] = rates
            except (ValueError, TypeError, KeyError):
                pass
        item.update(tools='tool-use' in tags, vision='vision' in tags, reasoning='reasoning' in tags,
                    context=context if type(context) is int else None)
        result[model] = item
    return sorted(result.values(), key=lambda x: (x['tier'] != 'free', x['id']))


def download(provider, today):
    req = Request(CATALOGS[provider], headers={'Accept': 'text/html' if provider == 'vercel-ai-gateway' else 'application/json'})
    with urlopen(req, timeout=20) as response:
        raw = response.read(12_000_000)
    if provider == 'vercel-ai-gateway':
        return vercel_routes(raw.decode('utf-8'))
    payload = json.loads(raw)
    if not isinstance(payload, dict) or not isinstance(payload.get('data'), list):
        raise ValueError('Invalid catalog')
    return free_routes(payload['data'], today, provider)


def update(online):
    now = datetime.now(UTC).date().isoformat()
    previous = json.loads(OUTPUT.read_text(encoding='utf-8')) if OUTPUT.exists() else {}
    models, feeds = [], {}
    for provider, url in CATALOGS.items():
        old = previous.get('feeds', {}).get(provider, {})
        checked, stale = old.get('checked'), old.get('stale', True)
        items = [r for r in previous.get('models', []) if r['provider'] == provider]
        if online:
            try:
                latest = download(provider, now)
                if not latest:
                    raise ValueError('No matching routes')
                items, checked, stale = latest, now, False
            except (OSError, HTTPException, ValueError, TypeError, AttributeError) as exc:
                print(f'::warning::{provider} catalog unavailable: {type(exc).__name__}')
                stale = True
        feeds[provider] = {'url': url, 'checked': checked, 'stale': stale}
        models.extend(items)
    models.extend(route(p, m) for p, ids in CURATED.items() for m in ids)
    data = {'providers': PROVIDERS, 'models': models, 'feeds': feeds,
            'openRouterChecked': feeds['openrouter']['checked'], 'stale': any(x['stale'] for x in feeds.values()),
            'reviewed': '2026-12-21', 'registry': REGISTRY}
    from changes import record
    record(previous, data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Published',len(models),'routes across',len(PROVIDERS),'providers')
    return data
