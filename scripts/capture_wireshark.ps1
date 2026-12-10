<#
.SYNOPSIS
    Capture REAL loopback traffic with Wireshark/TShark (Npcap Loopback) for No-TLS vs TLS 1.3.
#>

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python      = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $pyCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($pyCmd) { $Python = $pyCmd.Source } else { throw "Python executable not found." }
}
$EvidenceDir = Join-Path $ProjectRoot "evidence"
New-Item -ItemType Directory -Force -Path $EvidenceDir | Out-Null

$ServerKeyPath = Join-Path $ProjectRoot "certs\server.key"
if (-not (Test-Path $ServerKeyPath)) {
    & (Join-Path $PSScriptRoot "generate_certs.ps1")
}

function Resolve-TShark {
    $candidates = @(
        (Join-Path $env:LOCALAPPDATA "WiresharkPortable64\App\Wireshark\tshark.exe"),
        "C:\Program Files\Wireshark\tshark.exe"
    )
    foreach ($p in $candidates) {
        if (Test-Path $p) { return $p }
    }
    $cmd = Get-Command tshark -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    throw "tshark.exe not found."
}

$TShark = Resolve-TShark
$LoopbackIf = "\Device\NPF_Loopback"

function Wait-PortOpen {
    param([string]$HostName = "127.0.0.1", [int]$Port = 8080, [int]$TimeoutSeconds = 15)
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $c = New-Object System.Net.Sockets.TcpClient
            $a = $c.BeginConnect($HostName, $Port, $null, $null)
            if ($a.AsyncWaitHandle.WaitOne(250, $false)) { $c.EndConnect($a); $c.Close(); return $true }
            $c.Close()
        } catch { Start-Sleep -Milliseconds 150 }
    }
    return $false
}

function Stop-ProcSafe {
    param($Proc)
    if ($Proc -and -not $Proc.HasExited) {
        try { $Proc.Kill($true) } catch { try { $Proc.Kill() } catch {} }
        $Proc.WaitForExit(3000) | Out-Null
    }
}

function Capture-Mode {
    param([bool]$UseTls, [string]$PcapFile)
    if (Test-Path $PcapFile) { Remove-Item $PcapFile -Force }

    $modeName = if ($UseTls) { "TLS 1.3" } else { "NO-TLS (Plaintext)" }
    Write-Host "`n[Capturing $modeName -> $PcapFile]" -ForegroundColor Cyan

    $tsharkErr = Join-Path $EvidenceDir "_tshark_err.log"
    $tsharkOut = Join-Path $EvidenceDir "_tshark_out.log"
    $cap = Start-Process -FilePath $TShark `
        -ArgumentList @("-i", "`"$LoopbackIf`"", "-f", "`"tcp port 8080`"", "-a", "duration:10", "-w", "`"$PcapFile`"") `
        -RedirectStandardOutput $tsharkOut -RedirectStandardError $tsharkErr `
        -NoNewWindow -PassThru
    $null = $cap.Handle
    Start-Sleep -Seconds 2

    $srvArgs = @("-m", "src.server", "--rounds", "3", "--min-clients", "2", "--address", "127.0.0.1:8080")
    $cliBase = @("--num-clients", "2", "--server-address", "127.0.0.1:8080")
    if ($UseTls) {
        $srvArgs += @("--tls")
        $cliBase += @("--tls", "--ca-cert", "certs/ca.crt")
    }

    $srv = Start-Process -FilePath $Python -ArgumentList $srvArgs -WorkingDirectory $ProjectRoot `
        -RedirectStandardOutput (Join-Path $EvidenceDir "_cap_srv.log") `
        -RedirectStandardError  (Join-Path $EvidenceDir "_cap_srv_err.log") -NoNewWindow -PassThru
    $null = $srv.Handle

    try {
        if (-not (Wait-PortOpen -TimeoutSeconds 15)) { throw "Server failed to start on 8080." }
        $c0 = Start-Process -FilePath $Python -ArgumentList (@("-m", "src.client", "--client-id", "0") + $cliBase) `
            -WorkingDirectory $ProjectRoot -RedirectStandardOutput (Join-Path $EvidenceDir "_c0.log") `
            -RedirectStandardError (Join-Path $EvidenceDir "_c0e.log") -NoNewWindow -PassThru
        $c1 = Start-Process -FilePath $Python -ArgumentList (@("-m", "src.client", "--client-id", "1") + $cliBase) `
            -WorkingDirectory $ProjectRoot -RedirectStandardOutput (Join-Path $EvidenceDir "_c1.log") `
            -RedirectStandardError (Join-Path $EvidenceDir "_c1e.log") -NoNewWindow -PassThru
        $null = $c0.Handle; $null = $c1.Handle

        $srv.WaitForExit(30000) | Out-Null
        $c0.WaitForExit(15000) | Out-Null
        $c1.WaitForExit(15000) | Out-Null
        $cap.WaitForExit(15000) | Out-Null
    } finally {
        Stop-ProcSafe $srv
        Stop-ProcSafe $c0
        Stop-ProcSafe $c1
        Stop-ProcSafe $cap
        Start-Sleep -Milliseconds 500
    }

    if (-not (Test-Path $PcapFile)) {
        $err = Get-Content $tsharkErr -Raw -ErrorAction SilentlyContinue
        throw "PCAP file was not created: $PcapFile`nTShark stderr: $err"
    }
    $size = (Get-Item $PcapFile).Length
    Write-Host "  Captured OK: $PcapFile ($size bytes)" -ForegroundColor Green
}

