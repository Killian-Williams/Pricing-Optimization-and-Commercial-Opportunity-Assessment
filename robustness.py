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


def compare(picks, skip=None):
    a, b = [combine(picks, s, skip) for s in ("pricing", "discount")]
    common = a.keys() & b.keys()
    return dict(period=skip or "None", shared=len(common), shared_gbp=float(known({k: a[k] for k in common})),
                pricing=float(known(a)), discount=float(known(b)), lead=float(known(a) - known(b)))


def stress(pools, gaps):
    picks = replay(pools, gaps, 5)
    paired = [compare(picks, m) for m in (None, *MONTHS)]
    a, b = [combine(picks, s) for s in ("pricing", "discount")]
    amounts = Counter()
    for (_, buyer), gap in a.items():
        amounts[buyer] += gap or 0
    top = max(amounts.values())
    # Other buyers cannot change either top five when removed.
    buyers = sorted({c for _, c in a.keys() | b.keys()})
    leads = [compare(replay(pools, gaps, 5, c))["lead"] for c in buyers]
    return dict(omissions=paired, pricing_buyers=len(amounts), top=float(top),
                remaining=float(known(a) - top), tested_buyers=len(buyers),
                minimum=min(leads), maximum=max(leads), nonpositive=sum(v <= 0 for v in leads))


def matched(reference):
    data = {}
    for r in reference:
        if (r["comparison_mode"] == "matched_volume" and r["review_month"] == "All"
                and r["strategy"] in ("discount", "pricing")):
            item = data.setdefault(r["scenario"], dict(rule=r["scenario"], reviews=int(r["reviews"])))
            require(item["reviews"] == int(r["reviews"]), "Unequal review volumes")
            item[r["strategy"]] = float(r["captured_gbp"])
    require(len(data) == 11, "Incomplete sensitivity grid")
    for item in data.values():
        item["lead"] = round(item["pricing"] - item["discount"], 2)
    return list(data.values())


def economics(front):
    pooled = {(r["strategy"], r["cap"]): r for r in front if r["period"] == "All"}
    result = []
    for label, base, target in [
            ("Start five", None, ("pricing", 5)),
            ("Switch from discount", ("discount", 5), ("pricing", 5)),
            ("Expand to ten", ("pricing", 5), ("pricing", 10)),
            ("Expand to twenty", ("pricing", 10), ("pricing", 20)),
            ("Five to six", ("pricing", 5), ("pricing", 6)),
            ("Six to ten", ("pricing", 6), ("pricing", 10))]:
        a = pooled.get(base, dict(reviews=0, captured_gbp=0))
        b = pooled[target]
        n = b["reviews"] - a["reviews"]
        gap = D(str(b["captured_gbp"])) - D(str(a["captured_gbp"]))
        for rate in (0, 25, 50, 75, 100):
            value = gap * rate / 100
            result.append(dict(decision=label, added=n, gap=float(gap), percent=rate,
                               value=float(value), ceiling=float(value/n) if n else None))
    return result


def build():
    pools, gaps, reference = inputs()
    front = frontier(pools, gaps, reference)
    return dict(frontier=front, stress=stress(pools, gaps), matched=matched(reference),
                economics=economics(front))


if __name__ == "__main__":
    data = build()
    OUT.mkdir(exist_ok=True)
    (OUT / "analysis.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(data["stress"])
