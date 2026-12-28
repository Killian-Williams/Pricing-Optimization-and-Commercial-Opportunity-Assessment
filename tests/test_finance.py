import json
import unittest

from finance_inputs import snapshot, TARGET


class FinanceTests(unittest.TestCase):
    def test_published_inputs(self):
        data = json.loads(TARGET.read_text(encoding="utf8"))
        self.assertEqual(data, snapshot())
        self.assertEqual(data["sku22632"], dict(invoices=17, units=108, sales=199.8, gap=27,
                                               accounts=1, daily_gap=0, flat=30))
        self.assertEqual(data["queue"], dict(pricing_5=[25, 599.65], pricing_6=[29, 618.85],
                                             pricing_10=[35, 618.87], discount_5=[25, 549.05]))
