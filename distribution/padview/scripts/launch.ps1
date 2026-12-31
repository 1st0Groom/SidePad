$ErrorActionPreference = 'Stop'
$configFile = Join-Path $PSScriptRoot 'receiver.json'
$config = Get-Content -LiteralPath $configFile -Raw -Encoding UTF8 | ConvertFrom-Json
$exe = $config.executable
if (!(Test-Path -LiteralPath $exe -PathType Leaf) -or [IO.Path]::GetFileName($exe) -ne 'PadView.exe') {
    throw 'PadView.exe was moved. Run Setup-Skill.cmd in the trusted release folder.'
}
if ((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ne $config.sha256) {
    throw 'PadView.exe changed. Check the release before running Setup-Skill.cmd again.'
}
function Test-PadViewReady {
    try {
        $reply = Invoke-RestMethod -Uri 'http://127.0.0.1:18792/health' -Headers @{'X-PadView'='1'} -TimeoutSec 2
        return ($reply.app -eq 'PadView' -and $reply.ready -eq $true)
    } catch { return $false }
}
if (!(Test-PadViewReady)) {
    $listener = Get-NetTCPConnection -LocalPort 18792 -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        # Recognize the preceding desktop build without reading a frame or pairing code.
        $owner = Get-Process -Id $listener.OwningProcess -ErrorAction SilentlyContinue
        if ($owner.ProcessName -eq 'PadView') {
            $page = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:18792/' -TimeoutSec 3
            if ($page.Content -match 'X-PadView' -and $page.Content -match 'PadView . AirPlay') {
                Write-Output 'PadView already running http://127.0.0.1:18792/'
                return
            }
        }
        throw 'Port 18792 is already in use. Check the existing receiver.'
    }
    $process = Start-Process -FilePath $exe -WorkingDirectory ([IO.Path]::GetDirectoryName($exe)) -WindowStyle Hidden -PassThru
    for ($i=0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 350
        if (Test-PadViewReady) { break }
        if ($process.HasExited -and $process.ExitCode -ne 0) { break }
    }
    if (!(Test-PadViewReady)) { throw 'PadView did not start. Check the LAN, firewall prompt and ports.' }
}
Write-Output 'PadView ready http://127.0.0.1:18792/'

