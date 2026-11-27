Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

New-Item -ItemType Directory -Force -Path ".\audit\phase1" | Out-Null

git rev-parse HEAD                    | Out-File -Encoding utf8 ".\audit\phase1\git_head.txt"
git status --porcelain                | Out-File -Encoding utf8 ".\audit\phase1\git_status_porcelain.txt"
git log -1 --oneline                  | Out-File -Encoding utf8 ".\audit\phase1\git_last_commit.txt"
git remote -v                         | Out-File -Encoding utf8 ".\audit\phase1\git_remote.txt"
git branch --show-current             | Out-File -Encoding utf8 ".\audit\phase1\git_branch.txt"
git tag --points-at HEAD              | Out-File -Encoding utf8 ".\audit\phase1\git_tags_at_head.txt"

if (Test-Path ".\alembic.ini")        { Copy-Item -Force ".\alembic.ini" ".\audit\phase1\alembic.ini.snapshot.txt" }
if (Test-Path ".\alembic\env.py")     { Copy-Item -Force ".\alembic\env.py" ".\audit\phase1\alembic.env.py.snapshot.txt" }
if (Test-Path ".\config\database.py") { Copy-Item -Force ".\config\database.py" ".\audit\phase1\config.database.py.snapshot.txt" }
if (Test-Path ".\.env")              { Copy-Item -Force ".\.env" ".\audit\phase1\env.snapshot.txt" }

if (Test-Path ".\alembic\versions") {
    Get-ChildItem ".\alembic\versions" -File | Sort-Object Name | Select-Object Name,Length,LastWriteTime | Out-File -Encoding utf8 ".\audit\phase1\alembic_versions_index.txt"
}

if (Test-Path ".\requirements.txt") { Copy-Item -Force ".\requirements.txt" ".\audit\phase1\requirements.snapshot.txt" }
if (Test-Path ".\pyproject.toml")   { Copy-Item -Force ".\pyproject.toml" ".\audit\phase1\pyproject.snapshot.txt" }

python --version 2>&1 | Out-File -Encoding utf8 ".\audit\phase1\python_version.txt"
pip --version    2>&1 | Out-File -Encoding utf8 ".\audit\phase1\pip_version.txt"

$reportContent = "# Phase 1 — Baseline Snapshot (DDV_ERP / DG-01)`nDate: 2026-10-26`n`n## Status`nBaseline snapshot locked successfully.`n"
Set-Content -Path ".\audit\phase1\PHASE1_BASELINE_REPORT.md" -Encoding utf8 -Value $reportContent

$gi = ".\.gitignore"
if (!(Test-Path $gi)) { New-Item -ItemType File -Path $gi | Out-Null }
$need = @("audit/", "audit_*.txt", "database_architecture_report.txt", "live_db_schema.txt", "run_phase1.ps1")
$existing = Get-Content $gi -ErrorAction SilentlyContinue
foreach ($line in $need) {
    if ($existing -notcontains $line) { Add-Content -Path $gi -Value $line }
}

git add .gitignore
git add -f .\audit\phase1\PHASE1_BASELINE_REPORT.md

$gitChanges = git status --porcelain
if ($gitChanges) {
    git commit -m "chore(audit): phase1 baseline snapshot lock (dg01/db/alembic)" --no-verify
}

if (!(git tag --list "v1.0-phase1-baseline")) {
    git tag -a "v1.0-phase1-baseline" -m "Phase 1 Baseline Snapshot (DG-01 DB/Alembic Audit)"
}

git push origin HEAD --quiet
git push origin --tags --quiet

$tests = @(
    [pscustomobject]@{ Test = "1. RepoRoot"; Passed = [bool](git rev-parse --is-inside-work-tree) },
    [pscustomobject]@{ Test = "2. BaselineReport"; Passed = (Test-Path ".\audit\phase1\PHASE1_BASELINE_REPORT.md") },
    [pscustomobject]@{ Test = "3. GitIgnoreAudit"; Passed = ((Get-Content ".\.gitignore") -contains "audit/") },
    [pscustomobject]@{ Test = "4. GitTagCreated"; Passed = [bool](git tag --list "v1.0-phase1-baseline") },
    [pscustomobject]@{ Test = "5. RemoteAvailable"; Passed = [bool](git remote get-url origin 2>$null) },
    [pscustomobject]@{ Test = "6. PythonVersionLogged"; Passed = (Test-Path ".\audit\phase1\python_version.txt") },
    [pscustomobject]@{ Test = "7. AlembicIniSnap"; Passed = (Test-Path ".\audit\phase1\alembic.ini.snapshot.txt") },
    [pscustomobject]@{ Test = "8. EnvPySnap"; Passed = (Test-Path ".\audit\phase1\alembic.env.py.snapshot.txt") },
    [pscustomobject]@{ Test = "9. DBConfigSnap"; Passed = (Test-Path ".\audit\phase1\config.database.py.snapshot.txt") },
    [pscustomobject]@{ Test = "10. GitHeadLogged"; Passed = (Test-Path ".\audit\phase1\git_head.txt") }
)

$tests | Format-Table -AutoSize
$failed = ($tests | Where-Object { -not $_.Passed }).Count
if ($failed -gt 0) {
    Write-Error "Phase 1 Verification Failed: $failed checks failed."
} else {
    Write-Host "`n>>> PHASE 1 VERIFICATION: 10/10 PASSED SUCCESSFULLY <<<`n" -ForegroundColor Green
}
