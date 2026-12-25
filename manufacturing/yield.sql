-- Each day is weighted by actual tests, including in the rolling statistic.
WITH day_counts AS (
 SELECT substr(stamp,1,10) AS day, COUNT(*) AS n, SUM(failed) AS k,
        SUM(missing) AS missing
 FROM test GROUP BY 1
)
SELECT day,n,k,missing,
       1.0*SUM(k) OVER recent / SUM(n) OVER recent AS trailing
FROM day_counts
WINDOW recent AS (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
ORDER BY day;
