"""Audit the UK hand warmer pilot and export local aggregate tables."""
import csv
import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D
from statistics import median

from product_case import ROOT, SKU, SUMMARY, BANDS, verify_product
from src.segmentation import assign
from src.benchmarking import repricing_note
from src.exceptions import amounts, classify
from collections import defaultdict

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


def supported(invoices, buyers):
    return invoices >= 10 and buyers >= 3


def audit(orders, rows):
    checks = {}
    for o, row in zip(orders, rows, strict=True):
        peers = [p for p in orders if p.band == o.band and p.buyer != o.buyer
                 and 1 <= (o.day - p.day).days <= 56]
        buyers = len({p.buyer for p in peers})
        ok = supported(len(peers), buyers)
        if (len(peers), buyers, int(ok)) != tuple(int(row[k]) for k in
                                                 ("peer_invoices", "peer_customers", "supported")):
            raise ValueError("Peer counts differ")
        for key, start, end in (("earlier", 15, 56), ("recent", 1, 14), ("reference_price", 1, 56)):
            prices = [p.price for p in peers if start <= (o.day - p.day).days <= end]
            expected = median(prices) if prices and (key != "reference_price" or ok) else None
            if bool(row[key]) != (expected is not None) or (
                    expected is not None and abs(D(row[key]) - expected) > D("1e-10")):
                raise ValueError(f"Peer median differs for {key}")
        ref, earlier, recent = (D(row[k]) if row[k] else None
                                for k in ("reference_price", "earlier", "recent"))
        note = repricing_note(ref, earlier, recent)
        unit, _, _, gap = amounts(ref, o.price, o.qty)
        checks[o] = classify(unit, note), note, gap
    return checks


def write(name, records):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def bridge(small, checks):
    groups = defaultdict(list)
    for o in small:
        groups[o.band, checks[o][0]].append(o)
    result = []
    for (band, status), group in sorted(groups.items()):
        n, units, sales = totals(group)
        gap = None if status == "Insufficient data" else D("0.00")
        if status == "Below reference":
            gap = sum(checks[o][2] for o in group).quantize(D(".01"))
        result.append(dict(band=band, status=status, purchases=n, units=units, sales_gbp=sales,
                           discounted_units=sum(o.qty for o in group if o.price < FULL),
                           flat_difference_gbp=FULL * units - sales, qualifying_gap_gbp=gap,
                           one_period_empty=sum(checks[o][1] == "One period empty" for o in group)))
    return result


if __name__ == "__main__":
    orders, rows = load()
    checks = audit(orders, rows)
    small = [o for o in orders if o.qty <= 24]
    write("price_bridge", bridge(small, checks))
