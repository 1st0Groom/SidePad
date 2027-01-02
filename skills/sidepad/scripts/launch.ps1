#Requires -Version 5.1
[CmdletBinding()]
param(
    
    [switch]$PrepareOnly
)
$ErrorActionPreference='Stop'
if ($env:OS -ne 'Windows_NT' -or ![Environment]::Is64BitOperatingSystem) { throw 'SidePad requires 64-bit Windows.' }
$zipHash='10c9acbf4e6bcff42a89ee136d09d7913f2652d8036f094e7df0a46fbe3b4ce7'
$exeHash='a8921897cb9676dcd69ea51af0e8152887894611e964dc49763aab60b00f557c'
$uri='https://github.com/1st0Groom/SidePad/releases/download/v0.2.1/SidePad-0.2.1-Windows-x64.zip'
$base=Join-Path $env:LOCALAPPDATA 'SidePad\releases'
$target=Join-Path $base '0.2.1'
$exe=Join-Path $target 'SidePad.exe'
function Test-SidePadHash([string]$File,[string]$Expected) {
    return ((Test-Path -LiteralPath $File -PathType Leaf) -and ((Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash -eq $Expected))
}
function Test-SidePadReady {
    try {
        $reply = Invoke-RestMethod -Uri 'http://127.0.0.1:18792/health' -Headers @{'X-SidePad'='1'} -TimeoutSec 2
        return ($reply.app -eq 'SidePad' -and $reply.ready -eq $true)
    } catch { return $false }
}
if (!$PrepareOnly -and (Test-SidePadReady)) { Write-Output "SidePad ready http://127.0.0.1:18792/"; return }
if (!(Test-Path -LiteralPath $target)) {
    [IO.Directory]::CreateDirectory($base) | Out-Null
    $work=Join-Path $base ([Guid]::NewGuid().ToString('N'))
    [IO.Directory]::CreateDirectory($work) | Out-Null
    $ProgressPreference="SilentlyContinue"
    $zip=Join-Path $work 'SidePad.zip'
    Invoke-WebRequest -Uri $uri -OutFile $zip -UseBasicParsing -TimeoutSec 180
    if (!(Test-SidePadHash $zip $zipHash)) { throw 'Release SHA-256 mismatch. Nothing was executed.' }
    Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $work 'unpack')
    $app=Join-Path $work 'unpack\SidePad'
    if (!(Test-SidePadHash (Join-Path $app 'SidePad.exe') $exeHash)) { throw 'Executable SHA-256 mismatch.' }

    [IO.Directory]::Move($app,$target)
    [IO.File]::Delete($zip)
    [IO.Directory]::Delete((Join-Path $work 'unpack'))
    [IO.Directory]::Delete($work)
}
if (!(Test-SidePadHash $exe $exeHash)) { throw 'Existing executable differs from the release. No changes made.' }
if ($PrepareOnly) { Write-Output "SidePad download verified"; return }
if (!(Test-SidePadReady)) {
    if (Get-NetTCPConnection -LocalPort 18792,7000 -State Listen -ErrorAction SilentlyContinue) {
        throw 'Port 18792 or 7000 is in use. Check for another receiver.'
    }
    $process = Start-Process -FilePath $exe -WorkingDirectory $target -WindowStyle Hidden -PassThru
    for ($i=0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 400
        if (Test-SidePadReady) { break }
        if ($process.HasExited -and $process.ExitCode -ne 0) { break }
    }
    if (!(Test-SidePadReady)) { throw 'SidePad did not start. Check the LAN, Windows prompts and ports.' }
}
Write-Output 'SidePad ready http://127.0.0.1:18792/'
