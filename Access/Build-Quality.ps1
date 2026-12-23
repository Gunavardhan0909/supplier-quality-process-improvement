# Requires full desktop Microsoft Access on Windows. No macros, downloads or elevated privileges.
[CmdletBinding()]
param(
  [string]$DataFile = (Join-Path $PSScriptRoot '..\Data\Register.json'),
  [string]$OutputFile = (Join-Path $PSScriptRoot 'Quality_Desk.accdb')
)
$ErrorActionPreference = 'Stop'
$demo = -not $PSBoundParameters.ContainsKey('DataFile')
$OutputFile = [IO.Path]::GetFullPath($OutputFile)
if ([IO.Path]::GetExtension($OutputFile) -ne '.accdb') {throw 'Choose an .accdb output file.'}
if (Test-Path -LiteralPath $OutputFile) {throw 'That file already exists. Specify a different -OutputFile.'}
$directory = [IO.Path]::GetDirectoryName($OutputFile)
if (-not (Test-Path -LiteralPath $directory -PathType Container)) {throw 'Choose an existing folder.'}
$temp = Join-Path $directory ('Building_' + [guid]::NewGuid().ToString('N') + '.accdb')
$seed = Get-Content -Raw -Encoding UTF8 -LiteralPath $DataFile | ConvertFrom-Json
$structure = [ordered]@{
 Settings = @('SettingID','ReviewDate')
 People = @('PersonID','FullName','Team','JobTitle')
 Notices = @('RecallID','IssueDate','Brand','Models','USUnits','Reports','Signal','EvidenceNote','RelatedID','SourceURL','Market')
 Audits = @('AuditID','Title','Area','AuditorID','AuditDate','Criteria','Scope','Stage')
 Findings = @('FindingID','AuditID','RecallID','Summary','Requirement','Evidence','Severity','OwnerID','FoundOn','Containment')
 Investigations = @('InvestigationID','FindingID','AnalystID','InvestigatedOn','Why1','Why2','Why3','Why4','Why5','Cause','Proof','Conclusion')
 Actions = @('ActionID','FindingID','Kind','OwnerID','Task','AssignedOn','TargetDate','Stage','CompletedOn','Evidence','ReviewerID','VerifiedOn','Effectiveness')
 Lots = @('LotID','WeekNo','Supplier','Units','Certificate','Trace','Weld','Material','Debris')
}
$dates = 'ReviewDate IssueDate AuditDate FoundOn InvestigatedOn AssignedOn TargetDate CompletedOn VerifiedOn'.Split(' ')
$notes = 'EvidenceNote Criteria Scope Summary Evidence Requirement Containment Why1 Why2 Why3 Why4 Why5 Cause Proof Task Effectiveness Models SourceURL'.Split(' ')
$numbers = @('USUnits','Reports','WeekNo','Units')
$optional = @('USUnits','Reports','RelatedID','CompletedOn','ReviewerID','VerifiedOn','Effectiveness')
$refs = @{OwnerID='People';ReviewerID='People';AnalystID='People';AuditorID='People';RelatedID='Notices';RecallID='Notices';AuditID='Audits';FindingID='Findings'}
$descriptors = @{People='FullName';Notices='Brand';Audits='Title';Findings='Severity'}
$menus = @{'Notices.Market'='US;JP';'Lots.Certificate'='OK;Gap';'Lots.Trace'='OK;Gap';'Lots.Weld'='OK;Gap';'Lots.Material'='OK;Gap';'Lots.Debris'='OK;Gap';'Audits.Stage'='Planned;In progress;Complete';'Findings.Severity'='High;Medium;Low';'Investigations.Conclusion'='Hypothesis;Confirmed';'Actions.Kind'='Corrective;Preventive;Investigation';'Actions.Stage'='Open;In progress;Awaiting review;Verified'}
$rules = @{
 Settings = "[SettingID]='Main'"
 Lots = "[WeekNo] Between 1 And 6 And [Units]>0 And [Certificate] In ('OK','Gap') And [Trace] In ('OK','Gap') And [Weld] In ('OK','Gap') And [Material] In ('OK','Gap') And [Debris] In ('OK','Gap')"
 Notices = "(([Market]='US' And [USUnits] Is Not Null And [Reports] Is Not Null And [USUnits]>=0 And [Reports]>=0) Or [Market]='JP') And ([RelatedID] Is Null Or [RelatedID]<>[RecallID])"
 Audits = "[Stage] In ('Planned','In progress','Complete')"
 Findings = "[Severity] In ('High','Medium','Low')"
 Investigations = "[Conclusion] In ('Confirmed','Hypothesis')"
 Actions = @"
[Kind] In ('Corrective','Preventive','Investigation') And [TargetDate]>=[AssignedOn] And
([ReviewerID] Is Null Or [ReviewerID]<>[OwnerID]) And
(
([Stage] In ('Open','In progress') And [CompletedOn] Is Null And [VerifiedOn] Is Null And [Effectiveness] Is Null)
Or
([Stage] In ('Awaiting review','Verified') And [CompletedOn] Is Not Null And [CompletedOn]>=[AssignedOn] And [Evidence] Is Not Null And [ReviewerID] Is Not Null And
(([Stage]='Awaiting review' And [VerifiedOn] Is Null And [Effectiveness] Is Null) Or
([Stage]='Verified' And [VerifiedOn] Is Not Null And [VerifiedOn]>=[CompletedOn] And [Effectiveness] Is Not Null)))
)
"@
}
$queries = @('qActionLinks','qActionRegister','qOverdue','qOpenByOwner','qActionCounts','qFindingStatus','qAuditSummary','qNeedsInvestigation','qAwaitingReview','qSourceTrace','qRepeatSignals','qTimelineExceptions','qLotControls','qAdditionalHolds','qSupplierWorkload')
foreach ($t in $structure.Keys) {
 if ($null -eq $seed.$t) {throw "Missing register $t. Choose a full Quality Desk backup."}
}
if (@($seed.Settings).Count -ne 1 -or $seed.Settings[0].SettingID -ne 'Main') {throw 'One Main settings row is required.'}
function Invoke-Statement([string]$sql) { $db.Execute($sql,128) }
function Read-Count([string]$sql) {
 $rs = $db.OpenRecordset($sql,4)
 try {return [int]$rs.Fields.Item(0).Value} finally {$rs.Close()}
}
function Save-Object([int]$type,[string]$oldName,[string]$newName) {
 $access.DoCmd.Save($type,$oldName)
 $access.DoCmd.Close($type,$oldName,1)
 $access.DoCmd.Rename($newName,$type,$oldName)
}
function New-EntryForm([string]$t) {
 $form=$access.CreateForm()
 $fn=$form.Name
 $form.RecordSource="tbl$t"
 $form.Caption="Quality Desk  |  $t"
 $form.Width=10000
 $form.AllowDeletions=$false
 if ($t -eq 'Settings') {$form.AllowAdditions=$false}
 $top=170
 foreach ($col in $structure[$t]) {
  $h=360
  if ($notes -contains $col) {$h=740}
  $lab=$access.CreateControl($fn,100,0,'','',170,$top,2150,345)
  $lab.Caption=($col -creplace '([a-z])([A-Z0-9])','$1 $2')
  $lab.FontBold=$true
  $lab.ForeColor=6176275
  $menu=$menus["$t.$col"]
  $foreign=($refs.ContainsKey($col) -and $col -ne $structure[$t][0])
  $kind=109
  if ($menu -or $foreign) {$kind=111}
  $ctl=$access.CreateControl($fn,$kind,0,'',$col,2350,$top,7350,$h)
  if ($foreign) {
   $ref=$refs[$col]
   $pk=$structure[$ref][0]
   $shown=$descriptors[$ref]
   $ctl.RowSourceType='Table/Query'
   $ctl.RowSource="SELECT [$pk], [$shown] FROM [tbl$ref] ORDER BY [$pk];"
   $ctl.ColumnCount=2
   $ctl.BoundColumn=1
   $ctl.LimitToList=$true
  } elseif ($menu) {
   $ctl.RowSourceType='Value List'
   $ctl.RowSource=$menu
   $ctl.LimitToList=$true
  } elseif ($dates -contains $col) {$ctl.Format='yyyy-mm-dd'}
  if ($col -eq 'SettingID') {$ctl.Locked=$true}
  $top+=$h+90
 }
 $form.Section(0).Height=$top+130
 Save-Object 2 $fn "frm$t"
}
function New-Listing([string]$title,[string]$query,[string[]]$cols) {
 $report=$access.CreateReport()
 $rn=$report.Name
 $report.RecordSource=$query
 $report.Caption=$title
 $report.Width=9000
 $top=75
 foreach ($c in $cols) {
  $lab=$access.CreateReportControl($rn,100,0,'','',120,$top,1980,305)
  $lab.Caption=($c -creplace '([a-z])([A-Z0-9])','$1 $2')
  $lab.FontBold=$true
  $lab.ForeColor=6176275
  $box=$access.CreateReportControl($rn,109,0,'',$c,2220,$top,6500,305)
  $box.CanGrow=$true
  if ($dates -contains $c) {$box.Format='yyyy-mm-dd'}
  $top+=330
 }
 $report.Section(0).CanGrow=$true
 $report.Section(0).Height=$top+180
 Save-Object 3 $rn $title
}
$access=$null
$db=$null
$success=$false
$step='starting desktop Microsoft Access'
try {
 $access=New-Object -ComObject Access.Application
 $access.NewCurrentDatabase($temp)
 $db=$access.CurrentDb()
 foreach ($t in $structure.Keys) {
  $step="defining tbl$t"
  $keys=$structure[$t]
  $defs=foreach ($c in $keys) {
   $type='TEXT(200)'
   if ($c.EndsWith('ID')) {$type='TEXT(40)'}
   if ($dates -contains $c) {$type='DATETIME'}
   if ($numbers -contains $c) {$type='LONG'}
   if ($notes -contains $c) {$type='MEMO'}
   "[$c] $type"
  }
  $primary=$keys[0]
  Invoke-Statement ("CREATE TABLE [tbl$t] ("+($defs -join ',')+", CONSTRAINT [PK_$t] PRIMARY KEY ([$primary]))")
  $db.TableDefs.Refresh()
  $td=$db.TableDefs.Item("tbl$t")
  foreach ($c in $keys) {
   $field=$td.Fields.Item($c)
   if ($field.Type -in @(10,12)) {$field.AllowZeroLength=$false}
   if (($optional -notcontains $c) -and -not ($t -eq 'Actions' -and $c -eq 'Evidence')) {$field.Required=$true}
  }
  if ($rules.ContainsKey($t)) {
   $td.ValidationRule=($rules[$t] -replace '\s+',' ')
   $td.ValidationText='Check dates, status, evidence and independent reviewer. See the workflow guide.'
  }
  $field=$null
  $td=$null
 }
 Invoke-Statement 'CREATE UNIQUE INDEX UX_OneCause ON tblInvestigations (FindingID)'
 foreach ($t in $structure.Keys) {
  foreach ($c in $structure[$t]) {
   if ($c -eq $structure[$t][0] -or -not $refs.ContainsKey($c)) {continue}
   $step="relating $t.$c"
   $ref=$refs[$c]
   $pk=$structure[$ref][0]
   Invoke-Statement "ALTER TABLE [tbl$t] ADD CONSTRAINT [FK_$($t)_$c] FOREIGN KEY ([$c]) REFERENCES [tbl$ref] ([$pk])"
  }
 }
 foreach ($t in $structure.Keys) {
  $step="loading $t"
  $rs=$db.OpenRecordset("tbl$t",2)
  try {
   $records=@($seed.$t)
   if ($t -eq 'Notices') {$records=@($records | Sort-Object IssueDate)}
   foreach ($row in $records) {
    $step="loading $t record "+$row.($structure[$t][0])
    $rs.AddNew()
    foreach ($c in $structure[$t]) {
     $v=$row.$c
     if ($null -eq $v -or [string]$v -eq '') {continue}
     if ($dates -contains $c) {
      if ($v -is [datetime]) {$v=$v.Date} else {$v=[DateTime]::ParseExact([string]$v,'yyyy-MM-dd',[Globalization.CultureInfo]::InvariantCulture)}
     } elseif ($numbers -contains $c) {$v=[int]$v} else {$v=[string]$v}
     $rs.Fields.Item($c).Value=$v
    }
    $rs.Update()
   }
  } finally {$rs.Close();$rs=$null}
 }
 foreach ($q in $queries) {
  $step="saving $q"
  $sql=Get-Content -LiteralPath (Join-Path $PSScriptRoot "Queries\$q.sql") -Raw -Encoding UTF8
  if ($sql -notmatch '^\s*SELECT\s') {throw 'Expected a read-only SELECT query.'}
  $def=$db.CreateQueryDef($q,$sql)
  $def.Close()
  $def=$null
  $probe=$db.OpenRecordset($q,4)
  $probe.Close()
  $probe=$null
 }
 $step='checking counts and timeline'
 foreach ($t in $structure.Keys) {
  if ((Read-Count "SELECT Count(*) FROM [tbl$t]") -ne @($seed.$t).Count) {throw "Incorrect import count in $t"}
 }
 if ((Read-Count 'SELECT Count(*) FROM qTimelineExceptions') -ne 0) {throw 'Inconsistent audit, notice, finding or action dates.'}
 if ($demo) {
  if ((Read-Count 'SELECT Count(*) FROM qAdditionalHolds') -ne 17) {throw 'Expected 17 additional holds.'}
  if ((Read-Count 'SELECT Count(*) FROM qOverdue') -ne 4) {throw 'Expected 4 overdue.'}
  if ((Read-Count "SELECT Count(*) FROM qFindingStatus WHERE FindingState='Open'") -ne 9) {throw 'Expected 9 open findings.'}
  if ((Read-Count "SELECT Count(*) FROM qActionRegister WHERE Stage<>'Verified'") -ne 15) {throw 'Expected 15 open actions.'}
  if ((Read-Count 'SELECT Count(*) FROM qAwaitingReview') -ne 2) {throw 'Expected 2 waiting for review.'}
 }
 foreach ($t in $structure.Keys) {$step="creating frm$t";New-EntryForm $t}
 $step='creating reports'
 New-Listing 'rptAdditionalHolds' 'qAdditionalHolds' @('LotID','Supplier','WeekNo','Units','Weld','Material','Debris')
 New-Listing 'rptOverdue' 'qOverdue' @('ActionID','FindingID','ActionOwner','TargetDate','DaysLate','Stage','Task','ReviewDate')
 New-Listing 'rptAuditSummary' 'qAuditSummary' @('AuditID','Title','AuditDate','Stage','FindingCount','OpenFindings')
 New-Listing 'rptFindings' 'qFindingStatus' @('FindingID','AuditID','RecallID','Severity','Summary','CauseState','FindingState','OpenActions')
 $success=$true
} catch {
 throw ("Build stopped while "+$step+". "+$_.Exception.Message+" Temporary database, if created, is at "+$temp)
} finally {
 if ($null -ne $db) {try {$db.Close()} catch {}; $db=$null}
 if ($null -ne $access) {
  try {$access.CloseCurrentDatabase()} catch {}
  try {$access.Quit(2)} catch {}
  [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($access)
 }
 [GC]::Collect()
 [GC]::WaitForPendingFinalizers()
}
if ($success) {
 [IO.File]::Move($temp,$OutputFile)
 Write-Host "Created and checked $OutputFile. Open qOverdue, frmActions or rptAuditSummary."
}

