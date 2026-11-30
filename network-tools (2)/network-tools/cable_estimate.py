"""Copper cabling estimator. Usage: python cable_estimate.py sample_runs.csv"""
import csv
import math
import sys

LIMIT_M = 90      # maximum permanent link length for twisted pair
BOX_M = 305       # common cable box length
SLACK = 0.10      # spare allowance; adjust to your site practice


def estimate(runs):
    """runs = [(label, length_m)]. Each run must come from a single box."""
    too_long = [label for label, length in runs if length > LIMIT_M]
    boxes = []  # metres left in each opened box
    total = 0.0
    for _, length in sorted(runs, key=lambda r: -r[1]):
        if length <= 0:
            raise ValueError("lengths must be positive")
        if length > LIMIT_M:
            continue  # needs redesign (e.g. fibre or another rack)
        need = length * (1 + SLACK)
        total += need
        for i, left in enumerate(boxes):
            if left >= need:
                boxes[i] -= need
                break
        else:
            boxes.append(BOX_M - need)
    return {"total_m": math.ceil(total), "boxes": len(boxes), "too_long": too_long}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], newline="") as handle:
        result = estimate([(r["label"], float(r["length_m"])) for r in csv.DictReader(handle)])
    print(f"Cable needed (with slack): {result['total_m']} m")
    print(f"Boxes of {BOX_M} m: {result['boxes']}")
    print("Over the limit, redesign:", ", ".join(result["too_long"]) or "none")
