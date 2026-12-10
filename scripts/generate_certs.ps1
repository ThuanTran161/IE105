<#
.SYNOPSIS
    Generate PKI certificates (Root CA, Server Cert with SAN/EKU, Fake CA, Bad-SAN Cert) using OpenSSL.
.DESCRIPTION
    IE105 Project: Secure Communication in Flower (Federated Learning) with OpenSSL TLS.
#>

$ErrorActionPreference = "Stop"

# Resolve project root (parent of scripts/)
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$CertsDir = Join-Path $ProjectRoot "certs"

if (-not (Test-Path $CertsDir)) {
    New-Item -ItemType Directory -Path $CertsDir | Out-Null
}

# Locate openssl executable
function Resolve-OpenSSL {
    $cmd = Get-Command openssl -ErrorAction SilentlyContinue
    if ($cmd) {
        return $cmd.Source
    }
    $candidates = @(
        "C:\Program Files\Git\usr\bin\openssl.exe",
        "C:\Program Files\OpenSSL-Win64\bin\openssl.exe",
        "C:\Program Files (x86)\OpenSSL-Win32\bin\openssl.exe"
    )
    foreach ($p in $candidates) {
        if (Test-Path $p) {
            return $p
        }
    }
    throw "OpenSSL not found. Please install Git for Windows or OpenSSL and add it to PATH."
}

function Invoke-OpenSSL {
    param([string[]]$Arguments)
    & $script:OpenSSL @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "OpenSSL failed (exit code $LASTEXITCODE): openssl $($Arguments -join ' ')"
    }
}

$OpenSSL = Resolve-OpenSSL
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  IE105 - OpenSSL PKI Certificate Generation for Flower TLS" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Using OpenSSL: $OpenSSL"
& $OpenSSL version
Write-Host ""

# Clean old generated keys/certs/serials while keeping .cnf and .ext files
Get-ChildItem -Path $CertsDir -Include *.key, *.crt, *.csr, *.srl -File | Remove-Item -Force

$CaCnf           = Join-Path $CertsDir "ca.cnf"
$CaKey           = Join-Path $CertsDir "ca.key"
$CaCrt           = Join-Path $CertsDir "ca.crt"

$ServerExt       = Join-Path $CertsDir "server.ext"
$ServerKey       = Join-Path $CertsDir "server.key"
$ServerCsr       = Join-Path $CertsDir "server.csr"
$ServerCrt       = Join-Path $CertsDir "server.crt"

$FakeCaKey       = Join-Path $CertsDir "fake_ca.key"
$FakeCaCrt       = Join-Path $CertsDir "fake_ca.crt"

$BadSanExt       = Join-Path $CertsDir "server_bad_san.ext"
$BadSanKey       = Join-Path $CertsDir "server_bad_san.key"
$BadSanCsr       = Join-Path $CertsDir "server_bad_san.csr"
$BadSanCrt       = Join-Path $CertsDir "server_bad_san.crt"

# 1. Root CA (RSA 4096, X.509v3 CA:TRUE, pathlen:0, SHA-256, 10 years)
Write-Host "[1/5] Generating Root CA key (RSA 4096) and self-signed certificate..." -ForegroundColor Yellow
Invoke-OpenSSL @("genrsa", "-out", $CaKey, "4096")
Invoke-OpenSSL @(
    "req", "-x509", "-new", "-nodes",
    "-key", $CaKey,
    "-sha256", "-days", "3650",
    "-config", $CaCnf, "-extensions", "v3_ca",
    "-out", $CaCrt
)

# 2. Flower Server key & CSR (RSA 2048)
Write-Host "[2/5] Generating Flower Server key (RSA 2048) and CSR..." -ForegroundColor Yellow
Invoke-OpenSSL @("genrsa", "-out", $ServerKey, "2048")
Invoke-OpenSSL @(
    "req", "-new",
    "-key", $ServerKey,
    "-out", $ServerCsr,
    "-subj", "/C=VN/ST=HCM/L=ThuDuc/O=UIT-IE105/OU=FlowerServer/CN=localhost"
)

# 3. Sign Server CSR with Root CA + X.509v3 extensions (SAN + EKU=serverAuth)
Write-Host "[3/5] Signing Server CSR with Root CA (SAN: localhost, 127.0.0.1)..." -ForegroundColor Yellow
Invoke-OpenSSL @(
    "x509", "-req",
    "-in", $ServerCsr,
    "-CA", $CaCrt, "-CAkey", $CaKey, "-CAcreateserial",
    "-out", $ServerCrt,
    "-days", "365", "-sha256",
    "-extfile", $ServerExt
)

