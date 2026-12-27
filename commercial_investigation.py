"""Audit the UK hand warmer pilot and export local aggregate tables."""
import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D
from statistics import median

from product_case import ROOT, SKU, SUMMARY, BANDS, verify_product
from src.segmentation import assign
from src.benchmarking import repricing_note
from src.exceptions import amounts, classify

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


def share(amount, total):
    return (100 * amount / total).quantize(D("0.01")) if total else None


def recurrence(small, checks):
    cases = [o for o in small if checks[o][0] == "Below reference"]
    days = sorted({o.day for o in cases})
    result = []
    for day in [None, *days]:
        group = [o for o in cases if day is None or day == o.day]
        buyers = defaultdict(list)
        for o in group:
            buyers[o.buyer].append(o)
        gaps = [sum(checks[o][2] for o in items) for items in buyers.values()]
        total = sum(gaps, D("0.00")).quantize(D(".01"))
        largest = max(gaps, default=D(0)).quantize(D(".01"))
        later, same, full = set(), set(), set()
        for o in group:
            for p in small:
                if p.buyer == o.buyer and p.day > o.day:
                    later.add(o.buyer)
                    if p.band == o.band:
                        same.add(o.buyer)
                        if p.price == FULL:
                            full.add(o.buyer)
        result.append(dict(period=day or "All", purchases=len(group), buyers=len(buyers),
                           distinct_months=len({o.day.strftime("%Y-%m") for o in group}),
                           gap_gbp=total, largest_buyer_gbp=largest,
                           largest_share_pct=share(largest, total), remaining_gbp=total-largest,
                           repeat_gap_buyers=sum(len({o.day for o in items}) > 1
                                                 for items in buyers.values()),
                           no_later_small_order=len(buyers)-len(later),
                           later_small_buyers=len(later), later_same_band_buyers=len(same),
                           later_same_band_full_buyers=len(full),
                           all_small_purchases=sum(day is None or o.day == day for o in small)))
    return result


def bulk(orders):
    result = []
    for band in BANDS[2:]:
        group = [o for o in orders if o.band == band]
        n, units, sales = totals(group)
        buyers = defaultdict(list)
        for o in group:
            buyers[o.buyer].append(o)
        largest = max((totals(items)[2] for items in buyers.values()), default=D(0))
        result.append(dict(band=band, purchases=n, units=units, sales_gbp=sales,
                           buyers=len(buyers), largest_buyer_gbp=largest,
                           largest_share_pct=share(largest, sales),
                           multiple_orders=sum(len(items) > 1 for items in buyers.values()),
                           multiple_dates=sum(len({o.day for o in items}) > 1
                                              for items in buyers.values()),
                           largest_order_units=max((o.qty for o in group), default=0),
                           discounted_orders=sum(o.price < FULL for o in group),
                           peer_gap_gbp=None))
    return result


def inputs(orders, checks):
    records = []

    def add(metric, band, units, value, source, status="Observed", owner="Analytics"):
        records.append(dict(sku=SKU, metric=metric, band=band, period="2010-09 to 2011-05",
                            units=units, value=value, source=source, status=status, owner=owner))

    daily = defaultdict(int)
    for o in orders:
        daily[o.buyer, o.day] += o.qty
    for band in BANDS:
        group = [o for o in orders if o.band == band]
        n, units, sales = totals(group)
        add("Purchases", band, "invoices", n, "hand_warmer.json")
        add("Units sold", band, "units", units, "hand_warmer.json")
        add("Product sales", band, "GBP", sales, "hand_warmer.json")
        if band in BANDS[:2]:
            add("Flat comparison", band, "GBP", FULL * units - sales, "price_bridge.csv", "Calculated")
        else:
            add("Peer gap", band, "GBP", None, "bulk.csv", "Unsupported")
    cases = [o for o in orders if o.qty <= 24 and checks[o][0] == "Below reference"]
    n, units, sales = totals(cases)
    add("Flagged purchases", "1–24", "invoices", n, "price_bridge.csv")
    add("Flagged units", "1–24", "units", units, "price_bridge.csv")
    add("Flagged sales", "1–24", "GBP", sales, "price_bridge.csv")
    add("Flagged buyers", "1–24", "buyers", len({o.buyer for o in cases}), "recurrence.csv")
    for label, subset in (("Peer gap", cases), ("Gap excluding buyer-days over 24 units",
                                               [o for o in cases if daily[o.buyer, o.day] <= 24])):
        gap = sum((checks[o][2] for o in subset), D(0)).quantize(D(".01"))
        add(label, "1–24", "GBP", gap, "band_peer_detail_v3.csv", "Calculated")
    for metric, units, owner in (("Unit cost", "GBP/unit", "Finance"),
                                 ("Review cost", "GBP/account", "Finance"),
                                 ("Recovery rate", "fraction", "Sales"),
                                 ("Volume response", "fractional change", "Commercial Analytics")):
        add(metric, "1–24", units, None, "Pending validation", "Assumption", owner)
        records[-1]["period"] = "Scenario"
    return records


if __name__ == "__main__":
    orders, rows = load()
    checks = audit(orders, rows)
    small = [o for o in orders if o.qty <= 24]
    write("price_bridge", bridge(small, checks))
    write("recurrence", recurrence(small, checks))
    write("bulk", bulk(orders))
    write("scenario_inputs", inputs(orders, checks))
