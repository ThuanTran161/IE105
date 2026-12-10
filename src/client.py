"""Flower Client supporting No-TLS (baseline) and OpenSSL TLS verification (IE105)."""

from __future__ import annotations

import argparse
import sys
import warnings
from pathlib import Path

# Allow running both `python -m src.client` and `python src/client.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import flwr as fl
import grpc
import numpy as np
from sklearn.metrics import accuracy_score, log_loss

from src.dataset import load_client_data
from src.model import create_model, get_model_parameters, set_model_parameters


class IrisClient(fl.client.NumPyClient):
    """Lightweight scikit-learn Flower client for TLS security experiments."""

    def __init__(self, client_id: int, num_clients: int = 2) -> None:
        self.client_id = client_id
        self.X_train, self.y_train, self.X_test, self.y_test = load_client_data(
            client_id=client_id,
            num_clients=num_clients,
        )
        self.model = create_model(max_iter=100)
        # Recognizable string sent in metrics to demonstrate Plaintext vs TLS encryption on Wireshark
        self.secret_tag = f"CLIENT_{client_id}_SECRET_METRICS_DEMO"

    def get_parameters(self, config: dict) -> list[np.ndarray]:
        return get_model_parameters(self.model)

    def fit(
        self,
        parameters: list[np.ndarray],
        config: dict,
    ) -> tuple[list[np.ndarray], int, dict]:
        set_model_parameters(self.model, parameters)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.model.fit(self.X_train, self.y_train)

        train_acc = float(accuracy_score(self.y_train, self.model.predict(self.X_train)))
        print(
            f"[Client {self.client_id}] fit() completed | "
            f"samples={len(self.X_train)} | train_acc={train_acc:.4f}",
            flush=True,
        )
        return (
            get_model_parameters(self.model),
            len(self.X_train),
            {"train_accuracy": train_acc, "client_tag": self.secret_tag},
        )

    def evaluate(
        self,
        parameters: list[np.ndarray],
        config: dict,
    ) -> tuple[float, int, dict]:
        set_model_parameters(self.model, parameters)
        probs = self.model.predict_proba(self.X_test)
        preds = self.model.predict(self.X_test)
        loss = float(log_loss(self.y_test, probs, labels=self.model.classes_))
        acc = float(accuracy_score(self.y_test, preds))
        print(
            f"[Client {self.client_id}] evaluate() completed | "
            f"loss={loss:.4f} | accuracy={acc:.4f}",
            flush=True,
        )
        return (
            loss,
            len(self.X_test),
            {"accuracy": acc, "client_tag": self.secret_tag},
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Flower Federated Learning Client with optional OpenSSL TLS verification."
    )
    parser.add_argument(
        "--client-id",
        type=int,
        default=0,
        help="Client partition index (0, 1, ...) (default: 0)",
    )
    parser.add_argument(
        "--num-clients",
        type=int,
        default=2,
        help="Total number of clients for dataset partitioning (default: 2)",
    )
    parser.add_argument(
        "--server-address",
        type=str,
        default="127.0.0.1:8080",
        help="Flower Server address (default: 127.0.0.1:8080)",
    )
    parser.add_argument(
        "--tls",
        action="store_true",
        help="Enable TLS and verify Server certificate",
    )
    parser.add_argument(
        "--ca-cert",
        type=str,
        default=str(PROJECT_ROOT / "certs" / "ca.crt"),
        help="Path to trusted Root CA cert, or 'none' to use OS system trust store",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    client = IrisClient(client_id=args.client_id, num_clients=args.num_clients)

    root_certificates: bytes | None = None
    insecure = True
    if args.tls:
        insecure = False
        if args.ca_cert.lower() == "none":
            root_certificates = None
            ca_display = "NONE (OS System Trust Store)"
        else:
            ca_path = Path(args.ca_cert)
            if not ca_path.is_file():
                raise FileNotFoundError(f"CA certificate not found at: {ca_path}")
            root_certificates = ca_path.read_bytes()
            ca_display = str(ca_path)
    else:
        ca_display = "N/A (Insecure Plaintext)"

    print("=" * 64)
    print(f"  Flower FL Client #{args.client_id} | TLS: {'ENABLED' if args.tls else 'DISABLED (PLAINTEXT)'}")
    print(f"  Server Address : {args.server_address}")
    print(f"  Trusted CA     : {ca_display}")
    print("=" * 64, flush=True)

    try:
        fl.client.start_client(
            server_address=args.server_address,
            client=client.to_client(),
            root_certificates=root_certificates,
            insecure=insecure,
        )
    except grpc.RpcError as exc:
        print("\n" + "!" * 64, file=sys.stderr)
        print(f"[Client {args.client_id}] CONNECTION REJECTED (gRPC/TLS Error)", file=sys.stderr)
        print(f"  Status Code : {exc.code()}", file=sys.stderr)
        print(f"  Details     : {exc.details()}", file=sys.stderr)
        print("!" * 64, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
