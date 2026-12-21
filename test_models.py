import json
from unittest import TestCase
from models import free_routes, vercel_routes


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

    def test_kilo_requires_the_free_flag_and_zero_prices(self):
        entry = {'id': 'kilo-auto/free', 'isFree': True, 'pricing': {'prompt':'0', 'completion':'0'},
                 'architecture': {'output_modalities':['text']}}
        data = [entry, dict(entry, id='not:free', isFree=False),
                dict(entry, id='paid', pricing={'prompt':'0', 'completion':'1'})]
        rows = free_routes(data,'2026-12-21','kilo-gateway')
        self.assertEqual([r['route'] for r in rows], ['kgw/kilo-auto/free'])

    def test_vercel_eligibility_does_not_mean_zero_cost(self):
        row = {'providerScope':None,'copyString':'a/b','type':'chat','availableToFreeTier':True,
               'inputCost':'0','outputCost':'0','isFree':True}
        source = json.dumps([row, dict(row,copyString='a/c',outputCost='0.1'),
                             dict(row,copyString='a/d',availableToFreeTier=False),
                             dict(row,copyString='a/e',type='image')])
        page = ''.join('self.__next_f.push([1,' + json.dumps(chunk) + '])' for chunk in [source[:25],source[25:]])
        self.assertEqual([(m['route'],m['tier']) for m in vercel_routes(page)],
                         [('vercel/a/b','free'),('vercel/a/c','monthly')])
