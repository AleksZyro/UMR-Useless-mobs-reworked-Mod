# Swing frame sequences of weapons (WeaponMotionQa, dev-only): first person, from behind, from the front.
# Usage: .\tools\visual_qa\run-weapon-motion.ps1 -Items sith_scythe,true_void_sword
param(
    [string[]]$Items = @('sith_scythe', 'true_void_sword', 'true_living_axe', 'minecraft:netherite_sword'),
    [string]$SourceWorld = 'New World (3)',
    [string]$JavaHome = 'C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot'
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
Set-Location $root
$env:JAVA_HOME = $JavaHome
$qaWorld = 'umr-wmqa'
$worldPath = Join-Path $root "run/saves/$qaWorld"
if (Test-Path $worldPath) { Remove-Item $worldPath -Recurse -Force }
Copy-Item (Join-Path $root "run/saves/$SourceWorld") $worldPath -Recurse
Get-ChildItem (Join-Path $root 'run/screenshots') -Filter 'umr-wmqa-*' -ErrorAction SilentlyContinue | Remove-Item
$log = Join-Path $root 'run/logs/umr-wmqa.gradle.log'
& .\gradlew.bat runClient --offline "-PumrQaWeaponMotion=$($Items -join ',')" -PumrQaExit=true "--args=--quickPlaySingleplayer $qaWorld --width=854 --height=480" *> $log
Write-Output "gradle exit: $LASTEXITCODE  log: $log"
(Get-ChildItem (Join-Path $root 'run/screenshots') -Filter 'umr-wmqa-*').Count
