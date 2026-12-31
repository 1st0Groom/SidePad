$ErrorActionPreference = 'Stop'
$configFile = Join-Path $PSScriptRoot 'receiver.json'
$config = Get-Content -LiteralPath $configFile -Raw -Encoding UTF8 | ConvertFrom-Json
$exe = $config.executable
if (!(Test-Path -LiteralPath $exe -PathType Leaf) -or [IO.Path]::GetFileName($exe) -ne 'SidePad.exe') {
    throw 'SidePad.exe was moved. Run Setup-Skill.cmd in the trusted release folder.'
}
if ((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ne $config.sha256) {
    throw 'SidePad.exe changed. Check the release before running Setup-Skill.cmd again.'
}
function Test-SidePadReady {
    try {
        $reply = Invoke-RestMethod -Uri 'http://127.0.0.1:18792/health' -Headers @{'X-SidePad'='1'} -TimeoutSec 2
        return ($reply.app -eq 'SidePad' -and $reply.ready -eq $true)
    } catch { return $false }
}
if (!(Test-SidePadReady)) {
    $listener = Get-NetTCPConnection -LocalPort 18792 -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        # Recognize the preceding desktop build without reading a frame or pairing code.
        $owner = Get-Process -Id $listener.OwningProcess -ErrorAction SilentlyContinue
        if ($owner.ProcessName -eq 'SidePad') {
            $page = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:18792/' -TimeoutSec 3
            if ($page.Content -match 'X-SidePad' -and $page.Content -match 'SidePad . AirPlay') {
                Write-Output 'SidePad already running http://127.0.0.1:18792/'
                return
            }
        }
        throw 'Port 18792 is already in use. Check the existing receiver.'
    }
    $process = Start-Process -FilePath $exe -WorkingDirectory ([IO.Path]::GetDirectoryName($exe)) -WindowStyle Hidden -PassThru
    for ($i=0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 350
        if (Test-SidePadReady) { break }
        if ($process.HasExited -and $process.ExitCode -ne 0) { break }
    }
    if (!(Test-SidePadReady)) { throw 'SidePad did not start. Check the LAN, firewall prompt and ports.' }
}
Write-Output 'SidePad ready http://127.0.0.1:18792/'

