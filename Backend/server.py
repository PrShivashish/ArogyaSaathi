# backend/server.py
from flask import Flask, request, jsonify
import numpy as np
import pandas as pd
import math
from pathlib import Path
from functools import lru_cache


app = Flask(__name__, static_folder=str(Path(__file__).resolve().parents[1] / "frontend"),
            static_url_path="/demo")
app.config["MAX_CONTENT_LENGTH"] = 8192

SOURCE = Path(__file__).with_name("raw_merged_heart_dataset.csv")


@lru_cache(maxsize=1)
def load_model():
    """Fit the educational demo from the bundled CSV without deserialising a pickle."""
    from app import build_model_pipeline, _resolve_column_aliases
    from sklearn.model_selection import train_test_split
    rows = _resolve_column_aliases(pd.read_csv(SOURCE)).drop_duplicates()
    labels = rows.pop("target")
    if set(labels.unique()) != {0, 1} or set(rows.columns) != set(FE_INPUT_ORDER):
        raise ValueError("Unexpected dataset schema")
    train, _, y, _ = train_test_split(rows, labels, test_size=0.25,
                                      random_state=42, stratify=labels)
    pipeline = build_model_pipeline()
    pipeline.fit(train, y)
    return {"feature_names": list(train.columns), "pipeline": pipeline, "threshold": 0.40}


FE_INPUT_ORDER = [
    "age", "sex", "cp", "trestbps", "chol", "fbs",
    "restecg", "thalach", "exang", "oldpeak", "slope", "ca", "thal"
]

@app.route("/", methods=["GET"])
def health():
    return jsonify({"ok": True, "msg": "ArogyaSaathi backend running"})

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(silent=True)
    values = data.get("input_list") if isinstance(data, dict) else None
    if (not isinstance(values, list) or len(values) != len(FE_INPUT_ORDER)
            or any(type(v) not in (int, float) or abs(v) > 1e12 or not math.isfinite(v) for v in values)):
        return jsonify(error="Supply 13 finite numeric inputs."), 400
    try:
        bundle = load_model()
        columns = list(bundle["feature_names"])
        canonical = ["thalach" if c == "thalachh" else c for c in columns]
        if sorted(canonical) != sorted(FE_INPUT_ORDER):
            raise ValueError("Unexpected feature schema")
        row = dict(zip(FE_INPUT_ORDER, values))
        frame = pd.DataFrame([[row[c] for c in canonical]], columns=columns)
        threshold = float(bundle.get("threshold", 0.40))
        score = float(bundle["pipeline"].predict_proba(frame)[0, 1])
        if not (0 <= score <= 1 and 0 <= threshold <= 1):
            raise ValueError("Unexpected model output")
        return jsonify(prediction=int(score > threshold), proba=score,
                       threshold=threshold, purpose="educational demo only")
    except Exception as exc:
        app.logger.error("Prediction unavailable (%s)", type(exc).__name__)
        return jsonify(error="Prediction unavailable"), 503


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
