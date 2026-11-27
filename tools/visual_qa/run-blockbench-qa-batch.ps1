# Run Blockbench client QA for several mobs and build a contact sheet for each.
# Usage: .\tools\visual_qa\run-blockbench-qa-batch.ps1 "octopus:attack,grab,squeeze,ink:2.0:0.9" "giant_squid:grab,ink:5.5:2.5"
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Jobs)
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
foreach ($job in $Jobs) {
    $parts = $job.Split(':')
    $mob = $parts[0]
    $actions = if ($parts.Count -gt 1 -and $parts[1]) { $parts[1] } else { 'attack' }
    $distance = if ($parts.Count -gt 2 -and $parts[2]) { $parts[2] } else { '2.0' }
    $height = if ($parts.Count -gt 3 -and $parts[3]) { $parts[3] } else { '0.9' }
    $out = & (Join-Path $PSScriptRoot 'run-blockbench-mob-qa.ps1') -Mob $mob -Actions $actions -Distance $distance -Height $height
    $log = Join-Path $root "run/logs/umr-bbqa-$mob.gradle.log"
    $status = if (Select-String $log -Pattern 'BBQA_DONE' -Quiet) { 'DONE' } elseif (Select-String $log -Pattern 'BBQA_FAILED' -Quiet) { 'FAILED' } else { 'NO_RESULT' }
    $errors = @(Select-String $log -Pattern 'GeckoLibException|Unable to find animation|missing texture|BBQA_FAILED').Count
    $names = @('idle_front', 'idle_side', 'idle_back', 'walk_a') + ($actions.Split(',') | ForEach-Object { "$($_.Trim())_a" }) + @('death_mid', 'death_end')
    python (Join-Path $root 'tools/visual_qa/bbqa_sheet.py') $mob ($names -join ',')
    Write-Output "QA $mob status=$status geckolib_errors=$errors sheet=Modelle/Blockbench/$mob/qa/client_qa.png"
}