# 4. Fake CA (for Test 2a: Untrusted CA / MITM rejection)
Write-Host "[4/5] Generating Fake Root CA (for negative test 2a)..." -ForegroundColor Yellow
Invoke-OpenSSL @("genrsa", "-out", $FakeCaKey, "2048")
Invoke-OpenSSL @(
    "req", "-x509", "-new", "-nodes",
    "-key", $FakeCaKey,
    "-sha256", "-days", "365",
    "-subj", "/C=VN/ST=HCM/L=ThuDuc/O=AttackerOrg/CN=Fake-Root-CA",
    "-addext", "basicConstraints=critical,CA:TRUE",
    "-addext", "keyUsage=critical,keyCertSign,cRLSign",
    "-out", $FakeCaCrt
)

# 5. Server cert with Wrong SAN signed by the REAL Root CA (for Test 2c: Hostname Mismatch)
Write-Host "[5/5] Generating Bad-SAN Server cert signed by real CA (for negative test 2c)..." -ForegroundColor Yellow
Invoke-OpenSSL @("genrsa", "-out", $BadSanKey, "2048")
Invoke-OpenSSL @(
    "req", "-new",
    "-key", $BadSanKey,
    "-out", $BadSanCsr,
    "-subj", "/C=VN/ST=HCM/L=ThuDuc/O=UIT-IE105/OU=FlowerServer/CN=wrong-domain.local"
)
Invoke-OpenSSL @(
    "x509", "-req",
    "-in", $BadSanCsr,
    "-CA", $CaCrt, "-CAkey", $CaKey, "-CAcreateserial",
    "-out", $BadSanCrt,
    "-days", "365", "-sha256",
    "-extfile", $BadSanExt
)

# Verification Suite
Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "  PKI VERIFICATION RESULTS" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green

Write-Host "`n--- (A) Server Certificate Key Fields & Extensions ---" -ForegroundColor Cyan
Invoke-OpenSSL @(
    "x509", "-in", $ServerCrt, "-noout",
    "-subject", "-issuer", "-dates",
    "-ext", "basicConstraints,keyUsage,extendedKeyUsage,subjectAltName"
)

Write-Host "`n--- (B) Certificate Chain Verification (Real CA -> Server Cert) ---" -ForegroundColor Cyan
Invoke-OpenSSL @("verify", "-CAfile", $CaCrt, $ServerCrt)

Write-Host "`n--- (C) Public Key Match Verification (server.crt vs server.key) ---" -ForegroundColor Cyan
$certPub = & $OpenSSL x509 -in $ServerCrt -pubkey -noout | & $OpenSSL dgst -sha256
$keyPub  = & $OpenSSL pkey -in $ServerKey -pubout        | & $OpenSSL dgst -sha256
Write-Host "server.crt pubkey SHA256: $certPub"
Write-Host "server.key pubkey SHA256: $keyPub"
if ($certPub -ne $keyPub) {
    throw "Public key mismatch between server.crt and server.key!"
}
Write-Host "MATCH OK: server.crt and server.key form a valid key pair." -ForegroundColor Green

Write-Host "`n--- (D) Negative Check (Fake CA -> Server Cert, expected to FAIL) ---" -ForegroundColor Cyan
$ErrorActionPreference = "Continue"
& $OpenSSL verify -CAfile $FakeCaCrt $ServerCrt
$fakeExit = $LASTEXITCODE
$ErrorActionPreference = "Stop"
if ($fakeExit -eq 0) {
    throw "Unexpectedly verified server.crt against fake_ca.crt!"
}
Write-Host "EXPECTED FAILURE OK: Fake CA cannot verify real Server certificate." -ForegroundColor Green

Write-Host "`n--- (E) Bad-SAN Certificate Chain Check (Real CA -> server_bad_san.crt) ---" -ForegroundColor Cyan
Invoke-OpenSSL @("verify", "-CAfile", $CaCrt, $BadSanCrt)
Invoke-OpenSSL @("x509", "-in", $BadSanCrt, "-noout", "-ext", "subjectAltName")

Write-Host "`nAll certificates generated and verified successfully in: $CertsDir" -ForegroundColor Green
