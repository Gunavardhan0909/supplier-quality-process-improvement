"""Reproduce the supplier documentation case. Requires Python 3.9+ and SQLite 3.32+."""
from pathlib import Path
import argparse
import base64
import csv
from datetime import date
import itertools
import json
import math
import re
import sqlite3
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'Data'
CHECKS = ('Certificate', 'Trace', 'Weld', 'Material', 'Debris')
PK = dict(Settings='SettingID', People='PersonID', Notices='RecallID', Audits='AuditID',
          Findings='FindingID', Investigations='InvestigationID', Actions='ActionID', Lots='LotID')
PARENTS = dict(AnalystID='People', AuditorID='People', ReviewerID='People', OwnerID='People',
               AuditID='Audits', FindingID='Findings', RecallID='Notices', RelatedID='Notices')
OPTIONAL = {'USUnits', 'Reports', 'RelatedID', 'CompletedOn', 'ReviewerID', 'VerifiedOn', 'Effectiveness'}
NUMERIC = {'Units', 'WeekNo', 'USUnits', 'Reports'}
RULES = {
    'Settings': ["SettingID='Main'"],
    'Notices': ["Market IN ('US','JP')", "RelatedID IS NULL OR RelatedID<>RecallID",
                "Market='JP' OR (USUnits IS NOT NULL AND Reports IS NOT NULL AND USUnits>=0 AND Reports>=0)"],
    'Lots': ["WeekNo BETWEEN 1 AND 6", "Units>0"] + [f"{k} IN ('Gap','OK')" for k in CHECKS],
    'Investigations': ["Conclusion IN ('Confirmed','Hypothesis')"],
    'Actions': ["TargetDate>=AssignedOn", "ReviewerID IS NULL OR ReviewerID<>OwnerID",
                "Kind IN ('Investigation','Corrective','Preventive')",
                """(Stage IN ('Open','In progress') AND CompletedOn IS NULL
                    AND VerifiedOn IS NULL AND Effectiveness IS NULL)
                OR (CompletedOn IS NOT NULL AND CompletedOn>=AssignedOn AND Evidence IS NOT NULL
                    AND ReviewerID IS NOT NULL AND ((Stage='Awaiting review' AND VerifiedOn IS NULL
                    AND Effectiveness IS NULL) OR (Stage IN ('Verified','Reopened') AND VerifiedOn IS NOT NULL
                    AND VerifiedOn>=CompletedOn AND Effectiveness IS NOT NULL)))"""],
}


def require(test, message):
    if not test:
        raise ValueError(message)


def read_csv(name):
    with (DATA / name).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def normalize(key, value):
    if value in (None, ''):
        return None
    if key in NUMERIC:
        require(type(value) is int, f'Expected integer in {key}')
    else:
        require(isinstance(value, str) and value.strip(), f'Expected text in {key}')
    if key.endswith(('Date', 'On')):
        return date.fromisoformat(value).isoformat()
    return value


