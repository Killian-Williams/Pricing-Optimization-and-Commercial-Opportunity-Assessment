"""Audit the UK hand warmer pilot and export local aggregate tables."""
import csv
import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D
from statistics import median

from product_case import ROOT, SKU, SUMMARY, BANDS, verify_product
from src.segmentation import assign

DETAIL = ROOT / "outputs/segmentation/band_peer_detail_v3.csv"
OUT = ROOT / "outputs/commercial"
FULL = D("2.10")


@dataclass(frozen=True)
class Order:
    invoice: str
    buyer: str
    day: date
    qty: int
    price: D
    band: str

    @property
    def sales(self):
        return self.qty * self.price


def parse(row):
    qty = int(row["quantity"])
    low, _, name = assign(SKU, qty)
    day = date.fromisoformat(row["invoicedate"])
    raw = D(row["price"])
    price = raw.quantize(D(".01"))
    if (row["country"] != "United Kingdom" or row["bandname"] != name
            or not date(2010, 9, 1) <= day <= date(2011, 5, 31)
            or not row["customerid"] or not row["invoice"]
            or abs(price - raw) > D("1e-10") or price not in (FULL, D("1.85"))):
        raise ValueError("Invalid pilot row")
    return Order(row["invoice"], row["customerid"], day, qty, price,
                 BANDS[(1, 12, 25, 49).index(low)])


def totals(group):
    return len(group), sum(o.qty for o in group), sum(o.sales for o in group)


def reconcile(orders, evidence):
    if len({o.invoice for o in orders}) != len(orders):
        raise ValueError("Duplicate invoice for pilot SKU")
    for field, groups in (("band", evidence["bands"]), ("price", evidence["by_price"])):
        for label, expected in groups.items():
            group = [o for o in orders if str(getattr(o, field)) == label]
            if totals(group) != (expected["purchases"], expected["units"], D(expected["revenue_gbp"])):
                raise ValueError(f"Mismatch in {label}")
            if field == "band" and median(o.price for o in group) != D(expected["median_gbp"]):
                raise ValueError("Band median mismatch")


def load():
    verify_product()
    with DETAIL.open(encoding="utf-8-sig", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["stockcode"] == SKU]
    orders = [parse(r) for r in rows]
    evidence = json.loads(SUMMARY.read_text(encoding="utf8"))
    reconcile(orders, evidence)
    for band in BANDS:
        count = sum(int(r["supported"]) for r, o in zip(rows, orders) if o.band == band)
        if count != evidence["bands"][band]["supported"]:
            raise ValueError("Coverage mismatch")
    return orders, rows


if __name__ == "__main__":
    print(totals(load()[0]))
