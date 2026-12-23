SELECT OwnerID, ActionOwner, Count(*) AS OpenCount,
Sum(IIf(DaysLate>0,1,0)) AS OverdueCount, Min(TargetDate) AS FirstDeadline
FROM qActionRegister WHERE Stage<>'Verified'
GROUP BY OwnerID, ActionOwner ORDER BY Sum(IIf(DaysLate>0,1,0)) DESC, Count(*) DESC;
