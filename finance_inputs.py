"""Publish only the aggregate fields used by Excel and the executive brief."""
import json

import commercial_investigation as pilot
import robustness

TARGET = pilot.ROOT / "evidence/finance.json"


def snapshot():
    orders, rows = pilot.load()
    checks = pilot.audit(orders, rows)
    small = [o for o in orders if o.qty <= 24]
    bridge = pilot.bridge(small, checks)
    flagged = [o for o in small if checks[o][0] == "Below reference"]
    n, units, sales = pilot.totals(flagged)
    gap = sum(x["qualifying_gap_gbp"] or 0 for x in bridge)
    if not units or sales + gap != units * pilot.FULL:
        raise ValueError("Revisit the common reference price")
    daily = next(r["value"] for r in pilot.inputs(orders, checks)
                 if r["metric"].startswith("Gap excluding"))
    sku = dict(invoices=n, units=units, sales=float(sales), gap=float(gap),
               accounts=len({o.buyer for o in flagged}), daily_gap=float(daily),
               flat=float(sum(x["flat_difference_gbp"] for x in bridge)))
    data = robustness.build()
    queue = {f"{r['strategy']}_{r['cap']}": [r["reviews"], r["captured_gbp"]]
             for r in data["frontier"] if r["period"] == "All"
             and (r["strategy"] == "pricing" and r["cap"] in (5, 6, 10)
                  or r["strategy"] == "discount" and r["cap"] == 5)}
    return {"sku22632": sku, "queue": queue}


if __name__ == "__main__":
    TARGET.write_text(json.dumps(snapshot(), indent=2, allow_nan=False) + "\n", encoding="utf8")
