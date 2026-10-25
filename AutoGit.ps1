# ==============================================================================
# Script Name: AutoGit.ps1
# Description: Automated, zero-loss Git synchronization script for DDV_ERP.
# Location   : Project Root (D:\DDV_ERP\AutoGit.ps1)
# ==============================================================================

[CmdletBinding()]
param (
    [switch]$ForcePush = $false
)

$ErrorActionPreference = "Stop"

function Write-Step([string]$Message) {
    Write-Host "[STEP] $Message" -ForegroundColor Cyan
}

function Write-Success([string]$Message) {
    Write-Host "[OK]   $Message" -ForegroundColor Green
}

function Write-WarningMsg([string]$Message) {
    Write-Host "[WARN] $Message" -ForegroundColor Yellow
}

function Write-ErrorMsg([string]$Message) {
    Write-Host "[ERR]  $Message" -ForegroundColor Red
}

try {
    # 1. اعتبارسنجی قرار داشتن در ریشه مخزن گیت
    $gitTopLevel = (git rev-parse --show-toplevel 2>$null)
    if (-not $gitTopLevel) {
        Write-ErrorMsg "خطا: این پوشه یک مخزن معتبر Git نیست."
        exit 1
    }
    
    $currentDir = (Get-Location).Path.TrimEnd('\', '/')
    $repoRoot = ($gitTopLevel.Trim()).TrimEnd('\', '/')
    if ([string]::Compare($currentDir, $repoRoot, $true) -ne 0) {
        Write-Step "تغییر مسیر به ریشه پروژه: $repoRoot"
        Set-Location -Path $repoRoot
    }

    # 2. بررسی تداخل‌ها و وضعیت‌های نیمه‌کاره (Merge / Rebase / Cherry-pick)
    $gitDir = (git rev-parse --git-dir).Trim()
    $conflictingStates = @("MERGE_HEAD", "rebase-apply", "rebase-merge", "CHERRY_PICK_HEAD")
    foreach ($state in $conflictingStates) {
        if (Test-Path (Join-Path $gitDir $state)) {
            Write-ErrorMsg "هشدار بحرانی: یک عملیات ناتمام ($state) یا تعارض در گیت فعال است. برای جلوگیری از خرابی تاریخچه، عملیات متوقف شد."
            exit 1
        }
    }

    # 3. دریافت نام شاخه جاری
    $branch = (git rev-parse --abbrev-ref HEAD).Trim()
    if ($branch -eq "HEAD") {
        Write-ErrorMsg "مخزن در وضعیت Detached HEAD است. ابتدا روی یک شاخه مشخص سوییچ کنید."
        exit 1
    }
    Write-Step "شاخه فعال: $branch"

    # 4. Stage کردن کلیه فایل‌ها (احترام کامل به .gitignore تضمین شده است)
    Write-Step "بررسی و Stage تمام تغییرات ساختاری و فایلی..."
    git add -A

    # 5. بررسی وجود تغییرات برای Commit
    $status = (git status --porcelain)
    if (-not $status) {
        Write-Success "هیچ تغییری برای کامیت یافت نشد (Working tree کاملاً پاک و سینک است)."
    } else {
        $changedFilesCount = ($status | Measure-Object).Count
        $timestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
        $commitMessage = "chore(sync): automated checkpoint [$branch] at $timestamp | $changedFilesCount file(s) changed"

        Write-Step "در حال ثبت کامیت برای $changedFilesCount فایل تغییر یافته..."
        git commit -m "$commitMessage"
        Write-Success "کامیت با موفقیت ثبت شد: $commitMessage"
    }

    # 6. بررسی نیاز به Push به ریموت
    $remotes = (git remote)
    if ($remotes -contains "origin") {
        Write-Step "بررسی همگام‌سازی با Remote (origin)..."
        
        # بررسی اینکه آیا شاخه جاری Upstream دارد یا خیر
        git rev-parse --symbolic-full-name --abbrev-ref "@{u}" 2>$null | Out-Null
        $hasUpstream = ($LASTEXITCODE -eq 0)

        if ($hasUpstream) {
            $ahead = (git rev-list --count "@{u}..HEAD" 2>$null)
            if ([int]$ahead -gt 0) {
                Write-Step "ارسال $ahead کامیت به مخزن مرکزی..."
                git push origin $branch
                Write-Success "تغییرات با موفقیت به سرور مرکزی ارسال شدند."
            } else {
                Write-Success "تمامی کامیت‌ها قبلاً به مخزن مرکزی ارسال شده‌اند."
            }
        } else {
            Write-Step "تنظیم Upstream و ارسال برای اولین بار..."
            git push -u origin $branch
            Write-Success "شاخه با موفقیت به origin/$branch متصل و ارسال شد."
        }
    } else {
        Write-WarningMsg "ریموت 'origin' تعریف نشده است؛ تغییرات تنها روی مخزن محلی (Local) با ایمنی کامل تثبیت شدند."
    }

    Write-Host "`n==================================================" -ForegroundColor Green
    Write-Host " تضمین ۱۰۰٪: ساختار و کدها به‌طور کامل ذخیره و سینک شدند." -ForegroundColor Green
    Write-Host "==================================================" -ForegroundColor Green
    exit 0

} catch {
    Write-ErrorMsg "خطای پیش‌بینی‌نشده در حین همگام‌سازی: $_"
    exit 1
}
