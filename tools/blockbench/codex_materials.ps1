# Generate missing material studies (1228x1228, 3x3 tiles) via the Codex desktop CLI image tool.
# Usage: .\tools\blockbench\codex_materials.ps1 [mob ...]   (default: every mob in material_prompts.json without a sheet)
param([string[]]$Mobs)
$ErrorActionPreference = 'Continue'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$codex = Get-ChildItem 'C:\Program Files\WindowsApps' -Filter 'OpenAI.Codex_*' -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending | Select-Object -First 1
$cx = if ($codex) { Join-Path $codex.FullName 'app\resources\codex.exe' } else { 'C:\Program Files\WindowsApps\OpenAI.Codex_26.1120.6357.0_x64__2p2nqsd0c76g0\app\resources\codex.exe' }
$spec = Get-Content (Join-Path $PSScriptRoot 'material_prompts.json') -Raw | ConvertFrom-Json
$all = $spec.PSObject.Properties.Name | Where-Object { $_ -ne '_style' }
if (-not $Mobs) { $Mobs = $all }
foreach ($mob in $Mobs) {
    $dir = Join-Path $root "Modelle/Blockbench/$mob/material"
    $png = Join-Path $dir "${mob}_materials.png"
    if (Test-Path $png) { Write-Output "skip $mob (exists)"; continue }
    New-Item -ItemType Directory -Force $dir | Out-Null
    $m = $spec.$mob
    $tiles = ($m.tiles | ForEach-Object -Begin { $i = 0 } -Process { $i++; "$i. $_" }) -join "`n"
    $prompt = "Generate ONE image with your built-in image generation tool and save it as ${mob}_materials.png in the current directory (1228x1228 px, PNG). Do not write code, only generate and save the image.`n`nSubject: a material reference sheet for $($m.subject). $($spec._style)`n`nTiles:`n$tiles"
    $start = Get-Date
    & $cx exec --skip-git-repo-check -C $dir -c 'sandbox_mode="workspace-write"' $prompt *> (Join-Path $dir 'codex.log')
    $ok = Test-Path $png
    Write-Output ("{0} {1} in {2:N0}s" -f $mob, $(if ($ok) { 'OK' } else { 'FEHLT' }), ((Get-Date) - $start).TotalSeconds)
}
