# install.ps1: install the FlexSim skills for Claude Code and write the settings file.
#
# Usage:
#   .\install.ps1                                   copy the 4 skills to ~/.claude/skills, ask for the FlexSim path
#   .\install.ps1 -FlexSimExe "C:\FlexSim\program\flexsim.exe" -WorkDir "C:/fswork" -Jobs 8 -Yes
#   .\install.ps1 -NewProject "C:\Projects\Assignment2"  also make a new project folder from templates/
#
# What it does:
# 1. Copies skills/flexsim* to the target folder. An existing skill folder with the same name is replaced
#    (its config.json is kept).
# 2. Copies templates/ to <target>/flexsim/templates, so Claude finds them from any project.
# 3. Writes <target>/flexsim/config.json (flexsim_exe, work_dir, jobs). Environment variables still win.
# 4. With -NewProject: copies templates/project/ and templates/CLAUDE.md into that folder. Existing files stay.
param(
    [string]$Target = (Join-Path $HOME ".claude\skills"),
    [string]$FlexSimExe = "",
    [string]$WorkDir = "",
    [int]$Jobs = 6,
    [string]$NewProject = "",
    [switch]$Yes
)
$ErrorActionPreference = "Stop"

function Find-FlexSim {
    $roots = @($env:ProgramFiles, ${env:ProgramFiles(x86)}) | Where-Object { $_ }
    $hits = foreach ($r in $roots) {
        Get-ChildItem -Path (Join-Path $r "Autodesk"), $r -Filter "FlexSim *" -Directory -ErrorAction SilentlyContinue |
            ForEach-Object { Join-Path $_.FullName "program\flexsim.exe" } | Where-Object { Test-Path $_ }
    }
    $hits | Sort-Object | Select-Object -Last 1
}

# 1. skills (keep an existing config.json)
New-Item -ItemType Directory -Force $Target | Out-Null
$oldConfig = $null
$cfgPath = Join-Path $Target "flexsim\config.json"
if (Test-Path $cfgPath) { $oldConfig = Get-Content -Raw $cfgPath }
foreach ($name in "flexsim", "flexsim-experiment", "flexsim-charts", "flexsim-bisect") {
    $src = Join-Path $PSScriptRoot "skills\$name"
    $dst = Join-Path $Target $name
    if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
    Copy-Item -Recurse $src $dst
    Get-ChildItem -Path $dst -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
    Write-Host "installed $name -> $dst"
}

# 2. templates
$tdst = Join-Path $Target "flexsim\templates"
Copy-Item -Recurse (Join-Path $PSScriptRoot "templates") $tdst
Write-Host "templates -> $tdst"

# 3. settings
if ($oldConfig -and -not $FlexSimExe -and -not $WorkDir) {
    Set-Content -Path $cfgPath -Value $oldConfig -Encoding utf8
    Write-Host "kept your settings: $cfgPath"
} else {
    if (-not $FlexSimExe) {
        $found = Find-FlexSim
        if ($Yes) { $FlexSimExe = $found }
        else {
            $answer = Read-Host "Path to flexsim.exe [$found]"
            $FlexSimExe = if ($answer) { $answer.Trim('"') } else { $found }
        }
    }
    if (-not $FlexSimExe -or -not (Test-Path $FlexSimExe)) {
        Write-Warning "flexsim.exe not found at '$FlexSimExe'. Edit $cfgPath later."
    }
    if (-not $WorkDir) {
        # FlexSim cuts the script path at the first hyphen: the work folder must be ASCII, no hyphen, no space
        $h = (Join-Path $HOME "fsharness") -replace '\\', '/'
        $WorkDir = if ($h -match '^[A-Za-z0-9_:/.]+$') { "$h/work" } else { "C:/fsharness/work" }
    }
    if ($WorkDir -match '[-\s]' -or $WorkDir -match '[^\x00-\x7F]') {
        throw "work folder '$WorkDir' must be ASCII with no hyphen and no space"
    }
    $cfg = [ordered]@{ flexsim_exe = ($FlexSimExe -replace '\\', '/'); work_dir = $WorkDir; jobs = $Jobs }
    $cfg | ConvertTo-Json | Set-Content -Path $cfgPath -Encoding utf8
    Write-Host "settings -> $cfgPath"
}

# 4. a new project from the templates
if ($NewProject) {
    New-Item -ItemType Directory -Force $NewProject | Out-Null
    $files = @(Get-ChildItem -Path (Join-Path $PSScriptRoot "templates\project") -Recurse -File) +
             @(Get-Item (Join-Path $PSScriptRoot "templates\CLAUDE.md"))
    $base = Join-Path $PSScriptRoot "templates\project"
    foreach ($f in $files) {
        $rel = if ($f.Name -eq "CLAUDE.md" -and $f.DirectoryName -notlike "$base*") { "CLAUDE.md" }
               else { $f.FullName.Substring($base.Length + 1) }
        $dst = Join-Path $NewProject $rel
        if (Test-Path $dst) { Write-Host "kept $rel (exists)"; continue }
        New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
        Copy-Item $f.FullName $dst
    }
    foreach ($q in "questions-for-professor.md", "questions-page.html") {
        $dst = Join-Path $NewProject "00-statement\$q"
        if (-not (Test-Path $dst)) { Copy-Item (Join-Path $PSScriptRoot "templates\$q") $dst }
    }
    Write-Host "new project -> $NewProject (open it in Claude Code and start with 00-statement/)"
}
