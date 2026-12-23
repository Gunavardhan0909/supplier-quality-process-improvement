-- Test every way to retain both intake controls and choose two of the other three.
-- Each lot would be missed only if the omitted record was its sole gap.
WITH solo AS (
  SELECT Units,
         CASE WHEN Weld='Gap' THEN 'Tool history'
              WHEN Material='Gap' THEN 'Material approval'
              ELSE 'Debris control' END AS omitted
  FROM qAdditionalHolds
  WHERE (Weld='Gap')+(Material='Gap')+(Debris='Gap') = 1
)
SELECT omitted, count(*) AS missed_lots, sum(Units) AS units_in_missed_lots
FROM solo GROUP BY omitted ORDER BY missed_lots, omitted;

-- Nine timing scenarios. Keep the same arrival sequence and allocate 110 min/week.
WITH RECURSIVE
screen(minutes) AS (VALUES(2),(3),(4)),
followup(minutes) AS (VALUES(10),(20),(30)),
weekly AS (
  SELECT WeekNo, lots, added FROM qWeeklyCapacity WHERE capacity=110
),
simulation(screen_min, followup_min, week, demand, backlog) AS (
  SELECT s.minutes, f.minutes, 0, 0, 0 FROM screen s CROSS JOIN followup f
  UNION ALL
  SELECT screen_min, followup_min, w.WeekNo,
         screen_min*w.lots + followup_min*w.added,
         max(0, backlog + screen_min*w.lots + followup_min*w.added - 110)
  FROM simulation JOIN weekly w ON w.WeekNo=week+1
)
SELECT screen_min, followup_min, sum(demand) AS total_min, max(demand) AS peak_min,
       max(backlog) AS max_queue_min, max(CASE WHEN week=6 THEN backlog END) AS final_queue_min
FROM simulation GROUP BY screen_min,followup_min ORDER BY screen_min,followup_min;
