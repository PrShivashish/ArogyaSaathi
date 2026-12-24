# backend/server.py
from flask import Flask, request, jsonify
import joblib
import numpy as np
import pandas as pd
import math
from pathlib import Path
from functools import lru_cache


app = Flask(__name__, static_folder=str(Path(__file__).resolve().parents[1] / "frontend"),
            static_url_path="/demo")
app.config["MAX_CONTENT_LENGTH"] = 8192

MODEL_PATH = Path(__file__).with_name("heart_model.pkl")


@lru_cache(maxsize=1)
def load_model():
    # Load only an operator-controlled artifact. Never accept uploaded pickles.
    return joblib.load(MODEL_PATH)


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
