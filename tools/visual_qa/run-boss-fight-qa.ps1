# Boss fight QA (BossFightQa, dev-only): a full-AI boss fights the survival QA player in a built arena.
# Usage: .\tools\visual_qa\run-boss-fight-qa.ps1 -Boss witch_boss -OutDir run/bossqa/witch_boss
param(
    [Parameter(Mandatory = $true)][ValidateSet('witch_boss', 'giant_squid', 'giant_glow_squid')][string]$Boss,
    [string]$Ticks = '3600',
    [string]$OutDir = '',
    [string]$SourceWorld = 'New World (3)',
    [string]$JavaHome = 'C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot'
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
Set-Location $root
$env:JAVA_HOME = $JavaHome
$qaWorld = "umr-bossqa-$Boss"
$worldPath = Join-Path $root "run/saves/$qaWorld"
if (Test-Path $worldPath) { Remove-Item $worldPath -Recurse -Force }
Copy-Item (Join-Path $root "run/saves/$SourceWorld") $worldPath -Recurse
Get-ChildItem (Join-Path $root 'run/screenshots') -Filter "umr-bossqa-$Boss-*" -ErrorAction SilentlyContinue | Remove-Item
$log = Join-Path $root "run/logs/umr-bossqa-$Boss.gradle.log"
& .\gradlew.bat runClient --offline "-PumrQaBoss=$Boss" "-PumrQaBossTicks=$Ticks" '-PumrQaExit=true' "--args=--quickPlaySingleplayer $qaWorld --width=1280 --height=720" *> $log
$code = $LASTEXITCODE
Write-Output "gradle exit: $code  log: $log"
if ($OutDir) {
    New-Item -ItemType Directory -Force $OutDir | Out-Null
    Select-String $log -Pattern 'BOSSQA_' | ForEach-Object { $_.Line } | Set-Content (Join-Path $OutDir 'bossqa.log') -Encoding utf8
    Get-ChildItem (Join-Path $root 'run/screenshots') -Filter "umr-bossqa-$Boss-*.png" | Move-Item -Destination $OutDir -Force
}
exit $code
