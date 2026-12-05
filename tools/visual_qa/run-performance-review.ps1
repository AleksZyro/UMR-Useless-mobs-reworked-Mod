param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[a-z0-9][a-z0-9-]{2,60}$')]
    [string] $ReviewName,
    [string] $OcelotCandidate = 'Modelle/Exports/umr-studio/ocelot/native-v92-high-cuff-flare-20260924/rig/ocelot.skinmesh',
    [string] $OcelotTexture = 'Modelle/Exports/umr-studio/ocelot/native-v92-high-cuff-flare-20260924/surface/ocelot.png',
    [string] $Counts = '1,16,64',
    [string] $SourceWorld = 'New World (5)',
    [string] $JavaHome = 'C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot'
)

# Visible-window, opt-in render measurement. This runner never uses the hidden
# window agent: its timing would not be a normal gameplay FPS measurement.
# Candidate resources are copied only for this client run and restored by hash.
$ErrorActionPreference = 'Stop'
$qaRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
function Resolve-QaPath([string] $relative) {
    $resolved = [IO.Path]::GetFullPath((Join-Path $qaRoot $relative))
    if (-not $resolved.StartsWith($qaRoot + [IO.Path]::DirectorySeparatorChar,
            [StringComparison]::OrdinalIgnoreCase)) { throw "Outside QA worktree: $relative" }
    return $resolved
}

$qaReview = Resolve-QaPath "Modelle/Exports/model_qa/$ReviewName"
$qaSourceWorld = Resolve-QaPath "run/saves/$SourceWorld"
$qaCandidate = Resolve-QaPath $OcelotCandidate
$qaTextureSource = if ($OcelotTexture) { Resolve-QaPath $OcelotTexture } else { $null }
if (Test-Path -LiteralPath $qaReview) { throw 'Review directory already exists; choose a new name' }
if (-not (Test-Path -LiteralPath (Join-Path $qaSourceWorld 'level.dat'))) { throw 'Source save missing' }
if (-not (Test-Path -LiteralPath (Join-Path $JavaHome 'bin/java.exe'))) { throw 'Java runtime missing' }
if (-not (Test-Path -LiteralPath $qaCandidate)) { throw 'Ocelot candidate missing' }
if ($qaTextureSource -and -not (Test-Path -LiteralPath $qaTextureSource)) { throw 'Ocelot texture missing' }
if ($Counts -notmatch '^[1-9][0-9]{0,2}(,[1-9][0-9]{0,2})*$') { throw 'Counts must be comma-separated positive integers' }
foreach ($qaCount in $Counts.Split(',')) {
    if ([int]$qaCount -gt 256) { throw 'Each performance count must be <= 256' }
}

New-Item -ItemType Directory -Path $qaReview | Out-Null
$qaWorldName = "$ReviewName-ocelot"
$qaWorld = Resolve-QaPath "run/saves/$qaWorldName"
if (Test-Path -LiteralPath $qaWorld) { throw 'QA save already exists' }
Copy-Item -LiteralPath $qaSourceWorld -Destination $qaWorld -Recurse

$qaRuntime = Resolve-QaPath 'src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/ocelot.skinmesh'
$qaBuilt = Resolve-QaPath 'build/resources/main/assets/usless_mobs/meshes/entity/custom3d/weighted/ocelot.skinmesh'
$qaTextureRuntime = Resolve-QaPath 'src/main/resources/assets/usless_mobs/textures/entity/custom3d/minecraft_native/ocelot.png'
$qaTextureBuilt = Resolve-QaPath 'build/resources/main/assets/usless_mobs/textures/entity/custom3d/minecraft_native/ocelot.png'
$qaCandidateHash = (Get-FileHash -LiteralPath $qaCandidate).Hash
$qaTextureHash = if ($qaTextureSource) { (Get-FileHash -LiteralPath $qaTextureSource).Hash } else { $null }
$qaTargets = @($qaRuntime, $qaBuilt)
if ($qaTextureSource) { $qaTargets += @($qaTextureRuntime, $qaTextureBuilt) }
$qaBackups = @{}

