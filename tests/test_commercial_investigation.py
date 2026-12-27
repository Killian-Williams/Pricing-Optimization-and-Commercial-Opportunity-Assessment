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

    def test_support(self):
        self.assertFalse(ci.supported(9, 3))
        self.assertFalse(ci.supported(10, 2))
        self.assertTrue(ci.supported(10, 3))

    def test_bridge(self):
        a, b = order(), order("2")
        changed = ci.repricing_note(2.1, 1.85, 2.1)
        checks = {a: (ci.classify(None, ""), "", None),
                  b: (ci.classify(1, changed), changed, 6)}
        rows = ci.bridge([a, b], checks)
        self.assertIsNone(rows[0]["qualifying_gap_gbp"])
        self.assertEqual(rows[1]["status"], "Review possible repricing")
        self.assertEqual(rows[1]["qualifying_gap_gbp"], 0)

    def test_follow_up(self):
        a, b, c = order(), order("2"), order("3", day=2, price="2.10")
        checks = {a: ("Below reference", "", ci.D("1.50")), b: ("Below reference", "", ci.D("1.50")),
                  c: ("Consistent", "", 0)}
        row = ci.recurrence([a, b, c], checks)[0]
        self.assertEqual(row["repeat_gap_buyers"], 0)
        self.assertEqual(row["later_same_band_full_buyers"], 1)
        self.assertEqual(row["remaining_gbp"], 0)
        self.assertIsNone(ci.recurrence([c], checks)[0]["largest_share_pct"])

    def test_bulk_boundaries(self):
        rows = [order(str(q), qty=q) for q in (24, 25, 48, 49)]
        mid, high = ci.bulk(rows)
        self.assertEqual((mid["units"], high["units"]), (73, 49))
        self.assertEqual((mid["multiple_orders"], mid["multiple_dates"]), (1, 0))
        self.assertIsNone(high["peer_gap_gbp"])

    def test_daily_sensitivity(self):
        rows = [order(str(i), qty=6) for i in range(5)]
        checks = {o: ("Below reference", "", ci.D("1.50")) for o in rows}
        data = ci.inputs(rows, checks)
        self.assertEqual([r["value"] for r in data if r["metric"].startswith("Gap excluding")], [0])
        self.assertTrue(all(r["value"] is None for r in data if r["status"] == "Assumption"))
