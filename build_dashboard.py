"""Generate a portable Power BI project using only verified aggregates."""
import json
from robustness import ROOT, build, MONTHS

BI = ROOT / "powerbi"
REPORT = BI / "Pricing.Report"
MODEL = BI / "Pricing.SemanticModel"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
GBP = "£#,0.00;(£#,0.00);£0.00"
INT = "#,0"


def save(path, contents, schema=None):
    if schema:
        contents = {"$schema": SCHEMA + schema + "/schema.json", **contents}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(contents, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf8")


def table(name, fields, rows, measures):
    types = {str: ("string", "text"), int: ("int64", "Int64.Type"), float: ("double", "number")}
    columns, declarations = [], []
    for field, kind in fields.items():
        tabular, m = types[kind]
        columns.append(dict(name=field, sourceColumn=field, dataType=tabular, summarizeBy="none"))
        declarations.append(f'#"{field}" = {m}')
    body = ",\n".join("{" + ", ".join(json.dumps(x, ensure_ascii=False) for x in row) + "}"
                       for row in rows)
    expr = "#table(type table [" + ", ".join(declarations) + "], {\n" + body + "\n})"
    return dict(name=name, columns=columns, partitions=[dict(name=name, mode="import",
                source=dict(type="m", expression=expr.splitlines()))],
                measures=[dict(name=k, expression=v, formatString=fmt) for k, (v, fmt) in measures.items()])


def model(data):
    front = {(r["period"], r["cap"], r["strategy"]): r for r in data["frontier"]}
    cycles, limits = [], []
    for period, cap in [*((m, 5) for m in MONTHS), *(("All", n) for n in range(1, 11)), ("All", 20)]:
        p, d, r = [front[period, cap, s] for s in ("pricing", "discount", "revenue")]
        values = [p["captured_gbp"], d["captured_gbp"], r["captured_gbp"], p["reviews"], p["measurable"]]
        if period == "All":
            limits.append([cap, *values])
        else:
            cycles.append([period, *values, p["opportunity_gbp"]])
    fields = dict(P=float, D=float, R=float, Slots=int, Supported=int)
    tables = [table("Cycles", dict(Month=str, **fields, Eligible=float), cycles, {
        "Pricing": ("SUM('Cycles'[P])", GBP), "Discount": ("SUM('Cycles'[D])", GBP),
        "Revenue ranking": ("SUM('Cycles'[R])", GBP), "Lead": ("[Pricing] - [Discount]", GBP),
        "Capture": ("DIVIDE([Pricing], SUM('Cycles'[Eligible]))", "0.0%"),
        "Measurable": ("DIVIDE(SUM('Cycles'[Supported]),SUM('Cycles'[Slots]))", "0.0%")}),
        table("Limits", dict(Cap=int, **fields), limits, {
            "Pricing gap": ("SELECTEDVALUE('Limits'[P])", GBP),
            "Discount gap": ("SELECTEDVALUE('Limits'[D])", GBP),
            "Reviews": ("SELECTEDVALUE('Limits'[Slots])", INT),
            "With evidence": ("SELECTEDVALUE('Limits'[Supported])", INT)})]
    for name, field, rows, label in [
            ("Rules", "Rule", data["matched"], "rule"),
            ("Exclusions", "Omitted", data["stress"]["omissions"][1:], "period")]:
        tables.append(table(name, {field: str, "Difference": float},
                            [[r[label].replace("_", " "), r["lead"]] for r in rows],
                            {name + " lead": (f"SELECTEDVALUE('{name}'[Difference])", GBP)}))
    decisions = [[r["decision"], r["added"], r["gap"]] for r in data["economics"] if r["percent"] == 100]
    tables.extend([
        table("Realisation", {"Yield %": int}, [[n] for n in range(0, 101, 25)], {}),
        table("UnitCost", {"Cost GBP": int}, [[n] for n in (0, 1, 2, 5, 10, 15, 20, 25)], {}),
        table("Choices", dict(Decision=str, Extra=int, Amount=float), decisions, {
            "Yield selected": ("SELECTEDVALUE('Realisation'[Yield %],25) / 100", "0%"),
            "Cost selected": ("SELECTEDVALUE('UnitCost'[Cost GBP],5)", GBP),
            "Added reviews": ("SELECTEDVALUE('Choices'[Extra])", INT),
            "Added gap": ("SELECTEDVALUE('Choices'[Amount])", GBP),
            "Break even": ("DIVIDE([Added gap] * [Yield selected],[Added reviews])", "£0.0000"),
            "Net contribution": ("IF(HASONEVALUE('Choices'[Decision]),"
                                 "[Added gap] * [Yield selected] - [Added reviews] * [Cost selected])", GBP)})])
    return tables


def project(tables):
    save(BI / "Pricing.pbip", dict(version="1.0", artifacts=[dict(report=dict(path=REPORT.name))]),
         "pbip/pbipProperties/1.0.0")
    save(REPORT / "definition.pbir", dict(version="4.0", datasetReference=dict(
        byPath=dict(path="../" + MODEL.name))), "item/report/definitionProperties/2.0.0")
    save(MODEL / "definition.pbism", dict(version="1.0"), "item/semanticModel/definitionProperties/1.0.0")
    save(MODEL / "model.bim", dict(name="Pricing", compatibilityLevel=1600,
         model=dict(culture="en-GB", defaultPowerBIDataSourceVersion="powerBI_V3", tables=tables)))
