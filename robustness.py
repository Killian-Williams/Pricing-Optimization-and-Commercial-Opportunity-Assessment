"""Evaluate alternate workloads on the same frozen, pre-outcome rankings."""
import json
from collections import Counter
from decimal import Decimal as D

from src.backtesting import load_population, selections
from src.sensitivity import BASE, ROOT, MONTHS, digest, records, require, verify_inputs

OUT = ROOT / "outputs/robustness"
CAPS = (*range(1, 11), 20)


def inputs():
    run = sorted((BASE / "performance").glob("run_*"))[-1]
    meta = json.loads((run / "run.json").read_text())
    outcome = BASE / "outcomes" / meta["outcomes"]
    for folder, key in [(run, "report_sha256"), (outcome, "input_sha256")]:
        for name, signature in meta[key].items():
            require(digest(folder / name) == signature, f"Changed input {name}")
    frozen, _, cfg = verify_inputs(outcome)
    pools = load_population(frozen / "eligible_customers.csv", cfg["validation"]["monthly_review_capacity"])
    gaps = {}
    for r in records(outcome / "eligible_outcomes.csv"):
        key = r["review_month"], r["customer_id"]
        value = r["future_financial_gap"]
        require(key not in gaps and bool(value) == (int(r["future_valid_purchases"]) > 0),
                "Duplicate or inconsistent outcome")
        gaps[key] = D(value) if value else None
    require(set(gaps) == {(m, r["customer_id"]) for m in MONTHS for r in pools[m]}
            and len(gaps) == 3100, "Eligible population mismatch")
    return pools, gaps, list(records(run / "sensitivity_analysis.csv"))


def replay(pools, gaps, cap, omitted=None):
    picks = {}
    for m in MONTHS:
        pool = [r for r in pools[m] if r["customer_id"] != omitted]
        for mode, strategy, _, chosen in selections(m, pool, cap, 22632, 0):
            if mode == "fixed_capacity":
                picks[strategy, m] = {(m, r["customer_id"]): gaps[m, r["customer_id"]] for r in chosen}
    return picks


def combine(picks, strategy, skip=None):
    return {k: v for m in MONTHS if m != skip for k, v in picks[strategy, m].items()}


def known(rows):
    return sum((v for v in rows.values() if v is not None), D(0))


def summary(rows):
    n = sum(v is not None for v in rows.values())
    return dict(reviews=len(rows), measurable=n, captured_gbp=float(known(rows)) if n else None)


def frontier(pools, gaps, reference):
    results = []
    for cap in CAPS:
        picks = replay(pools, gaps, cap)
        for strategy in ("pricing", "discount", "revenue"):
            for m in (*MONTHS, "All"):
                rows = combine(picks, strategy) if m == "All" else picks[strategy, m]
                stats = summary(rows)
                if cap in (5, 10, 20):
                    label = "Baseline" if cap == 10 else f"monthly_review_capacity={cap}"
                    saved = next(r for r in reference if r["scenario"] == label and
                                 r["comparison_mode"] == "fixed_capacity" and
                                 (r["review_month"], r["strategy"]) == (m, strategy))
                    for key, value in stats.items():
                        expected = float(saved[key]) if saved[key] else None
                        require(value == expected, f"Replay mismatch {cap} {strategy} {m} {key}")
                eligible = {k: v for k, v in gaps.items() if m == "All" or k[0] == m}
                results.append(dict(cap=cap, strategy=strategy, period=m,
                                    opportunity_gbp=float(known(eligible)), **stats))
    return results


if __name__ == "__main__":
    print([x for x in frontier(*inputs()) if x["period"] == "All" and x["cap"] == 5])
