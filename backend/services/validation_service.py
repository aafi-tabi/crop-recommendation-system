import math

RANGES = {
    "n": ("Nitrogen", 0, 200),
    "p": ("Phosphorus", 0, 200),
    "k": ("Potassium", 0, 250),
    "ph": ("pH", 0, 14),
    "temperature": ("Temperature", 0, 50),
    "humidity": ("Humidity", 0, 100),
    "rainfall": ("Rainfall", 0, 400),
}


def validate_soil_values(values):
    errors = []
    cleaned = {}

    for key, (label, low, high) in RANGES.items():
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