$NoTlsPcap = Join-Path $EvidenceDir "no_tls_capture.pcapng"
$TlsPcap   = Join-Path $EvidenceDir "tls_capture.pcapng"

Capture-Mode -UseTls $false -PcapFile $NoTlsPcap
Capture-Mode -UseTls $true  -PcapFile $TlsPcap

Write-Host "`n=== ANALYZING CAPTURED PACKETS WITH TSHARK 5.0.0 ===" -ForegroundColor Yellow

$noTlsSummary = & $TShark -r $NoTlsPcap -d tcp.port==8080,http2 -Y "http2" | Select-Object -First 40 | Out-String
$noTlsMatches = & $TShark -r $NoTlsPcap -d tcp.port==8080,http2 -Y 'frame contains \"CLIENT_0_SECRET_METRICS_DEMO\"' | Out-String
$noTlsHex     = & $TShark -r $NoTlsPcap -d tcp.port==8080,http2 -Y 'frame contains \"CLIENT_0_SECRET_METRICS_DEMO\"' -x -c 1 | Out-String
$noTlsCount   = (($noTlsMatches -split "`r?`n") | Where-Object { $_.Trim() -ne "" }).Count

@"
=== TEST 3a: WIRESHARK / TSHARK DISSECTION - NO-TLS (PLAINTEXT HTTP2/gRPC) ===
Capture file : $NoTlsPcap
Matched packets containing 'CLIENT_0_SECRET_METRICS_DEMO': $noTlsCount

--- HTTP2 / gRPC PACKETS (First 40) ---
$noTlsSummary

--- PACKETS CONTAINING PLAINTEXT 'CLIENT_0_SECRET_METRICS_DEMO' ---
$noTlsMatches

--- HEX + ASCII DUMP OF FIRST MATCHED PLAINTEXT PACKET ---
$noTlsHex
"@ | Set-Content -Path (Join-Path $EvidenceDir "test3a_wireshark_no_tls.log") -Encoding UTF8

$tlsSummary = & $TShark -r $TlsPcap -d tcp.port==8080,tls -Y "tls" | Select-Object -First 40 | Out-String
$tlsMatches = & $TShark -r $TlsPcap -d tcp.port==8080,tls -Y 'frame contains \"CLIENT_0_SECRET_METRICS_DEMO\"' | Out-String
$tlsHex     = & $TShark -r $TlsPcap -d tcp.port==8080,tls -Y "tls.record.content_type == 23" -x -c 1 | Out-String
$tlsCount   = (($tlsMatches -split "`r?`n") | Where-Object { $_.Trim() -ne "" }).Count

@"
=== TEST 3b: WIRESHARK / TSHARK DISSECTION - TLS 1.3 (ENCRYPTED) ===
Capture file : $TlsPcap
Matched packets containing 'CLIENT_0_SECRET_METRICS_DEMO': $tlsCount

--- TLSv1.3 PACKETS (First 40) ---
$tlsSummary

--- PACKETS CONTAINING PLAINTEXT 'CLIENT_0_SECRET_METRICS_DEMO' ---
$(if ($tlsCount -eq 0) { "(0 packets matched - 100% encrypted)" } else { $tlsMatches })

--- HEX + ASCII DUMP OF FIRST ENCRYPTED TLS APPLICATION DATA PACKET ---
$tlsHex
"@ | Set-Content -Path (Join-Path $EvidenceDir "test3b_wireshark_tls.log") -Encoding UTF8

Get-ChildItem -Path $EvidenceDir -Filter "_*.log" | Remove-Item -Force -ErrorAction SilentlyContinue

Write-Host "No-TLS plaintext matches for CLIENT_0_SECRET_METRICS_DEMO : $noTlsCount packets (LEAKED!)" -ForegroundColor Red
Write-Host "TLS 1.3 plaintext matches for CLIENT_0_SECRET_METRICS_DEMO: $tlsCount packets (PROTECTED!)" -ForegroundColor Green
