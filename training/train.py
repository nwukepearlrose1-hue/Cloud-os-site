"""Train a small latency-prediction model on synthetic data and export it to JSON.

Reproducible: fixed seed, fixed train/test split, no external data.
NOTE: the data is synthetic. The model recovers the formula we invented below;
it is NOT a validated predictor of real cloud/Cloudflare/Azure latency.

Usage (from the project root):
    python training/train.py
Writes: src/model.json
"""
import json
import pathlib
import platform

import numpy as np

SEED = 42
N_SAMPLES = 500
TEST_FRACTION = 0.2
MODEL_VERSION = "1.0.0"

FEATURES = ["concurrency", "payload_kb"]  # order matters: weights follow this order
RANGES = {"concurrency": [1, 100], "payload_kb": [1, 1000]}


def make_data(rng):
    """Synthetic data: latency grows with concurrent requests and payload size, plus noise."""
    concurrency = rng.integers(1, 101, N_SAMPLES).astype(float)
    payload_kb = rng.uniform(1, 1000, N_SAMPLES)
    noise = rng.normal(0, 8, N_SAMPLES)
    latency_ms = 20 + 1.8 * concurrency + 0.05 * payload_kb + noise
    X = np.column_stack([concurrency, payload_kb])
    return X, latency_ms


def main():
    rng = np.random.default_rng(SEED)
    X, y = make_data(rng)

    # Fixed train/test split
    idx = rng.permutation(N_SAMPLES)
    cut = int((1 - TEST_FRACTION) * N_SAMPLES)
    train_idx, test_idx = idx[:cut], idx[cut:]
    X_train, y_train = X[train_idx], y[train_idx]
    X_test, y_test = X[test_idx], y[test_idx]

    # Ordinary least squares, fitted on the TRAINING split only
    A = np.column_stack([np.ones(len(X_train)), X_train])
    coef, *_ = np.linalg.lstsq(A, y_train, rcond=None)
    intercept, weights = float(coef[0]), [float(w) for w in coef[1:]]

    # Held-out evaluation
    pred_test = intercept + X_test @ np.array(weights)
    baseline_test = np.full(len(y_test), y_train.mean())  # always predict training mean
    mae = float(np.mean(np.abs(pred_test - y_test)))
    mae_baseline = float(np.mean(np.abs(baseline_test - y_test)))

    print(f"Train rows: {len(X_train)}  Test rows: {len(X_test)}  Seed: {SEED}")
    print(f"Learned intercept: {intercept:.4f}")
    for name, w in zip(FEATURES, weights):
        print(f"Learned weight[{name}]: {w:.4f}")
    print(f"Model    test MAE: {mae:.2f} ms")
    print(f"Baseline test MAE: {mae_baseline:.2f} ms  (predict training mean)")

    artifact = {
        "modelVersion": MODEL_VERSION,
        "modelType": "linear_regression_ols",
        "trainingSeed": SEED,
        "features": FEATURES,
        "ranges": RANGES,
        "preprocessing": "none: raw feature values, no scaling",
        "intercept": intercept,
        "weights": weights,
        "units": "ms",
        "target": "synthetic_request_latency",
        "metrics": {"test_mae": round(mae, 4), "baseline_test_mae": round(mae_baseline, 4)},
        "split": {"train": len(X_train), "test": len(X_test), "test_fraction": TEST_FRACTION},
        "environment": {"python": platform.python_version(), "numpy": np.__version__},
    }

    out = pathlib.Path(__file__).resolve().parent.parent / "src" / "model.json"
    out.write_text(json.dumps(artifact, indent=2) + "\n")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
