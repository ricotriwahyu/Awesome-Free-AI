from unittest import TestCase
from models import free_routes


class ModelChecks(TestCase):
    def test_require_explicit_free_text_routes_and_zero_prices(self):
        zero = {'prompt': '0', 'completion': '0.0'}
        record = {'id': 'example/chat:free', 'pricing': zero, 'architecture': {'output_modalities': ['text']}}
        for change in [{'id':'example/chat'}, {'pricing':{}}, {'pricing':dict(zero,request='0.01')},
                       {'pricing':dict(zero,completion='0.001')}, {'pricing':dict(zero,prompt='invalid')},
                       {'expiration_date':'2026-01-01'}, {'architecture':{'output_modalities':['image']}}]:
            self.assertEqual(free_routes([{**record, **change}], '2026-02-01'), [])
        results = free_routes([record, record, dict(record,id='openrouter/free')], '2026-02-01')
        self.assertEqual([x['route'] for x in results], ['openrouter/openrouter/free','openrouter/example/chat:free'])
