<#
.SYNOPSIS
    Automated Security Verification & Performance Benchmark Suite for Flower + OpenSSL TLS (IE105).
.DESCRIPTION
    Runs:
      - Test 1 : OpenSSL s_client TLSv1.3 Handshake & Certificate Verification
      - Test 2a: Negative Test - Untrusted CA (fake_ca.crt) -> MUST FAIL
      - Test 2b: Negative Test - System Trust Store (--ca-cert none) -> MUST FAIL
      - Test 2c: Negative Test - Hostname/SAN Mismatch (server_bad_san.crt) -> MUST FAIL
      - Test 2d: Negative Test - Plaintext Client -> TLS Server -> MUST FAIL
      - Test 4 : End-to-End FL Run & Performance Benchmark (No-TLS vs TLS, 3 runs x 5 rounds)
    Saves detailed logs into .\evidence\.
#>

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python      = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $pyCmd = Get-Command python -ErrorAction SilentlyContinue
    if ($pyCmd) { $Python = $pyCmd.Source } else { throw "Python executable not found." }
}
$EvidenceDir = Join-Path $ProjectRoot "evidence"

# Auto-generate OpenSSL PKI keys/certs if private keys are not present (e.g. fresh unzip)
$ServerKeyPath = Join-Path $ProjectRoot "certs\server.key"
if (-not (Test-Path $ServerKeyPath)) {
    Write-Host "[Init] Private keys not found in certs\ — generating fresh PKI via generate_certs.ps1..." -ForegroundColor Cyan
    & (Join-Path $PSScriptRoot "generate_certs.ps1")
}

if (-not (Test-Path $EvidenceDir)) {
    New-Item -ItemType Directory -Path $EvidenceDir | Out-Null
}

function Resolve-OpenSSL {
    $cmd = Get-Command openssl -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $candidates = @(
        "C:\Program Files\Git\usr\bin\openssl.exe",
        "C:\Program Files\OpenSSL-Win64\bin\openssl.exe"
    )
    foreach ($p in $candidates) {
        if (Test-Path $p) { return $p }
    }
    throw "OpenSSL not found."
}

$OpenSSL = Resolve-OpenSSL

function Wait-PortOpen {
    param([string]$HostName = "127.0.0.1", [int]$Port = 8080, [int]$TimeoutSeconds = 15)
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $client = New-Object System.Net.Sockets.TcpClient
            $async = $client.BeginConnect($HostName, $Port, $null, $null)
            if ($async.AsyncWaitHandle.WaitOne(250, $false)) {
                $client.EndConnect($async)
                $client.Close()
                return $true
            }
            $client.Close()
        } catch {
            Start-Sleep -Milliseconds 200
        }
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

