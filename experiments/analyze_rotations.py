"""Reproduce descriptive rotation statistics using the preserved project readings."""
import csv
import math
import statistics
from pathlib import Path


def main():
    path = Path(__file__).resolve().parent / "data" / "rotation_trials.csv"
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    observed = [float(row["reported_deg"]) for row in rows]
    targets = [float(row["target_deg"]) for row in rows]
    errors = [actual - target for actual, target in zip(observed, targets)]
    n = len(errors)
    print(f"Trials: {n}")
    print(f"Mean reported angle: {statistics.mean(observed):.2f} deg")
    print(f"Bias: {statistics.mean(errors):+.2f} deg")
    print(f"MAE: {statistics.mean(map(abs, errors)):.2f} deg")
    print(f"RMSE: {math.sqrt(statistics.mean(e ** 2 for e in errors)):.2f} deg")
    print(f"Sample standard deviation: {statistics.stdev(observed):.2f} deg")
    print(f"Range: {min(observed):g} to {max(observed):g} deg")
    print(f"Maximum absolute error: {max(map(abs, errors)):g} deg")
    within = sum(abs(e) <= 2 for e in errors)
    print(f"Within +/-2 degrees: {within}/{n} ({100 * within / n:.0f}%)")
    print(f"Overshoots / undershoots: {sum(e > 0 for e in errors)} / {sum(e < 0 for e in errors)}")
    print("Note: Reported readings; independent ground-truth method not preserved.")


if __name__ == "__main__":
    main()
