param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-z0-9-]{3,60}$')][string]$ReviewName,
    [string]$SourceWorld='New World (5)',
    [ValidateSet('ocelot','rooted_husk')][string]$Mob='ocelot',
    [switch]$Walk,
    [ValidateSet('baseline','upright')][string]$WalkStyle='baseline',
    [switch]$BodyStudy,
    [switch]$HeadStudy,
    [switch]$LimbStudy,
    [switch]$MaterialStudy,
    [ValidateSet('none','pounce_bite','rear_scratch','entity_state','axe_strike','axe_entity','axe_recovery','axe_combined')][string]$AttackStudy='none'
)
$ErrorActionPreference='Stop'
$qaHuskAxe=$AttackStudy -in @('axe_strike','axe_entity','axe_recovery','axe_combined')
$qaHuskWalk=$Mob -eq 'rooted_husk' -and $Walk
if ($AttackStudy -eq 'axe_combined' -and -not $qaHuskWalk) { throw 'Combined Husk study requires Walk' }
if ($qaHuskWalk -and (-not $LimbStudy -or $MaterialStudy -or $AttackStudy -notin @('none','axe_combined'))) { throw 'Husk walk requires its complete untextured limb study and a compatible attack mode' }
if ($qaHuskAxe -and ($Mob -ne 'rooted_husk' -or -not $LimbStudy -or $MaterialStudy)) { throw 'Axe preview requires the complete untextured Husk limb study' }
if ($MaterialStudy -and -not $LimbStudy) { throw 'Material study requires the complete Husk limb study' }
if ($LimbStudy -and ($Mob -ne 'rooted_husk' -or -not $HeadStudy -or -not $BodyStudy)) { throw 'Limb study requires Husk HeadStudy and BodyStudy' }
if ($HeadStudy -and $Mob -ne 'rooted_husk') { throw 'Head study is only available for Husk' }
if ($Mob -eq 'rooted_husk' -and (($BodyStudy -and -not $HeadStudy) -or $WalkStyle -ne 'baseline' -or ($AttackStudy -ne 'none' -and -not $qaHuskAxe))) { throw 'Unsupported Husk review combination' }
if (-not $qaHuskAxe -and $AttackStudy -ne 'none' -and ($Walk -or $BodyStudy -or $WalkStyle -ne 'baseline')) { throw 'Attack preview cannot mix body/walk selectors' }
if ($WalkStyle -ne 'baseline' -and -not $Walk) { throw 'Walk style requires -Walk' }
if ($Mob -eq 'ocelot' -and $BodyStudy -and $Walk -and $WalkStyle -ne 'upright') { throw 'Body study walk requires -WalkStyle upright' }
$qaRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
if ($SourceWorld -ne [IO.Path]::GetFileName($SourceWorld)) { throw 'Use one existing save name' }
if (Get-Process java,javaw -ErrorAction SilentlyContinue) { throw 'Another Java process is active; do not disturb it' }
$qaReview=Join-Path $qaRoot "Modelle/Exports/model_qa/$ReviewName"
$qaWorld=Join-Path $qaRoot "run/saves/$ReviewName"
$qaSource=Join-Path $qaRoot "run/saves/$SourceWorld"
if ((Test-Path -LiteralPath $qaReview) -or (Test-Path -LiteralPath $qaWorld)) { throw 'New review name required' }
if (-not (Test-Path -LiteralPath "$qaSource/level.dat")) { throw 'Source save missing' }
if (-not (Test-Path -LiteralPath "$qaRoot/build/hidden-window-agent/hidden-window-agent.jar")) { throw 'Verified hidden-window agent missing' }
New-Item -ItemType Directory -Path $qaReview | Out-Null
Copy-Item -LiteralPath $qaSource -Destination $qaWorld -Recurse
$qaStarted=Get-Date
$qaPreviousJava=$env:JAVA_HOME
$qaKind=if ($Walk) {'gecko_walk'} else {'gecko_idle'}
if ($AttackStudy -ne 'none') { $qaKind='gecko_attack' }
if ($AttackStudy -in @('entity_state','axe_entity','axe_recovery','axe_combined')) { $qaKind='gecko_entity' }
$qaCandidate=if ($Walk) {'Modelle/Exports/geckolib_walk_candidate/ocelot'} else {'Modelle/Exports/geckolib_idle_candidate/ocelot'}
if ($WalkStyle -eq 'upright') { $qaCandidate='Modelle/Exports/geckolib_walk_upright_candidate/ocelot' }
if ($BodyStudy) { $qaCandidate='Modelle/Exports/geckolib_body_candidate/ocelot' }
if ($AttackStudy -ne 'none') { $qaCandidate='Modelle/Exports/geckolib_attack_candidate/ocelot' }
if ($Mob -eq 'rooted_husk') { $qaCandidate='Modelle/Exports/geckolib_idle_candidate/rooted_husk' }
if ($HeadStudy) { $qaCandidate='Modelle/Exports/geckolib_head_candidate/rooted_husk' }
if ($HeadStudy -and $BodyStudy) { $qaCandidate='Modelle/Exports/geckolib_husk_body_candidate/rooted_husk' }
if ($LimbStudy) { $qaCandidate='Modelle/Exports/geckolib_husk_limb_candidate/rooted_husk' }
if ($MaterialStudy) { $qaCandidate='Modelle/Exports/geckolib_husk_material_candidate/rooted_husk' }
if ($qaHuskAxe) { $qaCandidate='Modelle/Exports/geckolib_husk_attack_candidate/rooted_husk' }
if ($qaHuskWalk) { $qaCandidate='Modelle/Exports/geckolib_husk_walk_candidate/rooted_husk' }
$qaBoneCount=if ($Mob -eq 'rooted_husk') {19} else {26}
$qaBodyFlag=if ($BodyStudy) {'-PumrQaBodyStudy=true'} else {'-PumrQaBodyStudy=false'}
$qaHeadFlag=if ($HeadStudy) {'-PumrQaHeadStudy=true'} else {'-PumrQaHeadStudy=false'}
$qaLimbFlag=if ($LimbStudy) {'-PumrQaLimbStudy=true'} else {'-PumrQaLimbStudy=false'}
$qaMaterialFlag=if ($MaterialStudy) {'-PumrQaMaterialStudy=true'} else {'-PumrQaMaterialStudy=false'}
$qaWalkFlag=if ($Walk) {'-PumrQaGeckoWalk=true'} else {'-PumrQaGeckoWalk=false'}
Push-Location $qaRoot
try {
    $env:JAVA_HOME='C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot'
    & python -m tools.visual_qa.gecko_review_inputs capture "$qaReview/inputs" --source $qaCandidate --mob $Mob
    if ($LASTEXITCODE -ne 0) { throw 'Could not retain exact pre-run inputs' }
    & .\gradlew.bat runClient "-Dorg.gradle.java.home=$env:JAVA_HOME" "-PumrQaScene=$Mob" `
        '-PumrQaHidden=true' '-PumrQaGeckoIdle=true' $qaWalkFlag $qaBodyFlag $qaHeadFlag $qaLimbFlag $qaMaterialFlag "-PumrQaWalkStyle=$WalkStyle" "-PumrQaGeckoAttack=$AttackStudy" '-PumrQaClearWeather=true' '-PumrQaExit=true' `
        "--args=--quickPlaySingleplayer $ReviewName --width=1280 --height=720" *> "$qaReview/client.gradle.log"
    if ($LASTEXITCODE -ne 0) { throw 'Gecko idle client failed; inspect retained log' }
    & python -m tools.visual_qa.gecko_review_inputs verify-built "$qaReview/inputs" --built 'build/resources/main'
    if ($LASTEXITCODE -ne 0) { throw 'Built resources differ from retained pre-run inputs' }
    $qaPictures=Get-ChildItem -LiteralPath 'run/screenshots' -Filter "umr-qa-$Mob-$qaKind-*.png" |
        Where-Object {$_.LastWriteTime -ge $qaStarted}
    if ($qaPictures.Count -ne 12) { throw "Expected 12 fresh captures, got $($qaPictures.Count)" }
    foreach($qaPicture in $qaPictures) {
        $qaPose=[IO.Path]::ChangeExtension($qaPicture.FullName, '.pose.json')
        if (-not (Test-Path -LiteralPath $qaPose) -or (Get-Item -LiteralPath $qaPose).LastWriteTime -lt $qaStarted) { throw 'Stale/missing pose' }
        $qaData=Get-Content -LiteralPath $qaPose -Raw | ConvertFrom-Json
        if ($qaData.scope -ne 'geckolib_bone_angles_not_weighted_matrices' -or
            $qaData.renderer -ne 'GeoReplacedEntityRenderer' -or $qaData.bones.Count -ne $qaBoneCount -or
            $qaData.render_frame -ne $qaData.capture_frame -or
            $qaData.render_ready_tick -ne $qaData.capture_ready_tick -or $qaData.capture_stage -ne 'render_tick_end') { throw 'Invalid Gecko render evidence' }
        Copy-Item -LiteralPath $qaPicture.FullName -Destination $qaReview
        Copy-Item -LiteralPath $qaPose -Destination $qaReview
    }
    Copy-Item -LiteralPath 'run/logs/latest.log' -Destination "$qaReview/client.log"
    foreach($qaMarker in @("QA_SCENE_CLEANUP_COMPLETE scene=$Mob",'QA_HITBOX_STATE_RESTORED')) {
        if (-not (Select-String -LiteralPath "$qaReview/client.log" -Pattern $qaMarker -Quiet)) { throw "Missing $qaMarker" }
    }
    Write-Output "GECKO_CAPTURE_PASS kind=$qaKind images=12 no_production_resource_swap=true"
} finally {
    $env:JAVA_HOME=$qaPreviousJava
    Pop-Location
}
