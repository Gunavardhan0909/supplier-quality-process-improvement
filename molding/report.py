"""Generate a local Power BI Desktop project from the three reconciled tables."""

import json, base64, gzip, hashlib, csv
from pathlib import Path

BASE = Path(__file__).resolve().parent


def save(p, obj):
    p.parent.mkdir(exist_ok=True, parents=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def schema(s, v="1.0.0"):
    return {
        "$schema": f"https://developer.microsoft.com/json-schemas/fabric/{s}/{v}/schema.json"
    }


def definition(s, v="2.0.0"):
    return schema("item/report/definition/" + s, v)


def key(s):
    return hashlib.sha256(s.encode()).hexdigest()[:20]


def lit(x):
    return {"expr": {"Literal": {"Value": x}}}


def qstr(x):
    return lit("'" + x.replace("'", "''") + "'")


FILES = {"Runs": "conditions", "Alerts": "cases", "Weights": "reference_chart"}
STR = {"day", "condition", "phase", "status"}
REAL = {"weight", "center", "lcl", "ucl", "positive_mean"}


def extract():
    tables = {}
    data = {}
    for name, file in FILES.items():
        with (BASE / "results" / (file + ".csv")).open() as f:
            rows = csv.DictReader(f)
            tables[name] = {
                k: "string" if k in STR else "double" if k in REAL else "int64"
                for k in rows.fieldnames
            }
            data[name] = [
                {
                    k: None
                    if not v
                    else v
                    if k in STR
                    else float(v)
                    if k in REAL
                    else int(v)
                    for k, v in r.items()
                }
                for r in rows
            ]
    return tables, data


def project():
    tables, data = extract()
    measures = {
        "Runs": {
            "Total cycles": "SUM(Runs[cycles])",
            "Zero weights": "SUM(Runs[zero_count])",
            "Unresolved share": "DIVIDE([Zero weights],[Total cycles])",
            "Missing traces": "SUM(Runs[missing_traces])",
        },
        "Alerts": {
            "Review cases": "COUNTROWS(Alerts)",
            "Escalated cases": "COUNT(Alerts[escalate_at])",
            "Linked rows": "SUM(Alerts[zero_count])",
        },
        "Weights": {
            "Readings": "COUNT(Weights[weight])",
            "Signals": 'CALCULATE(COUNTROWS(Weights),KEEPFILTERS(Weights[status]="Signal"))',
            "Unknowns": 'CALCULATE(COUNTROWS(Weights),KEEPFILTERS(Weights[status]="Unknown"))',
            "Signal share": "DIVIDE([Signals],[Readings])",
            "Reading": "SELECTEDVALUE(Weights[weight])",
            "Lower limit": "SELECTEDVALUE(Weights[lcl])",
            "Upper limit": "SELECTEDVALUE(Weights[ucl])",
            "Average": "SELECTEDVALUE(Weights[center])",
        },
    }
    pb = BASE / "PowerBI"
    sm = pb / "Molding.SemanticModel"
    rr = pb / "Molding.Report"
    root = rr / "definition"
    save(
        pb / "Molding.pbip",
        {
            **schema("pbip/pbipProperties"),
            "version": "1.0",
            "artifacts": [{"report": {"path": rr.name}}],
            "settings": {"enableAutoRecovery": True},
        },
    )
    save(
        rr / "definition.pbir",
        {
            **schema("item/report/definitionProperties", "2.0.0"),
            "version": "4.0",
            "datasetReference": {"byPath": {"path": "../" + sm.name}},
        },
    )
    save(
        sm / "definition.pbism",
        {
            **schema("item/semanticModel/definitionProperties"),
            "version": "1.0",
            "settings": {},
        },
    )
    save(
        root / "version.json",
        {**definition("versionMetadata", "1.0.0"), "version": "2.0.0"},
    )
    save(
        root / "report.json",
        {
            **definition("report", "2.1.0"),
            "themeCollection": {
                "baseTheme": {
                    "name": "CY24SU10",
                    "reportVersionAtImport": "5.59",
                    "type": "SharedResources",
                }
            },
        },
    )

    rel = [
        dict(
            name="571a05a0-c4ee-48b8-99c7-3a8c4bc72556",
            fromTable="Alerts",
            fromColumn="condition",
            toTable="Runs",
            toColumn="condition",
            crossFilteringBehavior="oneDirection",
        )
    ]
    model = {
        "culture": "en-US",
        "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "sourceQueryCulture": "en-US",
        "tables": [],
        "relationships": rel,
    }
    dax = []
    for name, t in tables.items():
        payload = base64.b64encode(
            gzip.compress(
                json.dumps(data[name], separators=(",", ":")).encode(), mtime=0
            )
        ).decode()
        chunks = ",".join(
            '"' + payload[i : i + 15000] + '"' for i in range(0, len(payload), 15000)
        )
        cols = []
        types = []
        for k, typ in tables[name].items():
            mtype = {
                "int64": "Int64.Type",
                "double": "type number",
                "string": "type text",
            }[typ]
            cols.append(dict(name=k, sourceColumn=k, dataType=typ, summarizeBy="none"))
            types.append('{"' + k + '", ' + mtype + "}")
        expr = [
            "let",
            "  Data = Text.Combine({" + chunks + "}),",
            "  Rows = Json.Document(Binary.Decompress(Binary.FromText(Data, BinaryEncoding.Base64), Compression.GZip)),",
            "  Typed = Table.TransformColumnTypes(Table.FromRecords(Rows), {"
            + ", ".join(types)
            + '}, "en-US")',
            "in",
            "  Typed",
        ]
        ms = [
            dict(
                name=m,
                expression=v,
                formatString="0.0%"
                if "share" in m
                else "0.000"
                if name == "Weights"
                and m in ("Reading", "Lower limit", "Upper limit", "Average")
                else "#,0",
            )
            for m, v in measures[name].items()
        ]
        dax.extend([f"MEASURE '{name}'[{m}] = {v}" for m, v in measures[name].items()])
        model["tables"].append(
            dict(
                name=name,
                columns=cols,
                measures=ms,
                partitions=[
                    dict(
                        name=name,
                        mode="import",
                        source={"type": "m", "expression": expr},
                    )
                ],
            )
        )
    save(sm / "model.bim", dict(name="Molding", compatibilityLevel=1600, model=model))
    (pb / "Measures.dax").write_text(
        "DEFINE\n    "
        + "\n    ".join(dax)
        + '\nEVALUATE ROW("Cycles", [Total cycles], "Flags", [Zero weights], "Cases", [Review cases], "Escalations", [Escalated cases], "Chart signals", [Signals])\n'
    )

    def field(ref):
        table, k = ref.split(".")
        kind = "Measure" if k in measures[table] else "Column"
        assert kind == "Measure" or k in tables[table], ref
        return {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": k}}

    def project_field(ref):
        return {
            "field": field(ref),
            "queryRef": ref,
            "nativeQueryRef": ref.split(".")[1],
        }

    pages = []

    def page(name):
        nonlocal pid, seq
        pid = key(name)
        pages.append(pid)
        seq = 0
        save(
            root / "pages" / pid / "page.json",
            {
                **definition("page"),
                "name": pid,
                "displayName": name,
                "displayOption": "FitToPage",
                "width": 1280,
                "height": 720,
            },
        )

    def visual(typ, x, y, w, h, title, fields, sort=None):
        nonlocal seq
        seq += 1
        vid = key(pid + "-" + str(seq))
        query = {
            "queryState": {
                k: {"projections": [project_field(r) for r in refs]}
                for k, refs in fields.items()
            }
        }
        if sort:
            query["sortDefinition"] = {
                "sort": [{"field": field(sort[0]), "direction": sort[1]}]
            }
        obj = {
            "background": [
                {
                    "properties": {
                        "show": lit("true"),
                        "transparency": lit("0D"),
                        "color": {
                            "solid": {
                                "color": qstr("#EDF5F5" if typ == "card" else "#F8FAFC")
                            }
                        },
                    }
                }
            ]
        }
        if title:
            obj["title"] = [
                {
                    "properties": {
                        "show": lit("true"),
                        "text": qstr(title),
                        "fontSize": lit("12D"),
                        "fontColor": {"solid": {"color": qstr("#17344B")}},
                    }
                }
            ]
        v = {"visualType": typ, "query": query, "visualContainerObjects": obj}
        save(
            root / "pages" / pid / "visuals" / vid / "visual.json",
            {
                **definition("visualContainer", "2.1.0"),
                "name": vid,
                "position": dict(
                    x=x, y=y, width=w, height=h, z=seq * 1000, tabOrder=seq * 1000
                ),
                "visual": v,
            },
        )

    def cards(*refs):
        for j, r in enumerate(refs):
            visual("card", 20 + 312 * j, 16, 302, 105, None, {"Values": [r]})

    def chart(side, title, cat, refs, typ="clusteredBarChart", asc=False):
        visual(
            typ,
            20 + 624 * side,
            135,
            614,
            278,
            title,
            {"Category": [cat], "Y": refs},
            (cat, "Ascending") if asc else (refs[0], "Descending"),
        )

    def table(title, refs):
        visual("tableEx", 20, 427, 1238, 274, title, {"Values": refs})

    pid = ""
    seq = 0

    page("01   Review workload  |  All conditions")
    cards(
        "Runs.Total cycles",
        "Runs.Zero weights",
        "Alerts.Review cases",
        "Alerts.Escalated cases",
    )
    chart(0, "Zero weights by condition", "Runs.condition", ["Runs.Zero weights"])
    chart(
        1,
        "Cases by date",
        "Alerts.day",
        ["Alerts.Review cases"],
        "clusteredColumnChart",
        True,
    )
    table(
        "Investigation log   /   One row per continuous run within a day and condition",
        [
            "Alerts.case_id",
            "Alerts.day",
            "Runs.condition",
            "Alerts.first_cycle",
            "Alerts.last_cycle",
            "Alerts.zero_count",
            "Alerts.missing_traces",
            "Alerts.escalate_at",
        ],
    )
    page("02   Provisional control limits  |  Reference 03")
    cards(
        "Weights.Readings",
        "Weights.Unknowns",
        "Weights.Signals",
        "Weights.Signal share",
    )
    chart(
        0,
        "Weight by cycle and provisional limits",
        "Weights.cycle",
        [
            "Weights.Reading",
            "Weights.Lower limit",
            "Weights.Average",
            "Weights.Upper limit",
        ],
        "lineChart",
        True,
    )
    chart(
        1,
        "Signals by phase   /   First 250 IDs used for fitting",
        "Weights.phase",
        ["Weights.Signals"],
        "clusteredColumnChart",
        True,
    )
    table(
        "Investigate the baseline before adopting these limits   /   Blank weights need review",
        [
            "Weights.phase",
            "Weights.cycle",
            "Weights.Reading",
            "Weights.Lower limit",
            "Weights.Upper limit",
            "Weights.status",
        ],
    )
    save(
        root / "pages" / "pages.json",
        {
            **definition("pagesMetadata", "1.0.0"),
            "pageOrder": pages,
            "activePageName": pages[0],
        },
    )


if __name__ == "__main__":
    project()
