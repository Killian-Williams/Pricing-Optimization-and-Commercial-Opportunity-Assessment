import json
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

import build_dashboard as bi


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


class DashboardTests(unittest.TestCase):
    def test_snapshot(self):
        data = bi.build()
        self.assertEqual(read(bi.MODEL / "model.bim")["model"]["tables"], bi.model(data))
        with TemporaryDirectory() as folder, patch.object(bi, "DEF", Path(folder)):
            bi.report(bi.pages(data))
            generated = {p.relative_to(folder): read(p) for p in Path(folder).rglob("*.json")}
        self.assertEqual(generated, {p.relative_to(bi.DEF): read(p) for p in bi.DEF.rglob("*.json")})

    def test_bindings_and_layout(self):
        fields = {(t["name"], kind, f["name"]) for t in read(bi.MODEL / "model.bim")["model"]["tables"]
                  for kind in ("Column", "Measure") for f in t[kind.lower() + "s"]}
        pages = bi.DEF / "pages"
        order = read(pages / "pages.json")["pageOrder"]
        self.assertEqual(len(set(order)), 4)
        for key in order:
            page = read(pages / key / "page.json")
            boxes = []
            for path in (pages / key / "visuals").glob("*/visual.json"):
                visual = read(path)
                pos = visual["position"]
                x, y = pos["x"], pos["y"]
                w, h = x + pos["width"], y + pos["height"]
                self.assertTrue(0 <= x < w <= page["width"] and 0 <= y < h <= page["height"])
                for a, b, c, d in boxes:
                    self.assertTrue(x >= c or y >= d or w <= a or h <= b, path)
                boxes.append((x, y, w, h))
                for role in visual["visual"].get("query", {}).get("queryState", {}).values():
                    for item in role["projections"]:
                        ((kind, f),) = item["field"].items()
                        table = f["Expression"]["SourceRef"]["Entity"]
                        self.assertIn((table, kind, f["Property"]), fields)
            self.assertGreaterEqual(len(boxes), 4)
