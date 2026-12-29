-- Retain all cycles when checking adjacency. Filtering before LAG would bridge gaps.
WITH prior AS (
 SELECT *,lag(cycle_id) OVER w AS last_id,lag(needs_review) OVER w AS last_flag,
        lag(day) OVER w AS last_day,lag(recipe) OVER w AS last_condition
 FROM reading WINDOW w AS (PARTITION BY batch ORDER BY cycle_id)
), starts AS (
 SELECT *,CASE WHEN needs_review=1 AND last_flag=1 AND last_id+1=cycle_id
       AND day=last_day AND recipe=last_condition THEN 0 ELSE needs_review END AS new_case
 FROM prior
), groups AS (
 SELECT *,sum(new_case) OVER(PARTITION BY batch ORDER BY cycle_id ROWS UNBOUNDED PRECEDING) AS case_no
 FROM starts
)
SELECT batch,case_no,day,recipe,min(cycle_id) AS opened_at,max(cycle_id) AS last_affected,
       count(*) AS linked_rows,sum(trace_missing) AS missing_traces,
       CASE WHEN count(*)>=3 THEN min(cycle_id)+2 END AS escalation_at
FROM groups WHERE needs_review=1 GROUP BY batch,case_no,day,recipe ORDER BY batch,case_no;
