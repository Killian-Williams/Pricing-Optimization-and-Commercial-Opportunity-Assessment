# Read-only Excel smoke test. All edits are in memory and discarded on close.
$ErrorActionPreference = 'Stop'
$path = (Resolve-Path "$PSScriptRoot/outputs/pricing-22632/Pricing-scenarios.xlsx").Path
function Assert-ModelValue($address, $expected) {
    $excel.CalculateFull()
    $actual = $summary.Range($address).Value2
    if ($expected -is [string]) {
        if ($actual -ne $expected) { throw "$address returned $actual instead of $expected" }
    } elseif ($null -eq $actual -or [math]::Abs($actual - $expected) -gt 0.000001) {
        throw "$address returned $actual instead of $expected"
    }
}
$excel = New-Object -ComObject Excel.Application
try {
    $excel.Visible = $false
    $excel.DisplayAlerts = $false
    $excel.AutomationSecurity = 3
    $book = $excel.Workbooks.Open($path, 0, $true)
    $summary = $book.Worksheets.Item('Summary')
    $a = $book.Worksheets.Item('Assumptions')
    $e = $book.Worksheets.Item('Evidence')
    if ($book.Sheets.Count -ne 4 -or $book.ActiveSheet.Name -ne 'Summary' -or
        $summary.Range('C3').Validation.Type -ne 3) {throw 'Workbook structure or case selector changed'}
    Assert-ModelValue C3 'Base'
    Assert-ModelValue E11 5.80
    Assert-ModelValue C13 97
    Assert-ModelValue G19 24.9125
    Assert-ModelValue G21 (-15.2)
    $summary.Range('C3').Value2 = 'Downside'
    Assert-ModelValue E11 (108*0.85*(1.90-1.25)-108*0.60-10)
    Assert-ModelValue G19 (-250)
    $summary.Range('C3').Value2 = 'Upside'
    Assert-ModelValue E11 25
    Assert-ModelValue G19 249.825
    $summary.Range('C3').Value2 = 'Base'
    $a.Range('C8').ClearContents() | Out-Null
    Assert-ModelValue E11 5.80
    $a.Range('C7').ClearContents() | Out-Null
    Assert-ModelValue E11 'n.a.'
    Assert-ModelValue G19 24.9125
    $a.Range('C7').Value2 = 0.0
    Assert-ModelValue E11 (-9.59)
    $a.Range('C7').Value2 = 1.2
    Assert-ModelValue E11 'n.a.'
    $a.Range('C7').Value2 = 0.6
    $e.Range('C7').ClearContents() | Out-Null
    Assert-ModelValue E11 'n.a.'
    $e.Range('C7').Value2 = 108.0
    $a.Range('C27').Value2 = 0.0
    Assert-ModelValue G19 (-125)
    $a.Range('C27').ClearContents() | Out-Null
    Assert-ModelValue G19 'n.a.'
    Assert-ModelValue E11 5.80
    'Excel recalculation and scenario checks passed'
} finally {
    if ($book) { $book.Close($false) }
    $excel.Quit()
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($excel)
}
