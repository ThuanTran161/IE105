"""Flower Server supporting No-TLS (baseline) and OpenSSL TLS modes (IE105)."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

# Allow running both `python -m src.server` and `python src/server.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import flwr as fl
from flwr.common import Metrics, ndarrays_to_parameters

from src.model import create_model, get_model_parameters


def weighted_average(metrics: list[tuple[int, Metrics]]) -> Metrics:
    """Aggregate client evaluation accuracy weighted by number of examples."""
    accuracies = [num_examples * float(m["accuracy"]) for num_examples, m in metrics if "accuracy" in m]
    examples = [num_examples for num_examples, m in metrics if "accuracy" in m]
    if not examples:
        return {}
    agg_acc = sum(accuracies) / sum(examples)
    print(f"[Server] Aggregated Round Accuracy: {agg_acc:.4f} ({agg_acc * 100:.2f}%)")
    return {"accuracy": agg_acc}


def load_tls_certificates(
    ca_cert_path: Path,
    server_cert_path: Path,
    server_key_path: Path,
) -> tuple[bytes, bytes, bytes]:
    """Read PEM-encoded (CA cert, Server cert, Server private key) as bytes."""
    for label, path in (
        ("CA certificate", ca_cert_path),
        ("Server certificate", server_cert_path),
        ("Server private key", server_key_path),
    ):
        if not path.is_file():
            raise FileNotFoundError(f"{label} not found at: {path}")

    return (
        ca_cert_path.read_bytes(),
        server_cert_path.read_bytes(),
        server_key_path.read_bytes(),
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Flower Federated Learning Server with optional OpenSSL TLS."
    )
    parser.add_argument(
        "--address",
        type=str,
        default="127.0.0.1:8080",
        help="Server bind address (default: 127.0.0.1:8080)",
    )
    parser.add_argument(
        "--rounds",
        type=int,
        default=3,
        help="Number of federated learning rounds (default: 3)",
    )
    parser.add_argument(
        "--min-clients",
        type=int,
        default=2,
        help="Minimum number of clients required per round (default: 2)",
    )
    parser.add_argument(
        "--tls",
        action="store_true",
        help="Enable TLS encryption using OpenSSL certificates",
    )
    parser.add_argument(
        "--ca-cert",
        type=Path,
        default=PROJECT_ROOT / "certs" / "ca.crt",
        help="Path to Root CA certificate (default: certs/ca.crt)",
    )
    parser.add_argument(
        "--cert",
        type=Path,
        default=PROJECT_ROOT / "certs" / "server.crt",
        help="Path to Server certificate (default: certs/server.crt)",
    )
    parser.add_argument(
        "--key",
        type=Path,
        default=PROJECT_ROOT / "certs" / "server.key",
        help="Path to Server private key (default: certs/server.key)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    initial_model = create_model()
    initial_parameters = ndarrays_to_parameters(get_model_parameters(initial_model))

    strategy = fl.server.strategy.FedAvg(
        fraction_fit=1.0,
        fraction_evaluate=1.0,
        min_fit_clients=args.min_clients,
        min_evaluate_clients=args.min_clients,
        min_available_clients=args.min_clients,
        initial_parameters=initial_parameters,
        evaluate_metrics_aggregation_fn=weighted_average,
    )

    certificates: tuple[bytes, bytes, bytes] | None = None
    mode_label = "NO-TLS (PLAINTEXT / INSECURE)"
    if args.tls:
        certificates = load_tls_certificates(args.ca_cert, args.cert, args.key)
        mode_label = "TLS ENABLED (OpenSSL X.509v3)"

    print("=" * 64)
    print(f"  Flower FL Server | Mode: {mode_label}")
    print(f"  Address: {args.address} | Rounds: {args.rounds} | Min Clients: {args.min_clients}")
    if args.tls:
        print(f"  CA Cert    : {args.ca_cert}")
        print(f"  Server Cert: {args.cert}")
        print(f"  Server Key : {args.key}")
    print("=" * 64, flush=True)

    start_time = time.perf_counter()
    history = fl.server.start_server(
        server_address=args.address,
        config=fl.server.ServerConfig(num_rounds=args.rounds),
        strategy=strategy,
        certificates=certificates,
    )
    elapsed = time.perf_counter() - start_time

    acc_history = history.metrics_distributed.get("accuracy", [])
    final_acc = acc_history[-1][1] if acc_history else 0.0

    print("\n" + "=" * 64)
    print("  TRAINING SUMMARY")
    print(f"  Mode            : {'TLS' if args.tls else 'NO-TLS'}")
    print(f"  Rounds          : {args.rounds}")
    print(f"  Final Accuracy  : {final_acc:.4f} ({final_acc * 100:.2f}%)")
    print(f"  Elapsed Seconds : {elapsed:.4f}s")
    print("=" * 64, flush=True)


if __name__ == "__main__":
    main()
