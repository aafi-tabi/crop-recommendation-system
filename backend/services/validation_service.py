import math
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

from ml.ranges import RANGES

FIELDS = {
    "n": ("Nitrogen", "N"),
    "p": ("Phosphorus", "P"),
    "k": ("Potassium", "K"),
    "ph": ("pH", "ph"),
    "temperature": ("Temperature", "temperature"),
    "humidity": ("Humidity", "humidity"),
    "rainfall": ("Rainfall", "rainfall"),
}


def validate_soil_values(values):
    errors = []
    cleaned = {}

    for key, (label, feature) in FIELDS.items():
        low, high = RANGES[feature]
        raw = values.get(key)

        if raw is None or str(raw).strip() == "":
            errors.append(f"{label} is required")
            continue

        try:
            number = float(raw)
        except (TypeError, ValueError):
            errors.append(f"{label} must be a number")
            continue

        if not math.isfinite(number) or number < low or number > high:              # math.isfinite(value) checks that a number is a real, normal number. It returns True for normal numbers and False for nan (not a number) and inf (infinity)
            errors.append(f"{label} must be between {low} and {high}")
            continue

        cleaned[key] = number

    if errors:
        raise ValueError("; ".join(errors))

    return cleaned