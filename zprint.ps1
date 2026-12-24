# ============================================================
# ZPRINT | Project Orchestrator
# Version: 0.2.3
# Purpose: Manage the project and launch the existing ZPRINT UI.
# Scope: PowerShell handles project operations only.
# UI: Root index.html is the current ZPRINT front-panel interface.
# Commands: init, preview, status, validate, help
# ============================================================

param(
    [Parameter(Position = 0)]
    [ValidateSet("init", "preview", "status", "validate", "help")]
    [string]$Command = "init"
)

$ErrorActionPreference = "Stop"

$ProjectName = "ZPRINT"
$Version = "0.2.3"
$Root = $PSScriptRoot
$IndexPath = Join-Path $Root "index.html"

# ------------------------------------------------------------
# PROJECT DIRECTORY STRUCTURE
# ------------------------------------------------------------

$Directories = @(
    "docs",
    "frontend",
    "frontend/src",
    "frontend/public",
    "backend",
    "backend/app",
    "backend/app/api",
    "backend/app/core",
    "backend/app/models",
    "backend/app/services",
    "ai",
    "ai/agents",
    "ai/chains",
    "ai/tools",
    "ai/workflows",
    "ai/retrieval",
    "ai/evaluation",
    "tests",
    "scripts"
)

# ------------------------------------------------------------
# INITIALIZATION
# Creates missing directories without overwriting user files.
# ------------------------------------------------------------


function Show-ZPrintBanner {
    Write-Host ""
    Write-Host "  Z P R I N T" -ForegroundColor Cyan
    Write-Host "  ───────────" -ForegroundColor DarkGray
    Write-Host "  IMAGINE · VISUALIZE · CREATE" -ForegroundColor Gray
    Write-Host "  > _" -ForegroundColor Cyan
    Write-Host ""
}



function Initialize-ZPrint {
    Write-Host "`nZPRINT FOUNDATION | v$Version" -ForegroundColor Cyan

    foreach ($Directory in $Directories) {
        $Path = Join-Path $Root $Directory

        if (-not (Test-Path -LiteralPath $Path)) {
            New-Item -ItemType Directory -Path $Path -Force | Out-Null
            Write-Host "[CREATED] $Directory" -ForegroundColor Green
        }
        else {
            Write-Host "[EXISTS]  $Directory" -ForegroundColor DarkGray
        }
    }

    if (Test-Path -LiteralPath $IndexPath -PathType Leaf) {
        Write-Host "[PRESERVED] index.html — existing ZPRINT UI" -ForegroundColor Green
    }
    else {
        Write-Host "[MISSING] index.html — ZPRINT UI not found" -ForegroundColor Yellow
    }

    Write-Host "`nProject initialization complete." -ForegroundColor Green
    Write-Host "Root: $Root`n" -ForegroundColor Gray
}

# ------------------------------------------------------------
# UI PREVIEW
# Opens the existing root index.html. Does not generate a UI.
# ------------------------------------------------------------

function Start-ZPrintPreview {
    if (-not (Test-Path -LiteralPath $IndexPath -PathType Leaf)) {
        throw "Root index.html was not found. Preview cannot start."
    }

    $ResolvedPath = (Resolve-Path -LiteralPath $IndexPath).Path

    Write-Host "`nOpening ZPRINT UI..." -ForegroundColor Cyan
    Write-Host $ResolvedPath -ForegroundColor Gray

    if ($IsMacOS) {
        & open $ResolvedPath
    }
    elseif ($IsWindows) {
        Start-Process $ResolvedPath
    }
    elseif ($IsLinux) {
        & xdg-open $ResolvedPath
    }
    else {
        throw "Unsupported operating system."
    }
}

# ------------------------------------------------------------
# PROJECT STATUS
# ------------------------------------------------------------

function Show-Status {
    Show-ZPrintBanner
    Write-Host "`n$ProjectName | v$Version" -ForegroundColor Cyan
    Write-Host "Root: $Root"

    if (Test-Path -LiteralPath $IndexPath -PathType Leaf) {
        Write-Host "ZPRINT UI: PRESENT" -ForegroundColor Green
    }
    else {
        Write-Host "ZPRINT UI: MISSING" -ForegroundColor Yellow
    }

    $Existing = @(
        $Directories | Where-Object {
            Test-Path -LiteralPath (Join-Path $Root $_) -PathType Container
        }
    )

    Write-Host "Directories: $($Existing.Count)/$($Directories.Count)"
    Write-Host ""
}

# ------------------------------------------------------------
# VALIDATION
# Checks PowerShell syntax and essential project files.
# ------------------------------------------------------------

function Test-ZPrint {
    $Tokens = $null
    $ParseErrors = $null

    [System.Management.Automation.Language.Parser]::ParseFile(
        $PSCommandPath,
        [ref]$Tokens,
        [ref]$ParseErrors
    ) | Out-Null

    if ($ParseErrors.Count -gt 0) {
        Write-Host "PowerShell syntax errors:" -ForegroundColor Red
        $ParseErrors | ForEach-Object {
            Write-Host $_.Message -ForegroundColor Red
        }
        throw "Script validation failed."
    }

    Write-Host "[PASS] PowerShell syntax" -ForegroundColor Green

    if (Test-Path -LiteralPath $IndexPath -PathType Leaf) {
        Write-Host "[PASS] Root index.html" -ForegroundColor Green
    }
    else {
        Write-Host "[FAIL] Root index.html missing" -ForegroundColor Red
        throw "Project validation failed."
    }

    Write-Host "`nValidation successful.`n" -ForegroundColor Green
}

# ------------------------------------------------------------
# HELP
# ------------------------------------------------------------

function Show-Help {
    Write-Host "`nZPRINT | COMMAND REFERENCE" -ForegroundColor Cyan
    Write-Host "./zprint.ps1 init      Initialize project directories"
    Write-Host "./zprint.ps1 preview   Open the ZPRINT UI"
    Write-Host "./zprint.ps1 status    Display project status"
    Write-Host "./zprint.ps1 validate  Validate script and project"
    Write-Host "./zprint.ps1 help      Display this reference`n"
}

# ------------------------------------------------------------
# COMMAND ROUTER
# ------------------------------------------------------------

switch ($Command) {
    "init"     { Initialize-ZPrint }
    "preview"  { Start-ZPrintPreview }
    "status"   { Show-Status }
    "validate" { Test-ZPrint }
    "help"     { Show-Help }
}
