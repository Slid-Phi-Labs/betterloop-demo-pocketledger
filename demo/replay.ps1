# BetterLoop PocketLedger demo replay.
# Runs entirely from the public GitHub repo: baseline failures first,
# then the sealed result. No private code, data, or credentials involved.
$ErrorActionPreference = 'Stop'
try { $host.ui.RawUI.WindowTitle = 'BetterLoop Demo' } catch {}
$host.ui.RawUI.WindowTitle = 'BetterLoop Demo'
try { mode con: cols=118 lines=42 | Out-Null } catch {}
$env:PYTHONIOENCODING = 'utf-8'

function Banner($text) {
  Write-Host ''
  Write-Host ('=' * 72) -ForegroundColor Cyan
  Write-Host $text -ForegroundColor Cyan
  Write-Host ('=' * 72) -ForegroundColor Cyan
  Start-Sleep -Seconds 3
}
function Show-Cmd($label) {
  Write-Host "`n> $label`n" -ForegroundColor Yellow
}

Banner 'BetterLoop — Polite Programming: receipts and results, nothing exposed'
Write-Host 'A deliberately messy codebase. Twelve measured passes. Public receipts.'
Start-Sleep -Seconds 3

$work = Join-Path $env:TEMP 'pocketledger-live-replay'
if (Test-Path $work) { Remove-Item $work -Recurse -Force }
Show-Cmd 'git clone https://github.com/Slid-Phi-Labs/betterloop-demo-pocketledger'
git clone --quiet https://github.com/Slid-Phi-Labs/betterloop-demo-pocketledger $work
Set-Location $work
$env:PYTHONPATH = Join-Path $work 'src'

Banner 'BASELINE — the messy fixture (tag: baseline-v0.1.0)'
git checkout --quiet baseline-v0.1.0
Show-Cmd 'python demo/probes.py'
python demo/probes.py
Start-Sleep -Seconds 4
Show-Cmd 'python -m pytest -q'
python -m pytest -q
Start-Sleep -Seconds 3
Show-Cmd 'python bench.py'
python bench.py
Start-Sleep -Seconds 4

Banner 'THE PASSES — one fix, one measurement, one commit'
git --no-pager log --oneline main..betterment/pocketledger-x12
Start-Sleep -Seconds 5

Banner 'SEALED RESULT — same commands, public tag v1.0.0'
git checkout --quiet v1.0.0
Show-Cmd 'python demo/probes.py'
python demo/probes.py
Start-Sleep -Seconds 4
Show-Cmd 'python -m pytest -q'
python -m pytest -q
Start-Sleep -Seconds 3
Show-Cmd 'python bench.py'
python bench.py
Start-Sleep -Seconds 4

Banner 'RECEIPTS — verify any of this yourself'
Write-Host 'Journal: .betterment/journal.json'
Write-Host 'Seal:    BETTERMENT-12.md'
Write-Host 'Report:  LOOP_REPORT.md'
Write-Host 'Repo:    https://github.com/Slid-Phi-Labs/betterloop-demo-pocketledger'
Write-Host ''
Write-Host 'BetterLoop: it improves the work without taking the work.'
Start-Sleep -Seconds 6
