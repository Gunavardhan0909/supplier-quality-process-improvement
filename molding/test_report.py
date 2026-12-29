import base64, gzip, json, re, unittest
from report import BASE, extract

PB = BASE / "PowerBI"
REPORT = PB / "Molding.Report/definition"


def read(path):
    return json.loads(path.read_text())


class TestReport(unittest.TestCase):
    def test_imports(self):
        schema, data = extract()
        t = read(PB / "Molding.SemanticModel/model.bim")["model"]
        self.assertEqual(len(t["tables"]), 3)
        for table in t["tables"]:
            m = table["partitions"][0]["source"]["expression"][1]
            body = "".join(re.findall('"([A-Za-z0-9+/=]+)"', m))
            self.assertEqual(
                json.loads(gzip.decompress(base64.b64decode(body))), data[table["name"]]
            )
        self.assertEqual(len(t["relationships"]), 1)
        domain = {r["condition"] for r in data["Runs"]}
        self.assertEqual(len(domain), len(data["Runs"]))
        self.assertTrue(all(r["condition"] in domain for r in data["Alerts"]))
        self.assertEqual(sum(r["zero_count"] for r in data["Alerts"]), 2853)
        self.assertEqual(sum(r["escalate_at"] is not None for r in data["Alerts"]), 4)

    def test_visual_bindings(self):
        fields = {
            t["name"]: {k: {x["name"] for x in t[k]} for k in ("columns", "measures")}
            for t in read(PB / "Molding.SemanticModel/model.bim")["model"]["tables"]
        }
        pages = read(REPORT / "pages/pages.json")["pageOrder"]
        self.assertEqual(len(pages), 2)
        for pid in pages:
            root = REPORT / "pages" / pid
            layout = read(root / "page.json")
            visuals = list(root.glob("visuals/*/visual.json"))
            self.assertEqual(len(visuals), 7)
            for file in visuals:
                visual = read(file)
                p = visual["position"]
                for x, w in [("x", "width"), ("y", "height")]:
                    self.assertTrue(0 <= p[x] < p[x] + p[w] <= layout[w])
                for role in visual["visual"]["query"]["queryState"].values():
                    for ref in role["projections"]:
                        kind, binding = next(iter(ref["field"].items()))
                        tbl = binding["Expression"]["SourceRef"]["Entity"]
                        self.assertIn(
                            binding["Property"], fields[tbl][kind.lower() + "s"]
                        )

    def test_expected_cards(self):
        _, data = extract()
        self.assertEqual(sum(x["cycles"] for x in data["Runs"]), 7861)
        self.assertEqual(sum(x["zero_count"] for x in data["Runs"]), 2853)
        self.assertEqual(len(data["Alerts"]), 76)
        self.assertEqual(sum(r["weight"] is not None for r in data["Weights"]), 755)
        self.assertEqual(sum(r["status"] == "Signal" for r in data["Weights"]), 17)


if __name__ == "__main__":
    unittest.main()
