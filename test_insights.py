import json
import unittest
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
from xml.etree import ElementTree

import changes
import notify


class CatalogChanges(unittest.TestCase):
    def test_changes_ignore_failed_feeds_and_unchanged_catalogs(self):
        entry = {'provider':'test','route':'test/model','tier':'monthly'}
        old = {'models':[entry],'providers':{}}
        new = {'models':[dict(entry,tier='free')],'providers':{}}
        self.assertEqual(changes.diff(old,old), [])
        self.assertEqual(changes.diff(old,dict(new,feeds={'test':{'stale':True}})), [])
        self.assertIsNone(changes.diff(old,dict(new,models=[]))[0]['to'])
        with TemporaryDirectory() as folder, patch.object(changes,'SITE',Path(folder)), patch.object(changes,'PENDING',Path(folder)/'alerts.json'):
            changes.record(old,new)
            self.assertEqual(json.loads(changes.PENDING.read_text()), ['test/model'])
            changes.record(new,new)
            self.assertEqual(json.loads(changes.PENDING.read_text()), [])
            feed = ElementTree.parse(Path(folder)/'alerts.xml')
            self.assertEqual(len(feed.findall('channel/item')),1)

    def test_digest_delivery_to_local_http_stand_in(self):
        messages = []
        class Receiver(BaseHTTPRequestHandler):
            def log_message(self,*args):
                pass

            def do_POST(self):
                messages.append((self.path,json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"ok":true}')

        env = dict(DISCORD_WEBHOOK_URL='https://discord.com/api/webhooks/123/example',
                   TELEGRAM_BOT_TOKEN='123:example',TELEGRAM_CHAT_ID='-123')
        with HTTPServer(('127.0.0.1',0),Receiver) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            def connect(host,timeout):
                return HTTPConnection('127.0.0.1',server.server_port,timeout=timeout)
            try:
                with patch.object(notify,'HTTPSConnection',connect):
                    self.assertEqual(notify.notify([],env),[])
                    self.assertEqual(notify.notify(['route']*500,env),[])
                    self.assertEqual(notify.notify(['route'],{'DISCORD_WEBHOOK_URL':'https://invalid.test'}),['Discord'])
            finally:
                server.shutdown()
        self.assertEqual(len(messages),2)
        self.assertEqual(messages[0][0],'/api/webhooks/123/example?wait=true')
        self.assertLessEqual(len(messages[0][1]['content']),2000)
        self.assertEqual(messages[0][1]['allowed_mentions'],{'parse':[]})
        self.assertEqual(messages[1][0],'/bot123:example/sendMessage')
        self.assertEqual(messages[1][1]['chat_id'],'-123')
