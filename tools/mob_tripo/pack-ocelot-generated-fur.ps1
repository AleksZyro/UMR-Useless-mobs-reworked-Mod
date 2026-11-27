param(
    [Parameter(Mandatory=$true)][string] $BaseCandidate,
    [Parameter(Mandatory=$true)][string] $Sheet,
    [Parameter(Mandatory=$true)][string] $OutputDirectory
)
# Packaging only: crop/nearest-neighbour resize the ChatGPT-generated swatches.
# No procedural repaint, palette adjustment, geometry or runtime modification.
$ErrorActionPreference = 'Stop'
$basePath = (Resolve-Path -LiteralPath $BaseCandidate).Path
$sheetPath = (Resolve-Path -LiteralPath $Sheet).Path
$outputPath = [IO.Path]::GetFullPath($OutputDirectory)
if (Test-Path -LiteralPath $outputPath) { throw 'Candidate already exists; choose a new directory' }
foreach ($file in @('ocelot.png', 'ocelot.skinmesh', 'ocelot-source.bbmodel', 'ocelot-rig-review.bbmodel')) {
    if (-not (Test-Path -LiteralPath (Join-Path $basePath $file) -PathType Leaf)) { throw "Missing $file" }
}
Add-Type -AssemblyName System.Drawing
$swatches = [Drawing.Bitmap]::new($sheetPath)
$atlas = [Drawing.Bitmap]::new((Join-Path $basePath 'ocelot.png'))
try {
    if ($atlas.Width -ne 256 -or $atlas.Height -ne 256) { throw 'Requires the 256-square v3 atlas' }
    if ($swatches.Width % 3 -ne 0 -or $swatches.Height % 2 -ne 0 -or
        $swatches.Width / 3 -ne $swatches.Height / 2) { throw 'Requires three by two equal square swatches' }
    $cellSize = [int]($swatches.Width / 3)
    $mapping = @(0,5,0, 0,5,0, 0,5,0, 1,1,1, 4,4,4, 1,1,1, 2,2,2, 3,3,3)
    # SetPixel preserves exact sampled bytes, including protected palette pixels.
    # Only copies existing source samples; no drawing or colour synthesis.
    for ($tile = 0; $tile -lt 24; $tile++) {
        $sample = $mapping[$tile]
        for ($y = 0; $y -lt 32; $y++) {
            for ($x = 0; $x -lt 32; $x++) {
                $sx = [int][Math]::Floor(($x + 0.5) * $cellSize / 32) + ($sample % 3) * $cellSize
                $sy = [int][Math]::Floor(($y + 0.5) * $cellSize / 32) + [int][Math]::Floor($sample / 3) * $cellSize
                $atlas.SetPixel(($tile % 8)*32+$x, 64+[int][Math]::Floor($tile/8)*32+$y, $swatches.GetPixel($sx,$sy))
            }
        }
    }
    New-Item -ItemType Directory -Path $outputPath | Out-Null
    $pngPath = Join-Path $outputPath 'ocelot.png'
    $atlas.Save($pngPath, [Drawing.Imaging.ImageFormat]::Png)
    $newSource = 'data:image/png;base64,' + [Convert]::ToBase64String([IO.File]::ReadAllBytes($pngPath))
    foreach ($name in @('ocelot-source.bbmodel', 'ocelot-rig-review.bbmodel')) {
        $raw = [IO.File]::ReadAllText((Join-Path $basePath $name))
        $doc = $raw | ConvertFrom-Json
        $oldSource = $doc.textures[0].source
        if (-not $oldSource.StartsWith('data:image/png;base64,')) { throw 'Embedded PNG missing' }
        # Literal replacement preserves all geometry, UV, bone and animation JSON.
        [IO.File]::WriteAllText((Join-Path $outputPath $name), $raw.Replace($oldSource, $newSource), [Text.UTF8Encoding]::new($false))
    }
    Copy-Item -LiteralPath (Join-Path $basePath 'ocelot.skinmesh') -Destination (Join-Path $outputPath 'ocelot.skinmesh')
    Write-Output 'TEXTURE_CANDIDATE_ONLY: geometry and UVs preserved; visual approval pending'
} finally {
    $swatches.Dispose()
    $atlas.Dispose()
}
