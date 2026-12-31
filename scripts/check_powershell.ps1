<#
.SYNOPSIS
    Check the lab's PowerShell scripts.
.DESCRIPTION
    Syntax errors fail the check. PSScriptAnalyzer findings are only reported.
    Templates have their @@PLACEHOLDERS@@ filled with a dummy value first.
    Run from the repository root: pwsh scripts/check_powershell.ps1
#>
$broken = 0
$findings = @()
$analyzer = [bool](Get-Module -ListAvailable PSScriptAnalyzer)
$files = @(git ls-files '*.ps1')

if ($files.Count -eq 0) {
    Write-Output 'No PowerShell files found. Run this from the repository root.'
    exit 1
}

foreach ($file in $files) {
    $code = (Get-Content -Raw -LiteralPath $file) -replace '@@[A-Z0-9_]+@@', '1'

    $errors = $null
    $null = [System.Management.Automation.Language.Parser]::ParseInput($code, [ref]$null, [ref]$errors)
    if ($errors) {
        $broken++
        foreach ($e in $errors) {
            Write-Output "::error file=$file,line=$($e.Extent.StartLineNumber)::$($e.Message)"
        }
        continue
    }

    if ($analyzer) {
        $findings += Invoke-ScriptAnalyzer -ScriptDefinition $code -Severity Error, Warning |
            Select-Object @{ n = 'File'; e = { $file } }, Line, Severity, RuleName
    }
}

if (-not $analyzer) {
    Write-Output 'PSScriptAnalyzer is not installed, so only the syntax was checked.'
} elseif ($findings) {
    Write-Output "PSScriptAnalyzer findings (information only): $($findings.Count)"
    $findings | Group-Object RuleName | Sort-Object Count -Descending |
        ForEach-Object { Write-Output ('{0,5}  {1}' -f $_.Count, $_.Name) }
    $findings | Where-Object { "$($_.Severity)" -eq 'Error' } |
        ForEach-Object { Write-Output "  error: $($_.File):$($_.Line) $($_.RuleName)" }
}

Write-Output "Checked $($files.Count) files; $broken with syntax errors."
if ($broken) { exit 1 }