Push-Location $qaRoot
try {
    $qaPreviousJava = $env:JAVA_HOME
    $env:JAVA_HOME = $JavaHome
    foreach ($qaTarget in $qaTargets) {
        if (-not (Test-Path -LiteralPath $qaTarget)) { throw "Missing runtime/build resource: $qaTarget" }
        $qaIsTexture = $qaTarget -in @($qaTextureRuntime, $qaTextureBuilt)
        $qaBackupName = if ($qaIsTexture) {
            if ($qaTarget -eq $qaTextureRuntime) { 'ocelot.texture.source.before.png' } else { 'ocelot.texture.built.before.png' }
        } else {
            if ($qaTarget -eq $qaRuntime) { 'ocelot.mesh.source.before.skinmesh' } else { 'ocelot.mesh.built.before.skinmesh' }
        }
        $qaBackup = Join-Path $qaReview $qaBackupName
        Copy-Item -LiteralPath $qaTarget -Destination $qaBackup
        $qaBackups[$qaTarget] = @{ Path = $qaBackup; Hash = (Get-FileHash -LiteralPath $qaTarget).Hash }
    }
    try {
        Copy-Item -LiteralPath $qaCandidate -Destination $qaRuntime
        if ($qaTextureSource) { Copy-Item -LiteralPath $qaTextureSource -Destination $qaTextureRuntime }
        $qaLog = Join-Path $qaReview 'ocelot-performance.gradle.log'
        & .\gradlew.bat runClient "-Dorg.gradle.java.home=$JavaHome" '-PumrQaScene=ocelot' `
            '-PumrQaPerformance=true' "-PumrQaPerformanceCounts=$Counts" '-PumrQaClearWeather=true' `
            '-PumrQaExit=true' "--args=--quickPlaySingleplayer $qaWorldName --width=1280 --height=720" *> $qaLog
        if ($LASTEXITCODE -ne 0) { throw 'Performance client failed; inspect ocelot-performance.gradle.log' }
        if ((Get-FileHash -LiteralPath $qaBuilt).Hash -ne $qaCandidateHash) { throw 'Built mesh mismatch' }
        if ($qaTextureSource -and (Get-FileHash -LiteralPath $qaTextureBuilt).Hash -ne $qaTextureHash) {
            throw 'Built texture mismatch'
        }
        Copy-Item -LiteralPath 'run/logs/latest.log' -Destination (Join-Path $qaReview 'ocelot-performance.log')
        $qaMeasurements = @(Select-String -LiteralPath (Join-Path $qaReview 'ocelot-performance.log') -Pattern 'QA_PERF_MEASUREMENT')
        $qaExpectedCounts = @($Counts.Split(',') | ForEach-Object { [int]$_ })
        if ($qaMeasurements.Count -ne $qaExpectedCounts.Count) {
            throw "Expected $($qaExpectedCounts.Count) performance measurements, found $($qaMeasurements.Count)"
        }
        foreach ($qaCount in $qaExpectedCounts) {
            if (-not ($qaMeasurements.Line -match "count=$qaCount\b")) {
                throw "Missing performance measurement for count=$qaCount"
            }
        }
        if (-not (Select-String -LiteralPath (Join-Path $qaReview 'ocelot-performance.log') -Pattern 'QA_SCENE_CLEANUP_COMPLETE scene=ocelot' -Quiet)) {
            throw 'Performance scene cleanup not confirmed'
        }
        if (-not (Select-String -LiteralPath (Join-Path $qaReview 'ocelot-performance.log') -Pattern 'QA_HITBOX_STATE_RESTORED' -Quiet)) {
            throw 'QA state restoration not confirmed'
        }
        Write-Output "QA_PERFORMANCE_COMPLETE counts=$Counts candidate=$qaCandidateHash review=$qaReview"
    } finally {
        foreach ($qaTarget in $qaTargets) {
            if (Test-Path -LiteralPath $qaTarget) {
                Copy-Item -LiteralPath $qaBackups[$qaTarget].Path -Destination $qaTarget
            }
        }
        foreach ($qaTarget in $qaTargets) {
            if ((Get-FileHash -LiteralPath $qaTarget).Hash -ne $qaBackups[$qaTarget].Hash) {
                throw "Runtime resource was not restored: $qaTarget"
            }
        }
    }
} finally {
    $env:JAVA_HOME = $qaPreviousJava
    Pop-Location
}
