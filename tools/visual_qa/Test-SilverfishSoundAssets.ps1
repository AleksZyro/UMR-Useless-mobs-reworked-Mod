param(
    [string]$AssetRoot = 'C:/Users/Andrin/.gradle/caches/forge_gradle/assets'
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$assetIndex = Get-Content -LiteralPath (Join-Path $AssetRoot 'indexes/5.json') -Raw | ConvertFrom-Json
$checked = [System.Collections.Generic.HashSet[string]]::new()
function Resolve-VerifiedAsset([string]$key) {
    $entry = $assetIndex.objects.PSObject.Properties[$key].Value
    if (-not $entry) { throw "Missing vanilla asset: $key" }
    $path = Join-Path $AssetRoot ('objects/' + $entry.hash.Substring(0, 2) + '/' + $entry.hash)
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA1).Hash.ToLowerInvariant() -ne $entry.hash) {
        throw "Invalid asset bytes: $key"
    }
    return $path
}
$vanilla = Get-Content -LiteralPath (Resolve-VerifiedAsset 'minecraft/sounds.json') -Raw | ConvertFrom-Json
function Test-Sound([object]$sound) {
    $name = if ($sound -is [string]) { $sound } else { $sound.name }
    $name = $name -replace '^minecraft:', ''
    if ($sound -isnot [string] -and $sound.type -eq 'event') {
        $event = $vanilla.PSObject.Properties[$name].Value
        if (-not $event) { throw "Unknown vanilla sound event: $name" }
        foreach ($variant in $event.sounds) { Test-Sound $variant }
    } else {
        $key = 'minecraft/sounds/' + $name + '.ogg'
        Resolve-VerifiedAsset $key | Out-Null
        $checked.Add($key) | Out-Null
    }
}
$definitions = Get-Content -LiteralPath (Join-Path $projectRoot 'src/main/resources/assets/usless_mobs/sounds.json') -Raw | ConvertFrom-Json
foreach ($event in $definitions.PSObject.Properties | Where-Object Name -Like 'corrupted_silverfish_*') {
    foreach ($sound in $event.Value.sounds) { Test-Sound $sound }
}
foreach ($eventName in 'block.amethyst_block.step', 'block.amethyst_block.hit', 'block.amethyst_block.break', 'block.amethyst_block.chime', 'entity.silverfish.step') {
    $event = $vanilla.PSObject.Properties[$eventName].Value
    if (-not $event) { throw "Missing effect event: $eventName" }
    foreach ($sound in $event.sounds) { Test-Sound $sound }
}
"SILVERFISH_SOUND_ASSETS_PASS unique_ogg_files=$($checked.Count) verified_sha1=true"