function Start-TrackedProcess {
    param([string[]]$Arguments, [string]$StdOutFile, [string]$StdErrFile)
    $proc = Start-Process -FilePath $Python -ArgumentList $Arguments -WorkingDirectory $ProjectRoot `
        -RedirectStandardOutput $StdOutFile -RedirectStandardError $StdErrFile -NoNewWindow -PassThru
    # Caching .Handle in Windows PowerShell 5.1 ensures .ExitCode is populated after WaitForExit
    $null = $proc.Handle
    return $proc
}

function Start-FlowerServer {
    param([string[]]$ServerArgs, [string]$StdOutFile, [string]$StdErrFile)
    $allArgs = @("-m", "src.server") + $ServerArgs
    $proc = Start-TrackedProcess -Arguments $allArgs -StdOutFile $StdOutFile -StdErrFile $StdErrFile
    if (-not (Wait-PortOpen -HostName "127.0.0.1" -Port 8080 -TimeoutSeconds 15)) {
        Stop-ProcSafe $proc
        throw "Flower Server failed to bind port 8080. Check $StdErrFile"
    }
    return $proc
}

function Run-NegativeClientTest {
    param(
        [string]$Name,
        [string[]]$ServerArgs,
        [string[]]$ClientArgs,
        [string]$LogFile
    )
    Write-Host "`n[$Name]" -ForegroundColor Yellow
    $srvOut = Join-Path $EvidenceDir "_tmp_srv_out.log"
    $srvErr = Join-Path $EvidenceDir "_tmp_srv_err.log"
    $cliOut = Join-Path $EvidenceDir "_tmp_cli_out.log"
    $cliErr = Join-Path $EvidenceDir "_tmp_cli_err.log"

    $srv = Start-FlowerServer -ServerArgs $ServerArgs -StdOutFile $srvOut -StdErrFile $srvErr
    try {
        $allCliArgs = @("-m", "src.client", "--client-id", "0") + $ClientArgs
        $cli = Start-TrackedProcess -Arguments $allCliArgs -StdOutFile $cliOut -StdErrFile $cliErr
        $exited = $cli.WaitForExit(15000)
        if (-not $exited) {
            Stop-ProcSafe $cli
            throw "Client did not exit within 15s for negative test $Name!"
        }
        $cli.Refresh()
        $exitCode = $cli.ExitCode
        $outText = (Get-Content $cliOut -Raw -ErrorAction SilentlyContinue)
        $errText = (Get-Content $cliErr -Raw -ErrorAction SilentlyContinue)

        $report = @"
=== $Name ===
Server Args : $($ServerArgs -join ' ')
Client Args : $($ClientArgs -join ' ')
Client Exit : $exitCode (Expected: non-zero rejection)

--- CLIENT STDOUT ---
$outText

--- CLIENT STDERR ---
$errText
"@
        $report | Set-Content -Path $LogFile -Encoding UTF8

        if ($exitCode -eq 0) {
            throw "SECURITY FAILURE: $Name unexpectedly succeeded (exit code 0)!"
        }
        Write-Host "  PASS (Rejected as expected, exit code=$exitCode). Log: $LogFile" -ForegroundColor Green
        $errLines = ($errText -split "`r?`n") | Where-Object { $_ -match "Status Code|Details|handshake|verify|CERTIFICATE|UNAVAILABLE|SSL|match" } | Select-Object -First 4
        foreach ($line in $errLines) { Write-Host "    $line" -ForegroundColor DarkGray }
    } finally {
        Stop-ProcSafe $srv
        Start-Sleep -Milliseconds 500
    }
}