def migrate(db, register):
    require(set(register) == set(PK), 'Unexpected source tables')
    db.execute('PRAGMA foreign_keys = ON')
    for table, primary in PK.items():
        rows = register[table]
        cols = list(rows[0])
        require(all(re.fullmatch('[A-Za-z][A-Za-z0-9]*', c) for c in cols), 'Invalid column')
        defs = []
        for col in cols:
            part = f'[{col}] ' + ('INTEGER' if col in NUMERIC else 'TEXT')
            if col not in OPTIONAL and (table, col) != ('Actions', 'Evidence'):
                part += ' NOT NULL'
            if col == primary:
                part += ' PRIMARY KEY'
            elif col in PARENTS:
                parent = PARENTS[col]
                part += f' REFERENCES tbl{parent}({PK[parent]}) DEFERRABLE INITIALLY DEFERRED'
            defs.append(part)
        defs.extend(f'CHECK ({rule})' for rule in RULES.get(table, []))
        db.execute(f'CREATE TABLE tbl{table} (' + ','.join(defs) + ')')
        for row in rows:
            require(set(row) == set(cols), f'Field mismatch in {table}')
            db.execute(f'INSERT INTO tbl{table} VALUES (' + ','.join('?' for c in cols) + ')',
                       [normalize(c, row[c]) for c in cols])
        require(db.execute(f'SELECT COUNT(*) FROM tbl{table}').fetchone()[0] == len(rows), table)
    db.execute('CREATE UNIQUE INDEX one_investigation ON tblInvestigations(FindingID)')
    db.execute('''CREATE TABLE tblNoticeModels (
        RecallID TEXT NOT NULL REFERENCES tblNotices(RecallID),
        ModelCode TEXT NOT NULL CHECK(length(ModelCode)>0), PRIMARY KEY (RecallID,ModelCode))''')
    for row in register['Notices']:
        codes = sorted({s.strip().upper() for s in row['Models'].split(',')})
        db.executemany('INSERT INTO tblNoticeModels VALUES (?,?)', [(row['RecallID'], c) for c in codes])
    db.commit()
    require(not db.execute('PRAGMA foreign_key_check').fetchall(), 'Unresolved relationship')
    queries = sorted((ROOT / 'Access/Queries').glob('q*.sql'))
    require(len(queries) == 15, 'Missing Access query')
    for path in queries:
        stmt = path.read_text(encoding='utf-8-sig')
        # Both engines support IIf. Replace the sole Access date expression with whole ISO days.
        stmt = stmt.replace("DateDiff('d',a.TargetDate,s.ReviewDate)",
                            "CAST(julianday(s.ReviewDate)-julianday(a.TargetDate) AS INTEGER)")
        db.execute(f'CREATE VIEW {path.stem} AS ' + stmt)
    db.executescript((ROOT / 'Database/analysis.sql').read_text(encoding='utf8'))
    db.executescript((ROOT / 'Database/verification.sql').read_text(encoding='utf8'))
    expected = set(db.execute("SELECT ActionID, ReviewerID, VerifiedOn, 'Pass', Effectiveness FROM tblActions WHERE Stage='Verified'"))
    events = [tuple(r[k] for k in ('ActionID','ReviewerID','ReviewedOn','Outcome','Evidence'))
              for r in read_csv('ReviewOutcomes.csv')]
    require(len(events) == len(expected) and set(events) == expected, 'Unreconciled historical verification')
    db.executemany('INSERT INTO tblReviewEvents(ActionID,ReviewerID,ReviewedOn,Outcome,Evidence) VALUES(?,?,?,?,?)', events)
    db.commit()
    for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='view'"):
        db.execute('SELECT * FROM ' + name).fetchall()
    require(db.execute('PRAGMA integrity_check').fetchone() == ('ok',), 'Database integrity')
    print('PASS  127 records across 8 registers, 1 model bridge, 3 migrated reviews, 19 views')


def validate_data(db, data):
    for name, source in [('Source_Register.csv', 'Notices'), ('Lot_Fixtures.csv', 'Lots')]:
        flat = [{k: '' if v is None else str(v) for k, v in row.items()} for row in data[source]]
        require(read_csv(name) == flat, name + ' differs from the register')
    require([len(data[t]) for t in PK] == [1, 6, 15, 6, 11, 10, 18, 60], 'Source counts')
    require(len({r['Receipt'] for r in read_csv('Receipt_Fixtures.csv')}) == 30, 'Receipt keys')

    def compare(query, expected):
        actual = db.execute(query).fetchall()
        require(actual == expected, f'{query} returned {actual}, expected {expected}')

    compare('SELECT COUNT(*) FROM tblNoticeModels', [(33,)])
    compare('SELECT Market, ModelCode FROM qRepeatedModels ORDER BY 1,2',
            [('JP','A1642'), ('JP','A1647'), ('US','A1647'), ('US','A1652')])
    compare('SELECT checks,holds,missed FROM qRuleComparison ORDER BY checks', [(2,6,17),(4,19,4),(5,23,0)])
    compare('SELECT COUNT(*),SUM(Units) FROM qAdditionalHolds', [(17,3325)])
    compare("SELECT COUNT(*) FROM qTimelineExceptions", [(0,)])
    compare('SELECT ActionID,DaysLate FROM qOverdue ORDER BY DaysLate DESC',
            [('CA03',18),('CA05',7),('CA08',4),('CA10',2)])
    compare('SELECT SUM(OpenCount),SUM(OverdueCount) FROM qOpenByOwner', [(15,4)])
    compare("SELECT FindingID FROM qFindingStatus WHERE FindingState='Closed' ORDER BY FindingID", [('NC01',),('NC02',)])
    compare('SELECT COUNT(*) FROM qNeedsInvestigation', [(5,)])
    compare('SELECT COUNT(*) FROM qAwaitingReview', [(2,)])
    compare('SELECT COUNT(*) FROM qSourceTrace', [(11,)])
    compare('SELECT COUNT(*) FROM qAuditSummary', [(6,)])
    compare('SELECT capacity, sum(minutes), max(backlog), sum(backlog>0), max(CASE WHEN WeekNo=6 THEN backlog END) '
            'FROM qWeeklyCapacity GROUP BY capacity ORDER BY capacity',
            [(80,520,50,4,50),(90,520,20,3,20),(100,520,10,1,0),(110,520,0,0,0)])
    require(math.ceil(math.log(.05)/math.log(.95)) == 59, 'Pilot sample threshold')
    print('PASS  17 additional lot holds, 3,325 units, 520 minutes, 4 overdue actions, 9 open findings')

    # Challenge the actual lot view and roll the changes back before exporting.
    trials = read_csv('Control_Tests.csv')
    combos = [tuple(r[c] for c in CHECKS) for r in trials]
    require(len(trials) == 32 and set(combos) == set(itertools.product(('OK','Gap'), repeat=5)), 'Test coverage')
    db.execute('SAVEPOINT test')
    for trial, inputs in zip(trials, combos):
        db.execute("UPDATE tblLots SET Certificate=?,Trace=?,Weld=?,Material=?,Debris=? WHERE LotID='L001'", inputs)
        compare("SELECT FullCheck FROM qLotControls WHERE LotID='L001'", [(trial['Expected'],)])
    db.execute("UPDATE tblSettings SET ReviewDate='2026-12-17'")
    compare('SELECT COUNT(*) FROM qOverdue', [(3,)])
    for statement in ["UPDATE tblActions SET ReviewerID=OwnerID WHERE ActionID='CA05'",
                      "UPDATE tblLots SET Units=0 WHERE LotID='L001'",
                      "UPDATE tblLots SET LotID='L002' WHERE LotID='L001'"]:
        try:
            db.execute(statement)
        except sqlite3.IntegrityError:
            continue
        raise ValueError('An invalid edit succeeded')
    db.execute('ROLLBACK TO test')
    db.execute('RELEASE test')
    compare('SELECT COUNT(*),SUM(Units) FROM qAdditionalHolds', [(17,3325)])
    print('PASS  32 input combinations, date rollover, self-review, zero units and duplicate keys')


