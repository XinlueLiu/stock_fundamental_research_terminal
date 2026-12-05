# Nightly job, run by the "ResearchTerminalNightly" scheduled task at 8:59 PM Pacific
# (11:59 PM Eastern; both zones change for daylight saving on the same day).
# 1. terminal update: closes, Treasury, filings, checks, technical map, local site.
# 2. terminal publish: hosted copy (no Position tab) pushed to the site repo.
# Publish runs even when update exits 1: a failing check only holds values back.
# Output goes to data/logs/nightly.log (git-ignored with the rest of data/).

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
New-Item -ItemType Directory -Force -Path data\logs | Out-Null
$log = Join-Path $root "data\logs\nightly.log"

"==== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') start" | Out-File -Append -Encoding utf8 $log
uv run terminal update *>&1 | Out-File -Append -Encoding utf8 $log
"update exit $LASTEXITCODE" | Out-File -Append -Encoding utf8 $log
uv run terminal publish *>&1 | Out-File -Append -Encoding utf8 $log
"publish exit $LASTEXITCODE" | Out-File -Append -Encoding utf8 $log
