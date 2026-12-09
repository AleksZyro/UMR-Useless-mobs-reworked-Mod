# Client QA for the survival update, driven by SurvivalQa (dev-only).
# Copies a source world to a disposable QA world, runs the client once and lists the captures.
# Usage: .\tools\visual_qa\run-survival-qa.ps1
param(
    [string]$SourceWorld = 'New World (3)',
    [string]$JavaHome = 'C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot'
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
Set-Location $root
$env:JAVA_HOME = $JavaHome
$qaWorld = 'umr-svqa'
$worldPath = Join-Path $root "run/saves/$qaWorld"
if (Test-Path $worldPath) { Remove-Item $worldPath -Recurse -Force }
Copy-Item (Join-Path $root "run/saves/$SourceWorld") $worldPath -Recurse
Get-ChildItem (Join-Path $root 'run/screenshots') -Filter 'umr-svqa-*' -ErrorAction SilentlyContinue | Remove-Item
$log = Join-Path $root 'run/logs/umr-svqa.gradle.log'
& .\gradlew.bat runClient --offline -PumrQaSurvival=true -PumrQaExit=true "--args=--quickPlaySingleplayer $qaWorld --width=1280 --height=720" *> $log
$code = $LASTEXITCODE
Write-Output "gradle exit: $code  log: $log"
Select-String $log -Pattern 'SVQA_|Exception' | Select-Object -First 40 | ForEach-Object { $_.Line }
Get-ChildItem (Join-Path $root 'run/screenshots') -Filter 'umr-svqa-*' | ForEach-Object { $_.Name }
exit $code
