# Client QA for a Blockbench (GeckoLib) mob, driven by BlockbenchMobQa (dev-only).
# Copies a source world to a disposable QA world, runs the client, and lists the captures.
# Usage: .\tools\visual_qa\run-blockbench-mob-qa.ps1 -Mob web_cave_spider -Actions attack,web_cast,hurt
param(
    [Parameter(Mandatory = $true)][string]$Mob,
    [string]$Actions = 'attack',
    [string]$Distance = '2.0',
    [string]$Height = '0.9',
    [string]$Gaits = '',
    [string]$Target = '',
    [string]$Health = '1',
    [string]$Floor = 'minecraft:smooth_stone',
    [ValidateSet('open', 'water', 'ceiling', 'ocean', 'dark')][string]$Stage = 'open',
    [string]$Cases = '',
    [string]$OutDir = '',
    [string]$SourceWorld = 'New World (3)',
    [string]$JavaHome = 'C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot'
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
Set-Location $root
$env:JAVA_HOME = $JavaHome
$safeMob = $Mob -replace ':', '_'  # vanilla ids (minecraft:ocelot) must not reach file names
$qaWorld = "umr-bbqa-$safeMob"
$worldPath = Join-Path $root "run/saves/$qaWorld"
if (Test-Path $worldPath) { Remove-Item $worldPath -Recurse -Force }
Copy-Item (Join-Path $root "run/saves/$SourceWorld") $worldPath -Recurse
Get-ChildItem (Join-Path $root 'run/screenshots') -Filter "umr-bbqa-$safeMob-*" -ErrorAction SilentlyContinue | Remove-Item
$log = Join-Path $root "run/logs/umr-bbqa-$safeMob.gradle.log"
$casesFile = "umr-bbqa-cases-$safeMob.txt"  # relative to run/ (the game directory)
Set-Content -Path (Join-Path $root "run/$casesFile") -Value (($Cases -split ';') | Where-Object { $_.Trim() }) -Encoding utf8
$gradleArgs = @('runClient', '--offline', "-PumrQaBbMob=$Mob", "-PumrQaBbActions=$Actions", "-PumrQaBbDistance=$Distance", "-PumrQaBbHeight=$Height", "-PumrQaBbGaits=$Gaits", "-PumrQaBbTarget=$Target", "-PumrQaBbHealth=$Health", "-PumrQaBbFloor=$Floor", "-PumrQaBbStage=$Stage", "-PumrQaBbCasesFile=$casesFile", '-PumrQaExit=true',
    "--args=--quickPlaySingleplayer $qaWorld --width=1280 --height=720")
& .\gradlew.bat @gradleArgs *> $log
$code = $LASTEXITCODE
Write-Output "gradle exit: $code  log: $log"
Select-String $log -Pattern 'BBQA_|GeckoLibException|Missing|Exception' | Select-Object -First 40 | ForEach-Object { $_.Line }
Get-ChildItem (Join-Path $root 'run/screenshots') -Filter "umr-bbqa-$safeMob-*" | ForEach-Object { $_.Name }
if ($OutDir) {
    # item QA names are umr-bbqa-<mob>-<case>--<view>.png
    Get-ChildItem (Join-Path $root 'run/screenshots') -Filter "umr-bbqa-$safeMob-*--*.png" | ForEach-Object {
        $rest = $_.BaseName.Substring("umr-bbqa-$safeMob-".Length)
        $case, $view = $rest -split '--', 2
        $dir = Join-Path $OutDir $case
        New-Item -ItemType Directory -Force $dir | Out-Null
        Move-Item $_.FullName (Join-Path $dir "$view.png") -Force
    }
}
exit $code
