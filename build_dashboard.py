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


DEF = REPORT / "definition"
PREFIX = "item/report/definition/"


def lit(value):
    return {"expr": {"Literal": {"Value": value}}}


def color(hexcode):
    return {"solid": {"color": lit(f"'{hexcode}'")}}


def props(**kwargs):
    return [{"properties": kwargs}]


def projection(entity, field, column=False):
    binding = {"Expression": {"SourceRef": {"Entity": entity}}, "Property": field}
    return dict(field={"Column" if column else "Measure": binding}, queryRef=f"{entity}.{field}")


class Page:
    def __init__(self, number, name, headline, note):
        self.name = f"{number:020x}"
        self.path = DEF / "pages" / self.name
        self.count = 0
        save(self.path / "page.json", dict(name=self.name, displayName=name, width=1280, height=720,
             displayOption="FitToPage", objects=dict(background=props(color=color("#EFF4F6"),
             transparency=lit("0D")))), PREFIX + "page/1.4.0")
        self.banner((0, 0, 1280, 76), f"  0{number}    /    {headline}", "22pt", "#102F42")
        self.banner((0, 662, 1280, 58), "   " + note, "12pt", "#10665F")

    def place(self, box, visual):
        self.count += 1
        key = self.name[:18] + f"{int(self.name,16)*32+self.count:02x}"
        x, y, width, height = box
        position = dict(x=x, y=y, width=width, height=height, z=self.count, tabOrder=self.count)
        save(self.path / "visuals" / key / "visual.json", dict(name=key, position=position,
             visual=visual), PREFIX + "visualContainer/2.1.0")

    def banner(self, box, text, size, background):
        run = dict(value=text, textStyle=dict(fontSize=size, fontFamily="Segoe UI Semibold",
                                              color="#FFFFFF"))
        self.place(box, dict(visualType="textbox", objects=dict(general=props(
            paragraphs=[dict(textRuns=[run])])), visualContainerObjects=dict(background=props(
                show=lit("true"), color=color(background), transparency=lit("0D")))))

    def chart(self, box, title, kind, entity, category, *measures):
        roles = {}
        values = [projection(entity, name) for name in measures]
        if category:
            axis = projection(entity, category, True)
            if kind in ("tableEx", "slicer"):
                values.insert(0, axis)
            else:
                roles["Category"] = dict(projections=[dict(axis, active=True)])
        roles["Y" if "Category" in roles else "Values"] = dict(projections=values)
        query = dict(queryState=roles)
        if category and kind != "slicer":
            query["sortDefinition"] = dict(sort=[dict(field=axis["field"], direction="Ascending")])
        formatting = dict(title=props(show=lit("true"), text=lit(repr(title)), fontSize=lit("13D"),
                          fontColor=color("#103749"), bold=lit("true")),
                          background=props(show=lit("true"), color=color("#FFFFFF"), transparency=lit("0D")))
        vis = dict(visualType=kind, query=query, visualContainerObjects=formatting)
        if kind == "card":
            vis["objects"] = dict(categoryLabels=props(show=lit("false")),
                                  labels=props(fontSize=lit("26D"), color=color("#10665F"),
                                               labelDisplayUnits=lit("1D")))
        if kind == "slicer":
            vis["objects"] = dict(data=props(mode=lit("'List'")), selection=props(
                singleSelect=lit("true")), header=props(show=lit("false")))
        self.place(box, vis)


def report(pages):
    save(DEF / "version.json", dict(version="2.0.0"), PREFIX + "versionMetadata/1.0.0")
    theme = dict(name="CY24SU06", reportVersionAtImport="5.55", type="SharedResources")
    save(DEF / "report.json", dict(themeCollection=dict(baseTheme=theme)), PREFIX + "report/2.1.0")
    save(DEF / "pages/pages.json", dict(pageOrder=[p.name for p in pages], activePageName=pages[0].name),
         PREFIX + "pagesMetadata/1.0.0")


def pages(data):
    stress = data["stress"]
    overview = Page(1, "01   Review queue", "Five monthly reviews   ·   UK retail   /   20 products",
                    "June–October 2011 selections   •   Outcomes follow one month later   •   Gaps are historical comparisons only")
    for i, (label, measure) in enumerate([("Pricing gap", "Pricing"), ("Eligible gap captured", "Capture"),
                                          ("Vs discount", "Lead"), ("Measurable reviews", "Measurable")]):
        overview.chart((20+i*314, 94, 298, 130), label, "card", "Cycles", None, measure)
    overview.chart((20, 240, 756, 406), "Next-month gap by selection month  /  GBP",
                   "clusteredColumnChart", "Cycles", "Month", "Pricing", "Discount", "Revenue ranking")
    overview.chart((792, 240, 468, 406), "Monthly comparison", "tableEx", "Cycles", "Month",
                   "Pricing", "Discount", "Lead", "Capture")

    limits = Page(2, "02   Capacity", "What does the next review add?",
                  "Five to six slots added £19.20 across four reviews. Six to ten added £0.02 across six reviews.")
    limits.chart((20, 94, 702, 552), "Historical gap by monthly limit  /  GBP", "lineChart",
                 "Limits", "Cap", "Pricing gap", "Discount gap")
    limits.chart((738, 94, 522, 552), "Pricing workload and same-limit comparison", "tableEx",
                 "Limits", "Cap", "Reviews", "With evidence", "Pricing gap", "Discount gap")

    checks = Page(3, "03   Robustness", "Does pricing still beat discount ranking?",
                  f"Remove one account and refill   •   {stress['nonpositive']} of {stress['tested_buyers']} tests lose the lead"
                  f"   •   Range £{stress['minimum']:.2f} to £{stress['maximum']:.2f}   •   Top account £{stress['top']:.2f}")
    checks.chart((20, 94, 670, 552), "Matched reviews   /   pricing less discount, GBP",
                 "clusteredBarChart", "Rules", "Rule", "Rules lead")
    checks.chart((706, 94, 554, 552), "Five slots   /   lead after omitting each month, GBP",
                 "clusteredBarChart", "Exclusions", "Omitted", "Exclusions lead")

    choices = Page(4, "04   Economics", "Which change covers its review costs?",
                   "Illustrative assumptions   •   Compare one row at a time   •   Break even is the cost ceiling per additional review")
    for i, (name, field, title, measure) in enumerate([
            ("Realisation", "Yield %", "Effective yield (%)", "Yield selected"),
            ("UnitCost", "Cost GBP", "Cost per review (£)", "Cost selected")]):
        choices.chart((20+i*212, 94, 196, 552), title, "slicer", name, field)
        choices.chart((444+i*416, 94, 400, 130), title + " in use", "card", "Choices", None, measure)
    choices.chart((444, 240, 816, 406), "Incremental contribution before switching costs",
                  "tableEx", "Choices", "Decision", "Added reviews", "Added gap", "Break even", "Net contribution")
    return [overview, limits, checks, choices]


if __name__ == "__main__":
    data = build()
    project(model(data))
    report(pages(data))
    template = (ROOT / "templates/management.html").read_text(encoding="utf8")
    (BI / "Management.html").write_text(template.replace("__DATA__", json.dumps(data)), encoding="utf8")
