"""Compare the deployed API's predictions with the local model for the 5 valid inputs.

Usage: python tests/compare_local.py https://latency-predictor.<you>.workers.dev
Tolerance: |deployed - local| <= 0.01 ms (the API rounds to 2 decimals).
"""
import json
import pathlib
import sys
import urllib.request

TOLERANCE_MS = 0.01
VALID_INPUTS = [
    {"concurrency": 1, "payload_kb": 1},
    {"concurrency": 10, "payload_kb": 100},
    {"concurrency": 50, "payload_kb": 500},
    {"concurrency": 75.5, "payload_kb": 250.25},
    {"concurrency": 100, "payload_kb": 1000},
]

model = json.loads((pathlib.Path(__file__).resolve().parent.parent / "src" / "model.json").read_text())


def local_predict(inp):
    return model["intercept"] + sum(inp[f] * w for f, w in zip(model["features"], model["weights"]))


def deployed_predict(base_url, inp):
    req = urllib.request.Request(
        base_url.rstrip("/") + "/api/predict",
        data=json.dumps(inp).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "cloud-os-assignment-test"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())


def main():
    base = sys.argv[1]
    print(f"{'input':42} | {'local':>10} | {'deployed':>10} | {'diff':>8} | ok?")
    all_ok = True
    for inp in VALID_INPUTS:
        loc = local_predict(inp)
        dep = deployed_predict(base, inp)["prediction"]
        diff = abs(dep - loc)
        ok = diff <= TOLERANCE_MS
        all_ok &= ok
        print(f"{json.dumps(inp):42} | {loc:10.4f} | {dep:10.2f} | {diff:8.4f} | {'yes' if ok else 'NO'}")
    print(f"\nTolerance {TOLERANCE_MS} ms -> {'ALL MATCH' if all_ok else 'MISMATCH'}")


if __name__ == "__main__":
    main()
