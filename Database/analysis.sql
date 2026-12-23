-- The three views below are SQLite extensions to the 15 shared Access queries.
-- One count per lot even when the file has several evidence gaps.
CREATE VIEW qRuleComparison AS
WITH classified AS (
 SELECT LotID, Units, WeekNo, Supplier,
        BasicCheck = 'Hold' AS two_hold,
        BasicCheck = 'Hold' OR Weld = 'Gap' OR Material = 'Gap' AS four_hold,
        FullCheck = 'Hold' AS five_hold
 FROM qLotControls
)
SELECT 2 AS checks, sum(two_hold) AS holds, sum(five_hold - two_hold) AS missed,
       0 AS extra_units FROM classified
UNION ALL
SELECT 4, sum(four_hold), sum(five_hold - four_hold), sum(Units * (four_hold - two_hold))
 FROM classified
UNION ALL
SELECT 5, sum(five_hold), 0, sum(Units * (five_hold - two_hold)) FROM classified;

-- A model is specific to a brand and jurisdiction. Preserve every suffix.
CREATE VIEW qRepeatedModels AS
SELECT Market, upper(trim(Brand)) AS Brand, ModelCode, count(*) AS NoticeCount,
       min(IssueDate) AS FirstNotice, max(IssueDate) AS LastNotice
FROM tblNotices JOIN tblNoticeModels USING(RecallID)
GROUP BY Market, upper(trim(Brand)), ModelCode HAVING count(*) > 1;

-- Work minutes above the two-check baseline, assuming six consecutive weeks.
-- Unused time expires. The next week inherits only unfinished work.
CREATE VIEW qWeeklyCapacity AS
WITH RECURSIVE
weekly AS (
 SELECT WeekNo, count(*) AS lots,
        sum(BasicCheck = 'Review' AND FullCheck = 'Hold') AS added
 FROM qLotControls GROUP BY WeekNo
),
demand AS (
 SELECT WeekNo, lots, added, 3 * lots + 20 * added AS minutes FROM weekly
),
budget(capacity) AS (VALUES(80), (90), (100), (110)),
queue(WeekNo, capacity, backlog) AS (
 SELECT 0, capacity, 0 FROM budget
 UNION ALL
 SELECT d.WeekNo, q.capacity, max(0, q.backlog + d.minutes - q.capacity)
 FROM queue q JOIN demand d ON d.WeekNo=q.WeekNo+1
)
SELECT WeekNo, lots, added, minutes, capacity, backlog
FROM queue JOIN demand USING(WeekNo) ORDER BY capacity, WeekNo;
