SELECT Market,Brand, Signal, Count(*) AS NoticeCount, Min(IssueDate) AS FirstNotice, Max(IssueDate) AS LastNotice
FROM tblNotices GROUP BY Market,Brand, Signal HAVING Count(*)>1;
