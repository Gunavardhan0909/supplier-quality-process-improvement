SELECT Supplier, Count(*) AS LotsReviewed, Sum(IIf(BasicCheck='Hold',1,0)) AS BasicHolds,
Sum(IIf(FullCheck='Hold',1,0)) AS FullHolds,
Sum(IIf(FullCheck='Hold' AND BasicCheck='Review',[Units],0)) AS AddedUnits FROM qLotControls GROUP BY Supplier;
