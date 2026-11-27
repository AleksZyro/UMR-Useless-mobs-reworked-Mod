[CmdletBinding()]
param(
    [string]$Candidate = 'Modelle/Exports/umr-studio/ocelot/native-v2-e2e-20260920',
    [string]$RuntimeMesh = '',
    [string]$RuntimeTexture = '',
    [string]$ClientLog = ''
)

$ErrorActionPreference = 'Stop'
$worktree = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$runner = Join-Path $PSScriptRoot 'umr_studio.py'
$focusTests = @(
    'tools/tests/test_umr_studio_bbmodel.py',
    'tools/tests/test_umr_studio_umskin1.py',
    'tools/tests/test_form_comparison.py',
    'tools/tests/test_pilot_review_runner.py'
)

function Invoke-Checked {
    param(
        [string]$Label,
        [string]$FilePath,
        [string[]]$ArgumentList,
        [int[]]$ExpectedExitCodes = @(0),
        [switch]$CaptureOutput
    )

    $output = @(& $FilePath @ArgumentList 2>&1)
    $exitCode = $LASTEXITCODE
    if ($ExpectedExitCodes -notcontains $exitCode) {
        throw "$Label fehlgeschlagen (exit=$exitCode): $($output -join "`n")"
    }
    if ($CaptureOutput) {
        return [pscustomobject]@{ ExitCode = $exitCode; Output = ($output -join "`n") }
    }
    Write-Output "$Label PASS"
}

function Resolve-WorktreePath {
    param(
        [string]$PathValue,
        [string]$Label
    )

    if ([string]::IsNullOrWhiteSpace($PathValue)) {
        throw "$Label fehlt."
    }
    $unresolved = if ([IO.Path]::IsPathRooted($PathValue)) {
        [IO.Path]::GetFullPath($PathValue)
    } else {
        [IO.Path]::GetFullPath((Join-Path $worktree $PathValue))
    }
    $resolved = (Resolve-Path -LiteralPath $unresolved -ErrorAction Stop).Path
    $rootPrefix = ([IO.Path]::GetFullPath($worktree)).TrimEnd('\') + '\'
    if (-not $resolved.StartsWith($rootPrefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "$Label liegt ausserhalb des kanonischen Worktrees: $resolved"
    }
    return $resolved
}

function Read-ClientHash {
    param(
        [string]$Text,
        [string]$Pattern,
        [string]$Label
    )

    $match = [regex]::Match($Text, $Pattern, [Text.RegularExpressions.RegexOptions]::IgnoreCase)
    if (-not $match.Success) {
        throw "$Label fehlt in der Client-Evidenz."
    }
    return $match.Groups[1].Value.ToUpperInvariant()
}

function Read-ClientPath {
    param(
        [string]$Text,
        [string]$Pattern,
        [string]$Label
    )

    $match = [regex]::Match($Text, $Pattern)
    if (-not $match.Success) {
        throw "$Label fehlt in der Client-Evidenz."
    }
    return $match.Groups[1].Value
}

function Invoke-ClientEvidenceCheck {
    $candidateDirectory = Resolve-WorktreePath $Candidate 'Kandidat'
    $manifestPath = Join-Path $candidateDirectory 'manifest.json'
    $manifest = Get-Content -Raw -LiteralPath $manifestPath | ConvertFrom-Json
    $evidenceDirectory = Resolve-WorktreePath (Join-Path $Candidate 'evidence') 'Kandidaten-Evidenz'
    $clientEvidence = Get-ChildItem -LiteralPath $evidenceDirectory -Filter 'client-qa-run-*.md' -File |
        Sort-Object Name |
        Select-Object -Last 1
    if ($null -eq $clientEvidence) {
        throw "Keine client-qa-run-*.md-Evidenz im Kandidaten gefunden."
    }
    $text = Get-Content -Raw -LiteralPath $clientEvidence.FullName
    $expectedMesh = Read-ClientHash $text 'Kandidaten-SHA-256:\s*`?([0-9A-F]{64})`?' 'Kandidaten-SHA-256'
    $expectedTexture = Read-ClientHash $text 'Textur-SHA-256:\s*`?([0-9A-F]{64})`?' 'Textur-SHA-256'
    $expectedLog = Read-ClientHash $text 'Log-SHA-256:\s*`?([0-9A-F]{64})`?' 'Log-SHA-256'
    $candidateMeshRelative = Read-ClientPath $text 'Kandidat:\s*`([^`]+)`' 'Kandidatenpfad'
    $evidenceLogRelative = Read-ClientPath $text 'Log:\s*`([^`]+)`' 'Clientlogpfad'

    if ([string]::IsNullOrWhiteSpace($RuntimeMesh)) {
        if ([string]$manifest.mob -ne 'ocelot') {
            throw 'RuntimeMesh muss für einen Mob ausserhalb des Ozelot-Smoke-Profils angegeben werden.'
        }
        $RuntimeMesh = 'src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/ocelot.skinmesh'
    }
    if ([string]::IsNullOrWhiteSpace($RuntimeTexture)) {
        if ([string]$manifest.mob -ne 'ocelot') {
            throw 'RuntimeTexture muss für einen Mob ausserhalb des Ozelot-Smoke-Profils angegeben werden.'
        }
        $RuntimeTexture = 'src/main/resources/assets/usless_mobs/textures/entity/custom3d/minecraft_native/ocelot.png'
    }
    if ([string]::IsNullOrWhiteSpace($ClientLog)) {
        $ClientLog = $evidenceLogRelative
    }

    $candidateMesh = Resolve-WorktreePath (Join-Path $Candidate $candidateMeshRelative) 'Kandidaten-Rig'
    $candidateTexture = Resolve-WorktreePath (Join-Path $Candidate (Join-Path 'surface' ("{0}.png" -f $manifest.mob))) 'Kandidaten-Textur'
    $runtimeMeshPath = Resolve-WorktreePath $RuntimeMesh 'Runtime-Rig'
    $runtimeTexturePath = Resolve-WorktreePath $RuntimeTexture 'Runtime-Textur'
    $clientLogPath = Resolve-WorktreePath $ClientLog 'Clientlog'

    $candidateMeshHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $candidateMesh).Hash.ToUpperInvariant()
    $runtimeMeshHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $runtimeMeshPath).Hash.ToUpperInvariant()
    $candidateTextureHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $candidateTexture).Hash.ToUpperInvariant()
    $runtimeTextureHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $runtimeTexturePath).Hash.ToUpperInvariant()
    $clientLogHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $clientLogPath).Hash.ToUpperInvariant()

    if ($candidateMeshHash -ne $expectedMesh -or $runtimeMeshHash -ne $expectedMesh -or $candidateMeshHash -ne $runtimeMeshHash) {
        throw "Client-Evidenz-Rig stimmt nicht mit Kandidat und Runtime überein."
    }
    if ($candidateTextureHash -ne $expectedTexture -or $runtimeTextureHash -ne $expectedTexture -or $candidateTextureHash -ne $runtimeTextureHash) {
        throw "Client-Evidenz-Textur stimmt nicht mit Kandidat und Runtime überein."
    }
    if ($clientLogHash -ne $expectedLog) {
        throw "Clientlog-Hash stimmt nicht mit der gespeicherten Client-Evidenz überein."
    }
    Write-Output "client-evidence PASS evidence=$($clientEvidence.Name) mesh=$candidateMeshHash texture=$candidateTextureHash log=$clientLogHash"
}

