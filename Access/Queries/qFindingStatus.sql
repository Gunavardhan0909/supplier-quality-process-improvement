SELECT f.FindingID, f.AuditID, f.RecallID, f.Summary, f.Severity, f.OwnerID, f.FoundOn,
IIf(i.InvestigationID Is Null,'Missing',i.Conclusion) AS CauseState,
IIf(c.FindingID Is Null,0,c.StillOpen) AS OpenActions,
IIf(i.Conclusion='Confirmed' AND c.CorrectiveCount>0 AND c.StillOpen=0,'Closed','Open') AS FindingState
FROM (tblFindings AS f LEFT JOIN tblInvestigations AS i ON f.FindingID=i.FindingID)
LEFT JOIN qActionCounts AS c ON f.FindingID=c.FindingID;
