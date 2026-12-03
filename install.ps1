# Install the four FlexSim skills side by side from a single source.
# .\install.ps1 -Agent Codex,Copilot -Yes
# .\install.ps1 -Agent All -NewProject "C:\Projects\Assignment2"
# .\install.ps1 -Target ".agents\skills" -Yes
param(
    [string]$Target = "",
    [string]$FlexSimExe = "",
    [string]$WorkDir = "",
    [ValidateRange(1, 2147483647)]
    [int]$Jobs = 6,
    [string]$NewProject = "",
    [switch]$Yes,
    [ValidateSet("Claude", "Codex", "Copilot", "All")]
    [string[]]$Agent = @("Claude")
)
$ErrorActionPreference = "Stop"

function Find-FlexSim {
    $roots = @($env:ProgramFiles, ${env:ProgramFiles(x86)}) | Where-Object { $_ }
    $hits = foreach ($root in $roots) {
        Get-ChildItem -LiteralPath (Join-Path $root "Autodesk"), $root -Filter "FlexSim *" -Directory -ErrorAction SilentlyContinue |
            ForEach-Object { Join-Path $_.FullName "program\flexsim.exe" } |
            Where-Object { Test-Path -LiteralPath $_ -PathType Leaf }
    }
    $hits | Sort-Object | Select-Object -Last 1
}

function Copy-Files([string]$Source, [string]$Destination, [switch]$KeepExisting) {
    if ($Destination -eq $Source -or $Destination.StartsWith("$Source\", [StringComparison]::OrdinalIgnoreCase)) {
        throw "Choose a destination outside '$Source'."
    }
    foreach ($file in Get-ChildItem -LiteralPath $Source -Recurse -File -Force) {
        $relative = $file.FullName.Substring($Source.Length + 1)
        if ($relative -match '(^|[\\/])(__pycache__|out)([\\/]|$)|\.pyc$|(^|[\\/])config\.json$') { continue }
        $path = Join-Path $Destination $relative
        if ($KeepExisting -and (Test-Path -LiteralPath $path)) { continue }
        [void][IO.Directory]::CreateDirectory((Split-Path -Parent $path))
        Copy-Item -LiteralPath $file.FullName -Destination $path -Force
    }
}

if ($WorkDir -match '[-\s]|[^\x00-\x7F]') {
    throw "work folder '$WorkDir' must be ASCII with no hyphen and no space"
}

$locations = @{
    Claude = ".claude\skills"
    Codex = ".agents\skills"
    Copilot = ".copilot\skills"
}
$agents = if ($Agent -contains "All") { @("Claude", "Codex", "Copilot") } else { $Agent }
$destinations = if ($Target) { $Target } else {
    $agents | Select-Object -Unique | ForEach-Object { Join-Path $HOME $locations[$_] }
}
# Resolve relative targets against the caller's current PowerShell directory.
$destinations = @($destinations | ForEach-Object {
    $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($_)
})
$skills = "flexsim", "flexsim-experiment", "flexsim-charts", "flexsim-bisect"
$sourceSkills = Join-Path $PSScriptRoot "skills"
foreach ($destination in $destinations) {
    if ($destination.TrimEnd('\') -eq $sourceSkills -or
        $destination.StartsWith("$sourceSkills\", [StringComparison]::OrdinalIgnoreCase)) {
        throw "Choose a target outside the source skills folder."
    }
}

$defaultHome = (Join-Path $HOME "fsharness") -replace '\\', '/'
$defaultWork = if ($defaultHome -match '^[A-Za-z0-9_:/.]+$') { "$defaultHome/work" } else { "C:/fsharness/work" }
$defaultExe = $null
$setJobs = $PSBoundParameters.ContainsKey("Jobs")

foreach ($destination in $destinations) {
    $mainSkill = Join-Path $destination "flexsim"
    $cfgPath = Join-Path $mainSkill "config.json"
    $hasConfig = Test-Path -LiteralPath $cfgPath -PathType Leaf
    $writeConfig = -not $hasConfig -or $FlexSimExe -or $WorkDir -or $setJobs

    if ($writeConfig) {
        if ($hasConfig) {
            $config = Get-Content -Raw -LiteralPath $cfgPath | ConvertFrom-Json
        } else {
            if (-not $FlexSimExe -and $null -eq $defaultExe) {
                $found = Find-FlexSim
                $answer = if (-not $Yes) { Read-Host "Path to flexsim.exe [$found]" }
                $defaultExe = if ($answer) { $answer.Trim('"') } else { [string]$found }
            }
            $config = [pscustomobject][ordered]@{
                flexsim_exe = ([string]$defaultExe -replace '\\', '/')
                work_dir = $defaultWork
                jobs = $Jobs
            }
        }
        if ($FlexSimExe) { $config | Add-Member -NotePropertyName flexsim_exe -NotePropertyValue ($FlexSimExe -replace '\\', '/') -Force }
        if ($WorkDir) { $config | Add-Member -NotePropertyName work_dir -NotePropertyValue $WorkDir -Force }
        if ($setJobs) { $config | Add-Member -NotePropertyName jobs -NotePropertyValue $Jobs -Force }
    }

    foreach ($name in $skills) {
        Copy-Files (Join-Path $sourceSkills $name) (Join-Path $destination $name)
        Write-Host "installed $name -> $(Join-Path $destination $name)"
    }
    Copy-Files (Join-Path $PSScriptRoot "templates") (Join-Path $mainSkill "templates")

    if ($writeConfig) {
        if (-not $config.flexsim_exe -or -not (Test-Path -LiteralPath $config.flexsim_exe -PathType Leaf)) {
            Write-Warning "flexsim.exe not found. Edit $cfgPath or set FLEXSIM_EXE."
        }
        $config | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $cfgPath -Encoding utf8
        Write-Host "settings -> $cfgPath"
    } else {
        Write-Host "kept your settings: $cfgPath"
    }
}

if ($NewProject) {
    $project = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($NewProject)
    Copy-Files (Join-Path $PSScriptRoot "templates\project") $project -KeepExisting
    foreach ($name in "questions-for-professor.md", "questions-page.html") {
        $path = Join-Path $project "00-statement\$name"
        if (-not (Test-Path -LiteralPath $path)) {
            Copy-Item -LiteralPath (Join-Path $PSScriptRoot "templates\$name") -Destination $path
        }
    }
    Write-Host "new project -> $project (open the folder in your agent and start with 00-statement/)"
}