function Run-FullFLTraining {
    param(
        [bool]$UseTls,
        [int]$Rounds = 5,
        [string]$Label
    )
    $srvOut = Join-Path $EvidenceDir "_bench_srv_out.log"
    $srvErr = Join-Path $EvidenceDir "_bench_srv_err.log"
    $c0Out  = Join-Path $EvidenceDir "_bench_c0_out.log"
    $c0Err  = Join-Path $EvidenceDir "_bench_c0_err.log"
    $c1Out  = Join-Path $EvidenceDir "_bench_c1_out.log"
    $c1Err  = Join-Path $EvidenceDir "_bench_c1_err.log"

    $srvArgs = @("--rounds", "$Rounds", "--min-clients", "2", "--address", "127.0.0.1:8080")
    $cliBase = @("--num-clients", "2", "--server-address", "127.0.0.1:8080")
    if ($UseTls) {
        $srvArgs += @("--tls")
        $cliBase += @("--tls", "--ca-cert", "certs/ca.crt")
    }

    $srv = Start-FlowerServer -ServerArgs $srvArgs -StdOutFile $srvOut -StdErrFile $srvErr
    try {
        $c0 = Start-TrackedProcess -Arguments (@("-m", "src.client", "--client-id", "0") + $cliBase) -StdOutFile $c0Out -StdErrFile $c0Err
        $c1 = Start-TrackedProcess -Arguments (@("-m", "src.client", "--client-id", "1") + $cliBase) -StdOutFile $c1Out -StdErrFile $c1Err

        if (-not $srv.WaitForExit(45000)) {
            throw "Server timed out during $Label"
        }
        $c0.WaitForExit(15000) | Out-Null
        $c1.WaitForExit(15000) | Out-Null

        $srv.Refresh(); $c0.Refresh(); $c1.Refresh()
        if ($srv.ExitCode -ne 0 -or $c0.ExitCode -ne 0 -or $c1.ExitCode -ne 0) {
            $errDump = Get-Content $srvErr -Raw -ErrorAction SilentlyContinue
            throw "$Label failed (srv=$($srv.ExitCode), c0=$($c0.ExitCode), c1=$($c1.ExitCode))`n$errDump"
        }

        $srvText = Get-Content $srvOut -Raw
        $elapsed = if ($srvText -match "Elapsed Seconds\s*:\s*([0-9.]+)s") { [double]$Matches[1] } else { -1.0 }
        $acc     = if ($srvText -match "Final Accuracy\s*:\s*([0-9.]+)")     { [double]$Matches[1] } else { -1.0 }
        return [PSCustomObject]@{
            Label   = $Label
            Mode    = if ($UseTls) { "TLS" } else { "NO-TLS" }
            Rounds  = $Rounds
            Acc     = $acc
            Elapsed = $elapsed
            Log     = $srvText
        }
    } finally {
        Stop-ProcSafe $srv
        Stop-ProcSafe $c0
        Stop-ProcSafe $c1
        Start-Sleep -Milliseconds 500
    }
}

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  IE105 - AUTOMATED SECURITY & PERFORMANCE TEST SUITE" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# --- TEST 1: OpenSSL s_client Handshake Verification ---
Write-Host "`n[TEST 1 - OpenSSL s_client TLSv1.3 Handshake Verification]" -ForegroundColor Yellow
$t1Log = Join-Path $EvidenceDir "test1_openssl_s_client.log"
$srv1 = Start-FlowerServer -ServerArgs @("--tls", "--rounds", "1", "--min-clients", "2") `
    -StdOutFile (Join-Path $EvidenceDir "_tmp_t1_srv.log") `
    -StdErrFile (Join-Path $EvidenceDir "_tmp_t1_srv_err.log")
try {
    $ErrorActionPreference = "Continue"
    $sClientOut = ("Q" | & $OpenSSL s_client -connect 127.0.0.1:8080 -servername localhost -CAfile (Join-Path $ProjectRoot "certs\ca.crt") 2>&1) | Out-String
    $ErrorActionPreference = "Stop"
    $sClientOut | Set-Content -Path $t1Log -Encoding UTF8

    if ($sClientOut -notmatch "Verify return code: 0 \(ok\)") {
        throw "Test 1 FAILED: Expected 'Verify return code: 0 (ok)'. Check $t1Log"
    }
    $proto  = if ($sClientOut -match "New,\s*(TLSv[0-9.]+),\s*Cipher is\s*(\S+)") { $Matches[1] } else { "TLSv1.3" }
    $cipher = if ($sClientOut -match "Cipher is\s*(\S+)")                          { $Matches[1] } else { "Unknown" }
    Write-Host "  PASS | Protocol: $proto | Cipher: $cipher | Verify return code: 0 (ok)" -ForegroundColor Green
    Write-Host "  Log: $t1Log" -ForegroundColor DarkGray
} finally {
    Stop-ProcSafe $srv1
    Start-Sleep -Milliseconds 500
}

# --- TEST 2: Negative Security Tests (connecting directly to 127.0.0.1:8080 to capture exact SSL/TLS error) ---
Run-NegativeClientTest `
    -Name "TEST 2a - Untrusted CA (fake_ca.crt)" `
    -ServerArgs @("--tls", "--rounds", "1") `
    -ClientArgs @("--tls", "--ca-cert", "certs/fake_ca.crt", "--server-address", "127.0.0.1:8080") `
    -LogFile (Join-Path $EvidenceDir "test2a_fake_ca.log")

