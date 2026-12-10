#!/usr/bin/env bash
# Generate PKI certificates (Root CA, Server Cert with SAN/EKU, Fake CA, Bad-SAN Cert) using OpenSSL.
# Compatible with Linux, macOS, and Windows Git Bash (MSYS_NO_PATHCONV=1).

set -euo pipefail

export MSYS_NO_PATHCONV=1

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
CERTS_DIR="$PROJECT_ROOT/certs"

mkdir -p "$CERTS_DIR"

echo "============================================================"
echo "  IE105 - OpenSSL PKI Certificate Generation for Flower TLS"
echo "============================================================"
openssl version
echo ""

rm -f "$CERTS_DIR"/*.key "$CERTS_DIR"/*.crt "$CERTS_DIR"/*.csr "$CERTS_DIR"/*.srl

echo "[1/5] Generating Root CA key (RSA 4096) and self-signed certificate..."
openssl genrsa -out "$CERTS_DIR/ca.key" 4096
openssl req -x509 -new -nodes \
  -key "$CERTS_DIR/ca.key" \
  -sha256 -days 3650 \
  -config "$CERTS_DIR/ca.cnf" -extensions v3_ca \
  -out "$CERTS_DIR/ca.crt"

echo "[2/5] Generating Flower Server key (RSA 2048) and CSR..."
openssl genrsa -out "$CERTS_DIR/server.key" 2048
openssl req -new \
  -key "$CERTS_DIR/server.key" \
  -out "$CERTS_DIR/server.csr" \
  -subj "/C=VN/ST=HCM/L=ThuDuc/O=UIT-IE105/OU=FlowerServer/CN=localhost"

echo "[3/5] Signing Server CSR with Root CA (SAN: localhost, 127.0.0.1)..."
openssl x509 -req \
  -in "$CERTS_DIR/server.csr" \
  -CA "$CERTS_DIR/ca.crt" -CAkey "$CERTS_DIR/ca.key" -CAcreateserial \
  -out "$CERTS_DIR/server.crt" \
  -days 365 -sha256 \
  -extfile "$CERTS_DIR/server.ext"

echo "[4/5] Generating Fake Root CA (for negative test 2a)..."
openssl genrsa -out "$CERTS_DIR/fake_ca.key" 2048
openssl req -x509 -new -nodes \
  -key "$CERTS_DIR/fake_ca.key" \
  -sha256 -days 365 \
  -subj "/C=VN/ST=HCM/L=ThuDuc/O=AttackerOrg/CN=Fake-Root-CA" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,keyCertSign,cRLSign" \
  -out "$CERTS_DIR/fake_ca.crt"

echo "[5/5] Generating Bad-SAN Server cert signed by real CA (for negative test 2c)..."
openssl genrsa -out "$CERTS_DIR/server_bad_san.key" 2048
openssl req -new \
  -key "$CERTS_DIR/server_bad_san.key" \
  -out "$CERTS_DIR/server_bad_san.csr" \
  -subj "/C=VN/ST=HCM/L=ThuDuc/O=UIT-IE105/OU=FlowerServer/CN=wrong-domain.local"
openssl x509 -req \
  -in "$CERTS_DIR/server_bad_san.csr" \
  -CA "$CERTS_DIR/ca.crt" -CAkey "$CERTS_DIR/ca.key" -CAcreateserial \
  -out "$CERTS_DIR/server_bad_san.crt" \
  -days 365 -sha256 \
  -extfile "$CERTS_DIR/server_bad_san.ext"

echo ""
echo "=== PKI VERIFICATION ==="
openssl x509 -in "$CERTS_DIR/server.crt" -noout -subject -issuer -dates -ext basicConstraints,keyUsage,extendedKeyUsage,subjectAltName
openssl verify -CAfile "$CERTS_DIR/ca.crt" "$CERTS_DIR/server.crt"

CERT_PUB="$(openssl x509 -in "$CERTS_DIR/server.crt" -pubkey -noout | openssl dgst -sha256)"
KEY_PUB="$(openssl pkey -in "$CERTS_DIR/server.key" -pubout | openssl dgst -sha256)"
echo "server.crt pubkey SHA256: $CERT_PUB"
echo "server.key pubkey SHA256: $KEY_PUB"
if [ "$CERT_PUB" != "$KEY_PUB" ]; then
  echo "ERROR: Public key mismatch!" >&2
  exit 1
fi
echo "MATCH OK"

echo "Negative check (Fake CA -> Server Cert, expected failure):"
if openssl verify -CAfile "$CERTS_DIR/fake_ca.crt" "$CERTS_DIR/server.crt"; then
  echo "ERROR: Fake CA unexpectedly verified server.crt!" >&2
  exit 1
else
  echo "EXPECTED FAILURE OK"
fi

openssl verify -CAfile "$CERTS_DIR/ca.crt" "$CERTS_DIR/server_bad_san.crt"
echo "All certificates generated and verified successfully in: $CERTS_DIR"
