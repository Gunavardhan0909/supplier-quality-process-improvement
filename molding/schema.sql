PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS source(
  batch TEXT PRIMARY KEY, input_hash TEXT NOT NULL UNIQUE, row_count INTEGER NOT NULL CHECK(row_count>0)
);
CREATE TABLE IF NOT EXISTS condition_name(
  name TEXT PRIMARY KEY CHECK(length(trim(name))>0)
);
CREATE TABLE IF NOT EXISTS cycle(
  batch TEXT NOT NULL REFERENCES source(batch),
  cycle_id INTEGER NOT NULL CHECK(cycle_id>0),
  recipe TEXT NOT NULL REFERENCES condition_name(name),
  day TEXT NOT NULL CHECK(date(day) IS NOT NULL AND day=date(day)),
  weight_raw REAL NOT NULL CHECK(weight_raw>=0),
  trace_missing INTEGER NOT NULL CHECK(trace_missing IN(0,1)),
  q304 INTEGER NOT NULL CHECK(q304>=0),
  PRIMARY KEY(batch,cycle_id)
);
CREATE INDEX IF NOT EXISTS by_condition ON cycle(batch,recipe,cycle_id);
CREATE VIEW IF NOT EXISTS reading AS
 SELECT *,NULLIF(weight_raw,0) AS usable_weight, CAST(weight_raw=0 AS INTEGER) AS needs_review
 FROM cycle;
CREATE VIEW IF NOT EXISTS coverage AS
 SELECT batch,recipe,COUNT(*) AS cycles,SUM(needs_review) AS zero_rows,
        SUM(trace_missing) AS missing_traces, SUM(needs_review*trace_missing) AS both_flags,
        COUNT(usable_weight) AS positive_rows,AVG(usable_weight) AS positive_mean
 FROM reading GROUP BY batch,recipe;
