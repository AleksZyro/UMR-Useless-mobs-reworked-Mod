# Spawn measurement for the survival update, driven by SpawnMeasureQa (dev-only).
# For each source world (one seed each): copy it, run the client once (four habitats, 2.5 min each), collect SPAWNQA lines.
# Usage: .\tools\visual_qa\run-spawn-measure.ps1 -Worlds 'New World (1)','New World (2)','New World (3)'
param(
    [string[]]$Worlds = @('New World (1)', 'New World (2)', 'New World (3)'),
    [string]$JavaHome = 'C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot'
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
Set-Location $root
$env:JAVA_HOME = $JavaHome
$all = @()
$i = 0
foreach ($world in $Worlds) {
    $i++
    $qaWorld = "umr-spawnqa-$i"
    $worldPath = Join-Path $root "run/saves/$qaWorld"
    if (Test-Path $worldPath) { Remove-Item $worldPath -Recurse -Force }
    Copy-Item (Join-Path $root "run/saves/$world") $worldPath -Recurse
    $log = Join-Path $root "run/logs/umr-spawnqa-$i.gradle.log"
    & .\gradlew.bat runClient --offline -PumrQaSpawnMeasure=true -PumrQaExit=true "--args=--quickPlaySingleplayer $qaWorld --width=854 --height=480" *> $log
    Write-Output "world '$world' -> exit $LASTEXITCODE"
    $all += Select-String $log -Pattern 'SPAWNQA' | ForEach-Object { $_.Line -replace '^.*?SPAWNQA', 'SPAWNQA' }
}
$out = Join-Path $root 'run/logs/umr-spawnqa-summary.txt'
$all | Set-Content $out -Encoding utf8
$all
