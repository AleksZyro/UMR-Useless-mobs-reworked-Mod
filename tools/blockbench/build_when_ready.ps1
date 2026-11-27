# Build (and install) each mob as soon as its Codex material study exists.
# Usage: .\tools\blockbench\build_when_ready.ps1 [-TimeoutMinutes 60]
param([int]$TimeoutMinutes = 60)
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
Set-Location $root
$order = @('living_bat', 'living_ocelot', 'living_polar_bear', 'living_axolotl', 'rooted_husk', 'frost_stray',
           'coral_drowned', 'helping_allay', 'witch_boss', 'living_boss', 'void_reaper', 'soul_endermite',
           'king_slime', 'celestial_slime', 'web_cave_spider')
$deadline = (Get-Date).AddMinutes($TimeoutMinutes)
foreach ($mob in $order) {
    $sheet = "Modelle/Blockbench/$mob/material/${mob}_materials.png"
    while (-not (Test-Path $sheet) -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 15 }
    if (-not (Test-Path $sheet)) { Write-Output "$mob TIMEOUT (kein Blatt)"; continue }
    Start-Sleep -Seconds 3  # let Codex finish writing the file
    $out = python tools/blockbench/build_mob.py $mob --install 2>&1 | Out-String
    Write-Output ("$mob " + ($out.Trim() -split "`n" | Select-Object -First 3) -join ' | ')
}
