# backend/server.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import pandas as pd
from app import changedtypes, handle_nullvalue


app = Flask(__name__)
CORS(app)  # allow requests from your frontend (different port)

MODEL_PATH = "heart_model.pkl"
bundle = joblib.load(MODEL_PATH)
pipeline = bundle["pipeline"]
feature_names = bundle["feature_names"]
threshold = float(bundle.get("threshold", 0.40))

# The order your frontend sends values in (by position):
# age, sex, cp, trestbps, chol, fbs, restecg, thalach(h), exang, oldpeak, slope, ca, thal
FE_INPUT_ORDER = [
    "age", "sex", "cp", "trestbps", "chol", "fbs",
    "restecg", "thalach", "exang", "oldpeak", "slope", "ca", "thal"
]

@app.route("/", methods=["GET"])
def health():
    return jsonify({"ok": True, "msg": "ArogyaSaathi backend running"})

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json(force=True) or {}
        input_list = data.get("input_list")

        if not isinstance(input_list, list) or len(input_list) != len(FE_INPUT_ORDER):
            return jsonify({"error": "input_list must be a list of 13 values in the expected order."}), 400

        # Map the positional list from the frontend to a dict keyed by feature names
        sample_dict = {FE_INPUT_ORDER[i]: input_list[i] for i in range(len(FE_INPUT_ORDER))}

        # Align to the model's feature_names (add missing as NaN, drop extras, correct order)
        row = {}
        for col in feature_names:
            row[col] = sample_dict.get(col, np.nan)
        input_df = pd.DataFrame([row], columns=feature_names)

        # Predict with the saved pipeline
        proba = float(pipeline.predict_proba(input_df)[:, 1][0])
        pred = int(proba > threshold)

        return jsonify({"prediction": pred, "proba": proba})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # Run on localhost:5000 to match your script.js
    app.run(host="127.0.0.1", port=5000, debug=True)
