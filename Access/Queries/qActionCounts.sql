SELECT FindingID, Count(*) AS ActionCount,
Sum(IIf(Kind='Corrective',1,0)) AS CorrectiveCount,
Sum(IIf(Stage<>'Verified',1,0)) AS StillOpen
FROM tblActions GROUP BY FindingID;
