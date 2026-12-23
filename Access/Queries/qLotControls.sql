SELECT l.*,
IIf([Certificate]='OK' AND [Trace]='OK','Review','Hold') AS BasicCheck,
IIf([Certificate]='OK' AND [Trace]='OK' AND [Weld]='OK' AND [Material]='OK' AND [Debris]='OK','Review','Hold') AS FullCheck
FROM tblLots AS l;