Push-Location $worktree
try {
    Invoke-Checked 'project-truth' 'python' @('tools/verify_umr_project_truth.py')
    Invoke-Checked 'plugin-tests' 'python' @('-m', 'pytest', 'plugins/umr-studio/tests', '-q')
    Invoke-Checked 'umr-focus-tests' 'python' (@('-m', 'pytest') + $focusTests + @('-q'))
    $inspect = Invoke-Checked 'inspect' 'python' @($runner, 'inspect', '--json') -CaptureOutput
    $inspectReport = $inspect.Output | ConvertFrom-Json
    if ($inspectReport.mod.minecraft -ne '1.20.1' -or $inspectReport.mod.geckolib -ne '4.8.4') {
        throw "Unerwartete Minecraft-/GeckoLib-Version: minecraft=$($inspectReport.mod.minecraft), geckolib=$($inspectReport.mod.geckolib)"
    }
    if ($inspectReport.toolchain.cloud_or_paid_generators_enabled -ne $false) {
        throw 'Inspector meldet einen aktivierten Cloud-/Paid-Generator.'
    }
    $doctor = Invoke-Checked 'doctor' 'python' @($runner, 'doctor', '--json') -CaptureOutput
    $doctorReport = $doctor.Output | ConvertFrom-Json
    if ($doctorReport.mcp_config.external_servers_enabled -ne $false) {
        throw 'Doctor meldet externe MCP-Server; der lokale Workflow bleibt dadurch nicht isoliert.'
    }
    if ($doctorReport.toolchain.cloud_or_paid_generators_enabled -ne $false) {
        throw 'Doctor meldet einen aktivierten Cloud-/Paid-Generator.'
    }
    Write-Output 'guardrails PASS minecraft=1.20.1 geckolib=4.8.4 cloud_or_paid=false external_mcp=false'
    Invoke-ClientEvidenceCheck

    $qa = Invoke-Checked 'qa-gate' 'python' @($runner, 'qa', '--candidate', $Candidate, '--json') @(0, 1) -CaptureOutput
    $report = $qa.Output | ConvertFrom-Json
    if (($report.passed -and $qa.ExitCode -ne 0) -or (-not $report.passed -and $qa.ExitCode -ne 1)) {
        throw "QA-Gate und Exit-Code widersprechen sich: passed=$($report.passed), exit=$($qa.ExitCode)"
    }
    if (@('blocked', 'eligible_for_manual_review') -notcontains $report.promotion) {
        throw "Unerlaubter QA-Promotionstatus: $($report.promotion)"
    }
    $formCheck = @($report.checks | Where-Object { $_.name -eq 'form_review' })[0]
    if ($null -eq $formCheck -or $formCheck.detail -notmatch 'status=(pending; evidence=not_reviewed|rejected; evidence=ok|approved; evidence=ok)') {
        throw "Unerwarteter Form-Gate-Status: $($formCheck.detail)"
    }
    if ($report.runtime_promotion_performed -ne $false) {
        throw 'Smoke-Runner meldet eine unerlaubte Runtime-Promotion.'
    }
    $formStatus = if ($formCheck.detail -match 'status=([^;]+)') { $Matches[1] } else { 'unknown' }
    Write-Output "UMR_STUDIO_WORKFLOW_SMOKE_PASS candidate=$Candidate form=$formStatus promotion=$($report.promotion)"
}
finally {
    Pop-Location
}
