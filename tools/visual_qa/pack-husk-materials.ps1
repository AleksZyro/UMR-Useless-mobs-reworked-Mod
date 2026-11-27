param(
    [Parameter(Mandatory=$true)][string]$Sheet,
    [Parameter(Mandatory=$true)][string]$Palette,
    [Parameter(Mandatory=$true)][string]$Output
)
# Pixel copying/nearest-neighbour packaging only; no generated repaint.
$ErrorActionPreference='Stop'
$outPath=[IO.Path]::GetFullPath($Output)
if (Test-Path -LiteralPath $outPath) { throw 'Atlas exists; never overwrite' }
Add-Type -AssemblyName System.Drawing
$sheetImage=[Drawing.Bitmap]::new((Resolve-Path -LiteralPath $Sheet).Path)
$paletteImage=[Drawing.Bitmap]::new((Resolve-Path -LiteralPath $Palette).Path)
$atlas=[Drawing.Bitmap]::new(128,128)
try {
    if ($sheetImage.Width -ne 1536 -or $sheetImage.Height -ne 1024) { throw 'Expected reviewed 1536x1024 six-cell sheet' }
    if ($paletteImage.Width -ne 16 -or $paletteImage.Height -ne 16) { throw 'Expected protected 16x16 palette' }
    for ($tile=0; $tile -lt 6; $tile++) {
        for ($y=0; $y -lt 32; $y++) {
            for ($x=0; $x -lt 32; $x++) {
                # 28px material plus two-pixel clamped edge gutters on each side.
                $u=[Math]::Max(0,[Math]::Min(27,$x-2))
                $v=[Math]::Max(0,[Math]::Min(27,$y-2))
                $sx=($tile%3)*512+[int][Math]::Floor(($u+.5)*512/28)
                $sy=[int][Math]::Floor($tile/3)*512+[int][Math]::Floor(($v+.5)*512/28)
                $atlas.SetPixel(($tile%3)*32+$x,[int][Math]::Floor($tile/3)*32+$y,$sheetImage.GetPixel($sx,$sy))
            }
        }
    }
    for ($y=0; $y -lt 16; $y++) {
        for ($x=0; $x -lt 16; $x++) { $atlas.SetPixel($x,96+$y,$paletteImage.GetPixel($x,$y)) }
    }
    $atlas.Save($outPath,[Drawing.Imaging.ImageFormat]::Png)
} finally {
    $atlas.Dispose(); $sheetImage.Dispose(); $paletteImage.Dispose()
}