def check_files(data):
    with zipfile.ZipFile(ROOT / 'Supplier_Quality.xlsx') as book:
        require(book.testzip() is None, 'Excel archive')
        strings = [''.join(t.itertext()) for t in ET.fromstring(book.read('xl/sharedStrings.xml'))]
        sheets = ET.fromstring(book.read('xl/workbook.xml')).findall('.//{*}sheet')
        require(len(sheets) == 16, 'Sheet count')
        cells = {}
        for idx, sheet in enumerate(sheets, 1):
            root = ET.fromstring(book.read(f'xl/worksheets/sheet{idx}.xml'))
            require(not root.findall('.//{*}c[@t="e"]'), sheet.get('name') + ' formula errors')
            for cell in root.findall('.//{*}c'):
                value = cell.findtext('{*}v')
                if value:
                    cells[sheet.get('name'), cell.get('r')] = strings[int(value)] if cell.get('t')=='s' else value
        for addr, value in {'B9':60,'C9':6,'D9':23,'E9':17,'F9':3325,'H9':110,'K9':50,
                            'C25':15,'D25':4,'E25':2,'F25':9,'I25':59,'J25':0}.items():
            require(float(cells['Dashboard', addr]) == value, 'Dashboard '+addr)
        for row in range(7,20):
            require(cells['Checks',f'D{row}']=='OK', f'Workbook check {row}')
    model = json.loads((ROOT / 'PowerBI/Quality.SemanticModel/model.bim').read_text(encoding='utf8'))['model']
    source = next(e for e in model['expressions'] if e['name']=='ReadRegister')
    seed = re.search(r'Binary.FromText\("([^"]+)', '\n'.join(source['expression']))[1]
    require(json.loads(base64.b64decode(seed)) == data, 'Power BI embedded register')
    fields = {t['name']:{f['name'] for f in t['columns']+t.get('measures',[])} for t in model['tables']}
    for rel in model['relationships']:
        for key in ['from','to']:
            require(rel[key+'Column'] in fields[rel[key+'Table']], 'Model relationship')
    visuals = list((ROOT / 'PowerBI').rglob('visual.json'))
    require(len(visuals)==28, 'Visual count')
    for file in visuals:
        for role in json.loads(file.read_text(encoding='utf8'))['visual']['query']['queryState'].values():
            for item in role['projections']:
                name, field = item['queryRef'].split('.',1)
                require(field in fields[name], 'Unresolved binding '+item['queryRef'])
    print('PASS  Excel saved values and 13 checks, Power BI embedded records and 28 visual bindings')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path, help='Write a new SQLite database after all checks pass')
    args = parser.parse_args()
    require(sqlite3.sqlite_version_info >= (3,32,0), 'SQLite 3.32 or higher required')
    data = json.loads((DATA / 'Register.json').read_text(encoding='utf8'))
    db = sqlite3.connect(':memory:')
    migrate(db, data)
    validate_data(db, data)
    check_files(data)
    if args.save:
        with args.save.open('xb'):
            pass
        out = sqlite3.connect(args.save)
        try:
            db.backup(out)
        finally:
            out.close()
        print('Saved', args.save)
    db.close()


if __name__ == '__main__':
    main()