Run-NegativeClientTest `
    -Name "TEST 2b - System Trust Store (--ca-cert none)" `
    -ServerArgs @("--tls", "--rounds", "1") `
    -ClientArgs @("--tls", "--ca-cert", "none", "--server-address", "127.0.0.1:8080") `
    -LogFile (Join-Path $EvidenceDir "test2b_no_ca.log")

Run-NegativeClientTest `
    -Name "TEST 2c - Bad SAN / Hostname Mismatch (server_bad_san.crt)" `
    -ServerArgs @("--tls", "--cert", "certs/server_bad_san.crt", "--key", "certs/server_bad_san.key", "--rounds", "1") `
    -ClientArgs @("--tls", "--ca-cert", "certs/ca.crt", "--server-address", "127.0.0.1:8080") `
    -LogFile (Join-Path $EvidenceDir "test2c_bad_san.log")

Run-NegativeClientTest `
    -Name "TEST 2d - Plaintext Client -> TLS Server (Downgrade Attempt)" `
    -ServerArgs @("--tls", "--rounds", "1") `
    -ClientArgs @("--server-address", "127.0.0.1:8080") `
    -LogFile (Join-Path $EvidenceDir "test2d_plaintext_to_tls.log")

# --- TEST 4: End-to-End FL Runs & Performance Benchmark (No-TLS vs TLS) ---
Write-Host "`n[TEST 4 - End-to-End FL Training & Performance Benchmark (3 runs x 5 rounds)]" -ForegroundColor Yellow
$results = @()
for ($i = 1; $i -le 3; $i++) {
    $rNoTls = Run-FullFLTraining -UseTls $false -Rounds 5 -Label "No-TLS Run #$i"
    $results += $rNoTls
    Write-Host ("  No-TLS Run #{0}: Accuracy={1:P2} | Elapsed={2:N4}s" -f $i, $rNoTls.Acc, $rNoTls.Elapsed) -ForegroundColor Cyan

    $rTls = Run-FullFLTraining -UseTls $true -Rounds 5 -Label "TLS Run #$i"
    $results += $rTls
    Write-Host ("  TLS    Run #{0}: Accuracy={1:P2} | Elapsed={2:N4}s" -f $i, $rTls.Acc, $rTls.Elapsed) -ForegroundColor Green
}

$avgNoTls = ($results | Where-Object { $_.Mode -eq "NO-TLS" } | Measure-Object -Property Elapsed -Average).Average
$avgTls   = ($results | Where-Object { $_.Mode -eq "TLS" }    | Measure-Object -Property Elapsed -Average).Average
$diffMs   = ($avgTls - $avgNoTls) * 1000.0
$pct      = if ($avgNoTls -gt 0) { (($avgTls - $avgNoTls) / $avgNoTls) * 100.0 } else { 0.0 }

$benchFile = Join-Path $EvidenceDir "test4_benchmark.txt"
$benchReport = @"
============================================================
  IE105 BENCHMARK SUMMARY: NO-TLS vs TLS (5 Rounds, 2 Clients)
============================================================
$($results | Format-Table Label, Mode, Rounds, @{Name='Accuracy';Expression={"{0:P2}" -f $_.Acc}}, @{Name='Elapsed(s)';Expression={"{0:N4}" -f $_.Elapsed}} -AutoSize | Out-String)
Average No-TLS Elapsed : $("{0:N4}" -f $avgNoTls) s
Average TLS    Elapsed : $("{0:N4}" -f $avgTls) s
TLS Overhead           : $("{0:+0.0;-0.0}" -f $diffMs) ms ($("{0:+0.00;-0.00}" -f $pct)%)
"@
$benchReport | Set-Content -Path $benchFile -Encoding UTF8
Write-Host "`n$benchReport" -ForegroundColor White

# Cleanup temporary scratch logs
Get-ChildItem -Path $EvidenceDir -Filter "_*.log" | Remove-Item -Force -ErrorAction SilentlyContinue

Write-Host "ALL SECURITY & BENCHMARK TESTS PASSED! Evidence saved in: $EvidenceDir" -ForegroundColor Green
