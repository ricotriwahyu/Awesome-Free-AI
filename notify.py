"""Deliver one optional digest per channel using only repository secrets."""
import json
import os
import re
from http.client import HTTPSConnection, HTTPException
from pathlib import Path


def send(host, path, payload):
    conn = HTTPSConnection(host, timeout=12)
    try:
        conn.request('POST', path, json.dumps(payload).encode(), {'Content-Type':'application/json'})
        response = conn.getresponse()
        if not 200 <= response.status < 300:
            return False
        if host == 'api.telegram.org':
            result = json.loads(response.read(100000))
            return isinstance(result, dict) and result.get('ok') is True
        return True
    except (OSError, HTTPException, ValueError):
        return False
    finally:
        conn.close()


def notify(routes, env):
    if not routes:
        return []
    message = f'Awesome Free AI · {len(routes)} newly listed free routes\n'
    for route in routes:
        if len(message) + len(route) > 1750:
            message += '… see all changes below\n'
            break
        message += route + '\n'
    message += 'https://ricotriwahyu.github.io/Awesome-Free-AI/insights.html#changes'
    failed = []
    hook = env.get('DISCORD_WEBHOOK_URL')
    if hook:
        match = re.fullmatch(r'https://discord\.com(/api/(?:v\d+/)?webhooks/\d+/[A-Za-z0-9._-]+)', hook)
        if not match or not send('discord.com', match[1]+'?wait=true', {'content':message, 'allowed_mentions':{'parse':[]}}):
            failed.append('Discord')
    token, chat = env.get('TELEGRAM_BOT_TOKEN'), env.get('TELEGRAM_CHAT_ID')
    if token or chat:
        if not chat or not re.fullmatch(r'\d+:[\w-]+', token or '') or not send(
                'api.telegram.org', f'/bot{token}/sendMessage', {'chat_id':chat, 'text':message}):
            failed.append('Telegram')
    return failed


if __name__ == '__main__':
    failed = notify(json.loads(Path('.new-routes.json').read_text()), os.environ)
    if failed:
        raise SystemExit('Delivery failed: ' + ', '.join(failed))
