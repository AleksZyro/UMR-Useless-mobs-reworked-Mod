param(
    [string] $JavaHome = 'C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot',
    [string] $AsmJar = 'C:/Users/Andrin/.gradle/caches/modules-2/files-2.1/org.ow2.asm/asm/9.6/aa205cf0a06dbd8e04ece91c0b37c3f5d567546a/asm-9.6.jar'
)
$ErrorActionPreference = 'Stop'
$agentOutput = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../../build/hidden-window-agent'))
New-Item -ItemType Directory -Path $agentOutput -Force | Out-Null
$agentClasses = Join-Path $agentOutput 'classes'
$agentTests = Join-Path $agentOutput 'tests'
New-Item -ItemType Directory -Path $agentClasses,$agentTests -Force | Out-Null
& (Join-Path $JavaHome 'bin/javac.exe') -cp $AsmJar -d $agentClasses (Join-Path $PSScriptRoot 'src/umr/qa/HiddenWindowAgent.java')
if ($LASTEXITCODE -ne 0) { throw 'Agent compilation failed' }
Copy-Item -LiteralPath $AsmJar -Destination (Join-Path $agentOutput 'asm-9.6.jar')
& (Join-Path $JavaHome 'bin/jar.exe') --create --file (Join-Path $agentOutput 'hidden-window-agent.jar') --manifest (Join-Path $PSScriptRoot 'MANIFEST.MF') -C $agentClasses .
if ($LASTEXITCODE -ne 0) { throw 'Agent packaging failed' }
& (Join-Path $JavaHome 'bin/javac.exe') -cp "$agentClasses;$AsmJar" -d $agentTests (Join-Path $PSScriptRoot 'test/org/lwjgl/glfw/GLFW.java') (Join-Path $PSScriptRoot 'test/HiddenWindowGuardProbe.java')
if ($LASTEXITCODE -ne 0) { throw 'Contract probe compilation failed' }
& (Join-Path $JavaHome 'bin/java.exe') -cp "$agentTests;$agentClasses;$AsmJar" HiddenWindowGuardProbe (Join-Path $agentTests 'org/lwjgl/glfw/GLFW.class')
if ($LASTEXITCODE -ne 0) { throw 'Hidden-window contract failed; do not launch a client' }
Write-Output "QA_AGENT_BUILT $agentOutput"
