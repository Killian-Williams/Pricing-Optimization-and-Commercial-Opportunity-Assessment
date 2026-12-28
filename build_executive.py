"""Render the one-page commercial decision brief with ReportLab 4.4.9."""
from pathlib import Path
import json

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parent
NAVY, TEAL, INK, SOFT = "#123548", "#066F65", "#314F5E", "#E6F3F0"


def brief():
    evidence = json.loads((ROOT / "evidence/finance.json").read_text())
    sku, queue = evidence["sku22632"], evidence["queue"]
    if (sku != dict(units=108, sales=199.8, gap=27, flat=30, accounts=1, invoices=17, daily_gap=0)
            or queue != dict(pricing_5=[25, 599.65], discount_5=[25, 549.05],
                             pricing_6=[29, 618.85], pricing_10=[35, 618.87])):
        raise ValueError("Reassess the recommendations before updating the brief")
    width, height = A4
    pdf = Canvas(str(ROOT / "docs/Executive-brief.pdf"), pagesize=A4, invariant=1)
    pdf.setTitle("Pricing review | Commercial decision brief")
    pdf.setAuthor("Pricing Analysis")

    def block(y, h, color, x=0, w=width):
        pdf.setFillColor(HexColor(color))
        pdf.rect(x, height-y-h, w, h, fill=1, stroke=0)

    def line(y, text, size=11, color=INK, bold=False, x=38, right=False):
        font = "Helvetica-Bold" if bold else "Helvetica"
        length = pdf.stringWidth(text, font, size)
        if length > (x-25 if right else width-x-25):
            raise ValueError(text)
        pdf.setFont(font, size)
        pdf.setFillColor(HexColor(color))
        draw = pdf.drawRightString if right else pdf.drawString
        draw(x, height-y, text)

    block(0, 130, NAVY)
    line(32, "UK RETAIL     /     COMMERCIAL DECISION BRIEF                                SALES  +  FINANCE", 10, "#9BE0D3", True)
    line(73, "Keep prices steady. Test five reviews.", 26, "#FFFFFF", True)
    line(104, "Verify one buyer’s discount terms and test the review queue on new orders.", 13, "#FFFFFF")
    line(164, "01    One buyer explains the £27 difference", 17, NAVY, True)
    line(189, "UK customers bought 6,119 Red Retrospot Hand Warmers for £12,090.90 from September 2010")
    line(205, "to May 2011. Comparing small orders with £2.10 gives a £30 difference. One £3 comparison")
    line(221, "lacked sufficient history. All 17 supported exceptions belonged to one buyer on 1–2 December.")
    block(240, 85, SOFT, 38, width-76)
    line(262, "What changes if the buyer qualifies for volume terms?", 12, TEAL, True, 50)
    line(282, "The buyer took 30 units on day one and 78 on day two. Excluding buyer-days above 24", 11, INK, False, 50)
    line(298, "units removes the entire gap. Sales should check the purchase agreement before acting.", 11, INK, False, 50)
    line(350, "Excel illustration   /   108 units at £1.85", 11, TEAL, True)
    line(369, "At £2.00, a 5% volume decline, £1 unit cost and one £5 review imply £5.80 more contribution.")
    line(385, "At least 97 units must sell to preserve the original contribution. Actual demand response is unknown.")
    line(427, "02    A sixth slot costs more than it adds", 17, NAVY, True)
    line(451, "The separate backtest covered 20 other products. June–October 2011 selections were assessed")
    line(467, "against the following month. At five slots, 14 of 25 reviews had measurable follow-up.")
    block(483, 26, NAVY, 38, width-76)
    for x, label in [(50, "Monthly limit"), (259, "Reviews used"), (399, "Gap identified"), (544, "Net vs no reviews")]:
        line(500, label, 10, "#FFFFFF", True, x, x != 50)
    for i, cap in enumerate([5, 6, 10]):
        n, gap = queue[f"pricing_{cap}"]
        y = 528+i*25
        net = gap*.25 - n*5
        if not i:
            block(y-18, 25, SOFT, 38, width-76)
        for x, value in [(50, str(cap)), (259, str(n)), (399, f"£{gap:,.2f}"),
                         (544, f"(£{-net:,.2f})" if net < 0 else f"£{net:,.2f}")]:
            line(y, value, 11, NAVY, not i, x, x != 50)
    line(603, "Illustrative net contribution = 25% of observed gap less £5 per review. No price intervention was tested.", 10)
    line(633, "Pricing beat discount ranking by £50.60 at five slots. Removing one account and refilling its slots")
    line(649, "erased the lead in four of 15 tests. Keep discount ranking as a challenger in the pilot.")
    block(672, 95, NAVY, 38, width-76)
    line(696, "Approval requested    /    Five shadow reviews per month", 13, "#FFFFFF", True, 50)
    line(718, "Sales checks terms without changing prices. Finance records review costs. Analytics tracks", 10.5, "#FFFFFF", False, 50)
    line(734, "the sixth candidate and compares both rankings. Expand only if verified incremental", 10.5, "#FFFFFF", False, 50)
    line(750, "contribution covers the extra cost on fresh data.", 10.5, "#FFFFFF", False, 50)
    line(797, "Source   /   Daqing Chen, Online Retail II, UCI, CC BY 4.0    •    UK invoice and product aggregates", 9)
    line(815, "Evidence   /   Phase 1 investigation, matched review backtest and Excel Base case    •    All figures in GBP", 9)
    pdf.save()


if __name__ == "__main__":
    brief()
