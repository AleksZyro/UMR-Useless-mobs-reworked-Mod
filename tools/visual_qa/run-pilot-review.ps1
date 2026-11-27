param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[a-z0-9][a-z0-9-]{2,60}$')]
    [string] $ReviewName,
    [ValidateSet('ocelot', 'rooted_husk')]
    [string[]] $Mobs = @('ocelot', 'rooted_husk'),
    [switch] $Combat,
    [switch] $HeadDetail,
    [string] $OcelotCandidate = 'Modelle/Exports/ocelot_v2/body_frame_candidate/ocelot.skinmesh',
    [string] $OcelotTexture = '',
    [string] $SourceWorld = 'New World (5)',
    [string] $JavaHome = 'C:\Program Files\Eclipse Adoptium\jdk-17.0.20.101-hotspot'
)

# Run only with no other client/build using this worktree. Keep the copied
# worlds and evidence; this runner never deletes or promotes model assets.
$ErrorActionPreference = 'Stop'
if ($HeadDetail -and ($Combat -or $Mobs.Count -ne 1 -or $Mobs[0] -ne 'ocelot')) {
    throw 'HeadDetail requires only ocelot without Combat'
}
$qaRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
function Resolve-QaPath([string] $relative) {
    $resolved = [IO.Path]::GetFullPath((Join-Path $qaRoot $relative))
    if (-not $resolved.StartsWith($qaRoot + [IO.Path]::DirectorySeparatorChar,
            [StringComparison]::OrdinalIgnoreCase)) { throw "Outside QA worktree: $relative" }
    return $resolved
}

if ($SourceWorld -ne [IO.Path]::GetFileName($SourceWorld)) {
    throw 'SourceWorld must be a single existing save directory name'
}
$qaReview = Resolve-QaPath "Modelle/Exports/model_qa/$ReviewName"
$qaSourceWorld = Resolve-QaPath "run/saves/$SourceWorld"
if (Test-Path -LiteralPath $qaReview) { throw 'Review directory already exists; choose a new name' }
if (-not (Test-Path -LiteralPath (Join-Path $qaSourceWorld 'level.dat'))) { throw 'Source save missing' }
if (-not (Test-Path -LiteralPath (Join-Path $JavaHome 'bin/java.exe'))) { throw 'Java runtime missing' }
if (-not (Test-Path -LiteralPath (Resolve-QaPath 'build/hidden-window-agent/hidden-window-agent.jar'))) {
    throw 'Hidden-window agent missing; build and verify tools/visual_qa/hidden_window_agent first'
}

