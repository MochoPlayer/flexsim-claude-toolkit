$ErrorActionPreference = "Stop"
$root = Join-Path (Split-Path -Parent $PSScriptRoot) "install.ps1"
$temp = (Get-Item -LiteralPath ([IO.Path]::GetTempPath())).FullName
$scratch = Join-Path $temp ("FlexSim installer " + [guid]::NewGuid().ToString("N"))
[void][IO.Directory]::CreateDirectory($scratch)

try {
    Push-Location -LiteralPath $scratch
    try {
        & $root -Agent Codex,Copilot -Target ".agents\skills" -NewProject "Assignment [demo]" -WorkDir "C:/fswork" -Jobs 4 -Yes
        $target = Join-Path $scratch ".agents\skills"
        $project = Join-Path $scratch "Assignment [demo]"
        foreach ($name in "flexsim", "flexsim-experiment", "flexsim-charts", "flexsim-bisect") {
            $skill = Join-Path $target "$name\SKILL.md"
            if (-not (Test-Path -LiteralPath $skill -PathType Leaf)) { throw "Missing $skill" }
        }
        foreach ($name in "AGENTS.md", "CLAUDE.md", ".github\copilot-instructions.md", "00-statement\questions-page.html") {
            $file = Join-Path $project $name
            if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "Missing $file" }
        }
        if ((Get-Content -Raw -LiteralPath (Join-Path $project "CLAUDE.md")).Trim() -ne "@AGENTS.md") {
            throw "Claude must import the shared rules"
        }

        $configPath = Join-Path $target "flexsim\config.json"
        $original = Get-Content -Raw -LiteralPath $configPath
        $config = $original | ConvertFrom-Json
        if ($config.jobs -ne 4 -or $config.work_dir -ne "C:/fswork") { throw "Wrong initial settings" }

        Set-Content -LiteralPath (Join-Path $project "AGENTS.md") -Value "My project rules"
        & $root -Target ".agents\skills" -NewProject "Assignment [demo]" -Yes
        if ((Get-Content -Raw -LiteralPath $configPath) -ne $original) { throw "Reinstall changed settings" }
        if ((Get-Content -Raw -LiteralPath (Join-Path $project "AGENTS.md")).Trim() -ne "My project rules") {
            throw "Reinstall overwrote existing project rules"
        }
        if (Test-Path -LiteralPath (Join-Path $target "flexsim\templates\templates")) { throw "Templates nested on reinstall" }

        & $root -Target ".agents\skills" -Jobs 8 -Yes
        $updated = Get-Content -Raw -LiteralPath $configPath | ConvertFrom-Json
        if ($updated.jobs -ne 8 -or $updated.work_dir -ne $config.work_dir -or $updated.flexsim_exe -ne $config.flexsim_exe) {
            throw "Updating jobs must preserve the other settings"
        }
        python -I -X utf8 (Join-Path $target "flexsim\test_fs.py")
        if ($LASTEXITCODE -ne 0) { throw "Runner tests failed from the installed copy" }
    } finally {
        Pop-Location
    }
    Write-Host "PASS installer, project scaffolding and reinstall"
} finally {
    $resolved = Get-Item -LiteralPath $scratch
    if ($resolved.FullName -eq $scratch -and $resolved.Parent.FullName -eq $temp) {
        Remove-Item -LiteralPath $resolved.FullName -Recurse -Force
    }
}
