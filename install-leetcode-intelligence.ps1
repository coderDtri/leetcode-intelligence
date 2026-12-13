<#
.SYNOPSIS
Installs the leetcode-intelligence skill into AI coding tools on Windows/PowerShell.

.EXAMPLE
powershell -ExecutionPolicy Bypass -File .\install-leetcode-intelligence.ps1
powershell -ExecutionPolicy Bypass -File .\install-leetcode-intelligence.ps1 -Targets agents,claude,codex,gemini,cursor,copilot
#>
param(
    [string[]]$Targets = @("agents", "claude", "codex", "gemini", "cursor", "copilot"),
    [string]$SourceDir = ""
)

$ErrorActionPreference = "Stop"

function Resolve-NormalizedPath {
    param([Parameter(Mandatory = $true)][string]$PathValue)
    $trimmed = $PathValue.TrimEnd('\', '/')
    if ([string]::IsNullOrEmpty($trimmed) -or $trimmed -match '^[A-Za-z]:$') {
        $trimmed = $PathValue
    }
    $full = [System.IO.Path]::GetFullPath($trimmed).TrimEnd('\', '/')
    if ($full -match '^[A-Za-z]:$') { $full += [System.IO.Path]::DirectorySeparatorChar }
    if (Test-Path -LiteralPath $full) {
        try {
            $item = Get-Item -LiteralPath $full -Force
            if ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
                $targetProp = $item.Target
                if ($targetProp) {
                    $resolvedTarget = if ($targetProp -is [array]) { $targetProp[0] } else { $targetProp }
                    if (-not [string]::IsNullOrWhiteSpace($resolvedTarget)) {
                        if (-not [System.IO.Path]::IsPathRooted($resolvedTarget)) {
                            $resolvedTarget = Join-Path (Split-Path -Parent $full) $resolvedTarget
                        }
                        $canonTarget = ([System.IO.Path]::GetFullPath($resolvedTarget)).TrimEnd('\', '/')
                        if ($canonTarget -match '^[A-Za-z]:$') { $canonTarget += [System.IO.Path]::DirectorySeparatorChar }
                        return $canonTarget
                    }
                }
            }
        } catch {
            # Ignore reparse inspection failure and fall back to GetFullPath
        }
    }
    return $full
}

function Copy-CleanSkillTree {
    param(
        [Parameter(Mandatory = $true)][string]$FromDir,
        [Parameter(Mandatory = $true)][string]$ToDir
    )
    $skipDirs = @("__pycache__", ".git", ".github", ".leetcode-intelligence", ".build", "dist")
    $null = New-Item -ItemType Directory -Path $ToDir -Force
    foreach ($entry in Get-ChildItem -LiteralPath $FromDir -Force) {
        if ($entry.Extension -eq ".pyc" -or $entry.Name -eq ".coverage") {
            continue
        }
        if ($entry.PSIsContainer -and ($skipDirs -contains $entry.Name)) {
            continue
        }
        $destEntry = Join-Path $ToDir $entry.Name
        if ($entry.PSIsContainer) {
            if ($entry.Name -eq "results" -and (Split-Path -Leaf $FromDir) -eq "evals") {
                continue
            }
            Copy-CleanSkillTree -FromDir $entry.FullName -ToDir $destEntry
        } else {
            Copy-Item -LiteralPath $entry.FullName -Destination $destEntry -Force
        }
    }
}

$explicitSource = -not [string]::IsNullOrWhiteSpace($SourceDir)
$tempExtractRoot = $null

try {
    if ($explicitSource) {
        if (-not (Test-Path -LiteralPath (Join-Path $SourceDir "SKILL.md") -PathType Leaf)) {
            throw "Explicit -SourceDir '$SourceDir' does not contain SKILL.md."
        }
    } else {
        $localSkill = Join-Path $PSScriptRoot "skills\leetcode-intelligence"
        $homeSkill = Join-Path $HOME ".agents\skills\leetcode-intelligence"
        if (Test-Path -LiteralPath (Join-Path $localSkill "SKILL.md")) {
            $SourceDir = $localSkill
        } elseif (Test-Path -LiteralPath (Join-Path $homeSkill "SKILL.md")) {
            $SourceDir = $homeSkill
        } else {
            $zipCandidates = @(
                (Join-Path $PSScriptRoot "leetcode-intelligence-skill-4.0.0.zip"),
                (Join-Path $PSScriptRoot "leetcode-intelligence-skill.zip"),
                (Join-Path $PSScriptRoot "leetcode-intelligence.zip"),
                (Join-Path $PSScriptRoot "leetcode-intelligence-plugin.zip")
            )
            $zipFound = $zipCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
            if (-not $zipFound) {
                $zipFound = Get-ChildItem -LiteralPath $PSScriptRoot -Filter "leetcode-intelligence-skill-*.zip" -File -ErrorAction SilentlyContinue |
                    Sort-Object LastWriteTime -Descending |
                    Select-Object -First 1 -ExpandProperty FullName
            }
            if (-not $zipFound) {
                throw "Source skill not found and no 'leetcode-intelligence*.zip' found in '$PSScriptRoot'."
            }
            $tempExtractRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("lc_intel_" + [System.IO.Path]::GetRandomFileName())
            Expand-Archive -Path $zipFound -DestinationPath $tempExtractRoot -Force
            $candidates = @(
                (Join-Path $tempExtractRoot "skills\leetcode-intelligence"),
                (Join-Path $tempExtractRoot "leetcode-intelligence")
            )
            $SourceDir = $candidates | Where-Object { Test-Path -LiteralPath (Join-Path $_ "SKILL.md") } | Select-Object -First 1
            if (-not $SourceDir) {
                throw "Could not find SKILL.md inside '$zipFound'."
            }
        }
    }

    $canonSource = Resolve-NormalizedPath -PathValue $SourceDir

    $targetMap = @{
        "agents"  = (Join-Path $HOME ".agents\skills\leetcode-intelligence")
        "claude"  = (Join-Path $HOME ".claude\skills\leetcode-intelligence")
        "codex"   = (Join-Path $HOME ".codex\skills\leetcode-intelligence")
        "gemini"  = (Join-Path $HOME ".gemini\skills\leetcode-intelligence")
        "cursor"  = (Join-Path $HOME ".cursor\skills\leetcode-intelligence")
        "copilot" = (Join-Path $HOME ".copilot\skills\leetcode-intelligence")
    }

    $parsedTargets = @(
        $Targets |
            ForEach-Object { $_ -split "," } |
            ForEach-Object { $_.Trim().ToLowerInvariant() } |
            Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
    )

    foreach ($key in $parsedTargets) {
        if (-not $targetMap.ContainsKey($key)) {
            Write-Warning "Unknown target '$key'. Valid targets: $($targetMap.Keys -join ', ')"
            continue
        }
        $dest = $targetMap[$key]
        $canonDest = Resolve-NormalizedPath -PathValue $dest

        if ($canonDest.Equals($canonSource, [System.StringComparison]::OrdinalIgnoreCase)) {
            Write-Host "SKIP ($key): source and destination resolve to the same path ($dest)"
            continue
        }
        if ($canonSource.StartsWith($canonDest + [System.IO.Path]::DirectorySeparatorChar, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw "Refusing to overwrite '$dest' because it is an ancestor of -SourceDir '$SourceDir'."
        }

        $parent = Split-Path -Parent $dest
        if (-not (Test-Path -LiteralPath $parent)) {
            $null = New-Item -ItemType Directory -Path $parent -Force
        }

        $stagingDir = Join-Path $parent (".lc_intel_stage_" + [System.IO.Path]::GetRandomFileName())
        try {
            Copy-CleanSkillTree -FromDir $canonSource -ToDir $stagingDir
            $existing = Get-Item -LiteralPath $dest -Force -ErrorAction SilentlyContinue
            if ($existing) {
                if ($existing.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
                    $existing.Delete()
                } else {
                    Remove-Item -LiteralPath $dest -Recurse -Force
                }
            }
            Move-Item -LiteralPath $stagingDir -Destination $dest -Force
        } finally {
            if (Test-Path -LiteralPath $stagingDir) {
                Remove-Item -LiteralPath $stagingDir -Recurse -Force -ErrorAction SilentlyContinue
            }
        }
        Write-Host "INSTALLED ($key): $dest"
    }
} finally {
    if ($tempExtractRoot -and (Test-Path -LiteralPath $tempExtractRoot)) {
        Remove-Item -LiteralPath $tempExtractRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}