New-Item -ItemType Directory -Path $qaReview | Out-Null
$qaPreviousJava = $env:JAVA_HOME
Push-Location $qaRoot
try {
    $env:JAVA_HOME = $JavaHome
    foreach ($qaMob in $Mobs) {
        $qaWorldName = "$ReviewName-$qaMob"
        $qaWorld = Resolve-QaPath "run/saves/$qaWorldName"
        if (Test-Path -LiteralPath $qaWorld) { throw 'QA save already exists' }
        Copy-Item -LiteralPath $qaSourceWorld -Destination $qaWorld -Recurse
        $qaCandidate = if ($qaMob -eq 'ocelot') {
            Resolve-QaPath $OcelotCandidate
        } else {
            Resolve-QaPath 'Modelle/Exports/rooted_husk_v1/pivot_frame_candidate/rooted_husk.skinmesh'
        }
        $qaRuntime = Resolve-QaPath "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/$qaMob.skinmesh"
        $qaBuilt = Resolve-QaPath "build/resources/main/assets/usless_mobs/meshes/entity/custom3d/weighted/$qaMob.skinmesh"
        $qaCandidateHash = (Get-FileHash -LiteralPath $qaCandidate).Hash
        $qaTargets = @($qaRuntime, $qaBuilt)
        $qaTextureSource = $null
        if ($qaMob -eq 'ocelot' -and $OcelotTexture) {
            $qaTextureSource = Resolve-QaPath $OcelotTexture
            $qaTextureHash = (Get-FileHash -LiteralPath $qaTextureSource).Hash
            $qaTextureRuntime = Resolve-QaPath 'src/main/resources/assets/usless_mobs/textures/entity/custom3d/minecraft_native/ocelot.png'
            $qaTextureBuilt = Resolve-QaPath 'build/resources/main/assets/usless_mobs/textures/entity/custom3d/minecraft_native/ocelot.png'
            $qaTargets += @($qaTextureRuntime, $qaTextureBuilt)
        }
        $qaBackups = @{}
        foreach ($qaTarget in $qaTargets) {
            if (-not (Test-Path -LiteralPath $qaTarget)) { throw 'Run classes first: baseline mesh missing' }
            $qaKind = if ($qaTarget -eq $qaRuntime) { 'source' } else { 'built' }
            $qaBackup = Join-Path $qaReview "$qaMob.$qaKind.before.skinmesh"
            $qaExpectedHash = $qaCandidateHash
            if ($qaTextureSource -and $qaTarget -in @($qaTextureRuntime, $qaTextureBuilt)) {
                $qaKind = if ($qaTarget -eq $qaTextureRuntime) { 'source' } else { 'built' }
                $qaBackup = Join-Path $qaReview "$qaMob.texture.$qaKind.before.png"
                $qaExpectedHash = $qaTextureHash
            }
            Copy-Item -LiteralPath $qaTarget -Destination $qaBackup
            $qaBackups[$qaTarget] = @{Path=$qaBackup; Hash=(Get-FileHash -LiteralPath $qaTarget).Hash; CandidateHash=$qaExpectedHash}
        }
        try {
            Copy-Item -LiteralPath $qaCandidate -Destination $qaRuntime
            if ($qaTextureSource) { Copy-Item -LiteralPath $qaTextureSource -Destination $qaTextureRuntime }
            $qaStarted = Get-Date
            $qaCombatOption = "-PumrQaCombat=$($Combat.IsPresent.ToString().ToLowerInvariant())"
            $qaHeadDetailOption = "-PumrQaHeadDetail=$($HeadDetail.IsPresent.ToString().ToLowerInvariant())"
            & .\gradlew.bat runClient "-Dorg.gradle.java.home=$JavaHome" "-PumrQaScene=$qaMob" `
                '-PumrQaHidden=true' '-PumrQaClearWeather=true' '-PumrQaExit=true' $qaCombatOption $qaHeadDetailOption "--args=--quickPlaySingleplayer $qaWorldName --width=1280 --height=720" `
                *> (Join-Path $qaReview "$qaMob.gradle.log")
            if ($LASTEXITCODE -ne 0) { throw "Client failed for $qaMob; inspect its Gradle log" }
            if ((Get-FileHash -LiteralPath $qaBuilt).Hash -ne $qaCandidateHash) { throw 'Built mesh mismatch' }
            if ($qaTextureSource -and (Get-FileHash -LiteralPath $qaTextureBuilt).Hash -ne $qaTextureHash) {
                throw 'Built texture mismatch'
            }
            $qaPictures = @(Get-ChildItem -LiteralPath 'run/screenshots' -Filter "umr-qa-$qaMob-*.png" |
                Where-Object LastWriteTime -ge $qaStarted)
            foreach ($qaPicture in $qaPictures) {
                Copy-Item -LiteralPath $qaPicture.FullName -Destination $qaReview
                $qaPose = [IO.Path]::ChangeExtension($qaPicture.FullName, 'pose.json')
                if (-not (Test-Path -LiteralPath $qaPose) -or (Get-Item -LiteralPath $qaPose).LastWriteTime -lt $qaStarted) {
                    throw 'Missing matching pose snapshot'
                }
                Copy-Item -LiteralPath $qaPose -Destination $qaReview
                $qaPoseData = Get-Content -LiteralPath $qaPose -Raw | ConvertFrom-Json
                if ($qaPicture.Name -like '*-head-detail-*' -and $qaPoseData.head_detail_camera_active -ne $true) {
                    throw 'Head detail capture did not use the detail camera'
                }
                if ($null -eq $qaPoseData.render_frame -or $qaPoseData.render_frame -le 0 -or
                        $qaPoseData.capture_frame -ne $qaPoseData.render_frame -or
                        $qaPoseData.capture_stage -ne 'render_tick_end' -or
                        $qaPoseData.capture_ready_tick -ne $qaPoseData.render_ready_tick) {
                    throw 'Capture and pose do not belong to the same rendered frame'
                }
            }
            Copy-Item -LiteralPath 'run/logs/latest.log' -Destination (Join-Path $qaReview "$qaMob.log")
            $qaExpected = if ($Combat) { 89 } elseif ($qaMob -eq 'ocelot') { 42 } else { 39 }
            if ($HeadDetail) { $qaExpected += 6 }
            if ($qaPictures.Count -lt $qaExpected) { throw "Missing fresh captures: $($qaPictures.Count)/$qaExpected" }
            if ($HeadDetail) {
                foreach ($qaSuffix in @('front', 'quarter', 'opposite', 'bite-408', 'bite-411', 'bite-414')) {
                    if ($qaPictures.Name -notcontains "umr-qa-$qaMob-head-detail-$qaSuffix.png") {
                        throw "Missing head detail capture: $qaSuffix"
                    }
                }
            }
            if (-not $Combat) {
            foreach ($qaSuffix in @('opposite-hitbox-idle', 'rear-hitbox-idle', 'rear-hitbox-head') +
                    @(246,250,254,258,262,266,270,274,278,282 | ForEach-Object { "opposite-hitbox-walk-$_" }) +
                    @(298,301,304 | ForEach-Object { "opposite-hitbox-attack-$_" })) {
                if ($qaPictures.Name -notcontains "umr-qa-$qaMob-$qaSuffix.png") {
                    throw "Missing counterview capture: $qaSuffix"
                }
            }
            } elseif (-not (Select-String -LiteralPath (Join-Path $qaReview "$qaMob.log") `
                    -Pattern 'QA_COMBAT_END.*damageEvents=[1-9]' -Quiet)) {
                throw 'No real combat damage observed; inspect the saved evidence'
            }
            if ($Combat -and $qaMob -eq 'ocelot') {
                & python (Join-Path $PSScriptRoot 'audit_ocelot_combat.py') (Join-Path $qaReview "$qaMob.log")
                if ($LASTEXITCODE -ne 0) { throw 'Combat evidence audit failed; inspect the saved evidence' }
            }
            if (-not $Combat -and $qaMob -eq 'rooted_husk') {
                & python (Join-Path $PSScriptRoot 'husk_pose_attack_evidence.py') $qaReview
                if ($LASTEXITCODE -ne 0) { throw 'Husk attack poses did not advance; inspect the saved evidence' }
            }
            if (-not (Select-String -LiteralPath (Join-Path $qaReview "$qaMob.log") `
                    -Pattern "QA_SCENE_CLEANUP_COMPLETE scene=$qaMob" -Quiet)) { throw 'Scene cleanup not confirmed' }
            if (-not (Select-String -LiteralPath (Join-Path $qaReview "$qaMob.log") `
                    -Pattern 'QA_HITBOX_STATE_RESTORED' -Quiet)) { throw 'Debug-state restoration not confirmed' }
            Write-Output "QA_CAPTURE_SET_COMPLETE mob=$qaMob images=$($qaPictures.Count) candidate=$qaCandidateHash"
        } finally {
            foreach ($qaTarget in $qaTargets) {
                if ((Test-Path -LiteralPath $qaTarget) -and
                        (Get-FileHash -LiteralPath $qaTarget).Hash -eq $qaBackups[$qaTarget].CandidateHash) {
                    Copy-Item -LiteralPath $qaBackups[$qaTarget].Path -Destination $qaTarget
                }
            }
            foreach ($qaTarget in $qaTargets) {
                if ((Get-FileHash -LiteralPath $qaTarget).Hash -ne $qaBackups[$qaTarget].Hash) {
                    throw "Concurrent change retained, not overwritten: $qaTarget"
                }
            }
            Write-Output "QA_ORIGINALS_RESTORED mob=$qaMob"
        }
    }
} finally {
    $env:JAVA_HOME = $qaPreviousJava
    Pop-Location
}
