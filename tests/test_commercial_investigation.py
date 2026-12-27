import unittest

import commercial_investigation as ci


def order(invoice="1", day=1, qty=6, buyer="A", price="1.85"):
    return ci.parse(dict(quantity=qty, invoicedate=f"2010-11-{day:02}",
                         price=price, invoice=invoice, customerid=buyer,
                         country="United Kingdom", bandname=ci.assign(ci.SKU, qty)[2]))


class CommercialTests(unittest.TestCase):
    def test_duplicates(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            ci.reconcile([order(), order()], {})

    def test_mismatch(self):
        evidence = {"bands": {ci.BANDS[0]: dict(purchases=1, units=6, revenue_gbp="11.11")},
                    "by_price": {}}
        with self.assertRaisesRegex(ValueError, "Mismatch"):
            ci.reconcile([order()], evidence)
