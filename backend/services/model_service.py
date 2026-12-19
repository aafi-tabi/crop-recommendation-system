import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2]))

from ml.predict import predict_top3

def get_top3(values):
    mapped = {
        "N": values["n"],
        "P": values["p"],
        "K": values["k"],
        "temperature": values["temperature"],
        "humidity": values["humidity"],
        "ph": values["ph"],
        "rainfall": values["rainfall"],
    }
    result = predict_top3(mapped)
    if not result["ok"]:
        raise ValueError("; ".join(result["errors"]))
    return [(str(item["crop"]), item["score"]) for item in result["recommendations"]]