SELECT a.*, s.ReviewDate,
IIf(a.Stage='Verified','Verified',IIf(a.TargetDate<s.ReviewDate,'Overdue',IIf(a.TargetDate=s.ReviewDate,'Due today','Upcoming'))) AS DueState,
IIf(a.Stage<>'Verified' AND a.TargetDate<s.ReviewDate,DateDiff('d',a.TargetDate,s.ReviewDate),0) AS DaysLate
FROM qActionLinks AS a, [tblSettings] AS s
WHERE s.SettingID='Main';
