import pandas as pd
import numpy as np
from sklearn.preprocessing import FunctionTransformer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
import joblib
from typing import Dict, Any, Union, List
# --- Visualization helpers ---
import os
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score

def _ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def plot_class_balance(y, outdir):
    _ensure_dir(outdir)
    counts = pd.Series(y).value_counts().sort_index()
    plt.figure()
    counts.plot(kind="bar")
    plt.title("Class Balance (target)")
    plt.xlabel("Class")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "class_balance.png"))
    plt.close()

def plot_feature_distributions(df: pd.DataFrame, outdir, max_plots=20):
    _ensure_dir(outdir)
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    for i, col in enumerate(numeric_cols[:max_plots]):
        plt.figure()
        df[col].dropna().hist(bins=30)
        plt.title(f"Distribution: {col}")
        plt.xlabel(col)
        plt.ylabel("Frequency")
        plt.tight_layout()
        plt.savefig(os.path.join(outdir, f"dist_{i:02d}_{col}.png"))
        plt.close()

def plot_correlation_heatmap(df: pd.DataFrame, outdir, max_cols=25):
    _ensure_dir(outdir)
    num_df = df.select_dtypes(include=["number"]).copy()
    if len(num_df.columns) == 0:
        return
    # limit to first N columns to keep readable
    num_df = num_df.iloc[:, :max_cols]
    corr = num_df.corr(numeric_only=True)
    plt.figure(figsize=(8, 6))
    im = plt.imshow(corr, interpolation="nearest")
    plt.title("Correlation Heatmap")
    plt.colorbar(im, fraction=0.046, pad=0.04)
    plt.xticks(range(len(corr.columns)), corr.columns, rotation=90)
    plt.yticks(range(len(corr.columns)), corr.columns)
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "correlation_heatmap.png"))
    plt.close()

def plot_roc_pr_curves(model, X_test, y_test, outdir):
    _ensure_dir(outdir)
    if not hasattr(model.named_steps["clf"], "predict_proba"):
        return
    y_prob = model.predict_proba(X_test)[:, 1]

    # ROC
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    roc_auc = auc(fpr, tpr)
    plt.figure()
    plt.plot(fpr, tpr, label=f"AUC = {roc_auc:.3f}")
    plt.plot([0, 1], [0, 1], linestyle="--")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Curve")
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "roc_curve.png"))
    plt.close()

    # Precision-Recall
    precision, recall, _ = precision_recall_curve(y_test, y_prob)
    ap = average_precision_score(y_test, y_prob)
    plt.figure()
    plt.plot(recall, precision, label=f"AP = {ap:.3f}")
    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.title("Precision–Recall Curve")
    plt.legend(loc="lower left")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "precision_recall_curve.png"))
    plt.close()

def plot_feature_importance(model, feature_names, outdir, top_k=20):
    _ensure_dir(outdir)
    clf = model.named_steps["clf"]
    if not hasattr(clf, "feature_importances_"):
        return
    importances = pd.Series(clf.feature_importances_, index=feature_names).sort_values(ascending=False)[:top_k]
    plt.figure(figsize=(8, 6))
    importances[::-1].plot(kind="barh")
    plt.title(f"Top {len(importances)} Feature Importances")
    plt.xlabel("Importance")
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "feature_importance.png"))
    plt.close()


# -------------------------
# Preprocessing functions
# -------------------------
def changedtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Convert object columns to numeric (coerce errors)."""
    df = df.copy()
    categorical_cols = df.select_dtypes(include=["object"]).columns
    for col in categorical_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df

def _resolve_column_aliases(df: pd.DataFrame) -> pd.DataFrame:
    """
    Handle common naming alias issues:
    - Some datasets use 'thalachh' instead of 'thalach'.
    """
    df = df.copy()
    if "thalach" not in df.columns and "thalachh" in df.columns:
        df.rename(columns={"thalachh": "thalach"}, inplace=True)
    return df

def handle_nullvalue(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fill nulls:
      - Mode for categorical/binary-like columns
      - Mean for numeric continuous columns
    Only applies if the column exists.
    """
    df = _resolve_column_aliases(df)
    df = df.copy()

    mode_cols = ["restecg", "exang", "slope", "ca", "thal", "fbs"]
    mean_cols = ["trestbps", "chol", "thalach"]

    for col in mode_cols:
        if col in df.columns:
            mode_series = df[col].mode(dropna=True)
            if len(mode_series) > 0:
                df[col] = df[col].fillna(mode_series[0])

    for col in mean_cols:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].mean())

    return df

def build_preprocess_pipeline() -> Pipeline:
    """
    Preprocessing pipeline that:
      1) converts object cols -> numeric (coerce)
      2) fills nulls (mode/mean)
    """
    changedtypes_tf = FunctionTransformer(changedtypes, validate=False)
    handle_nullvalue_tf = FunctionTransformer(handle_nullvalue, validate=False)

    preprocess = Pipeline([
        ("changedtypes", changedtypes_tf),
        ("handle_nullvalue", handle_nullvalue_tf),
    ])
    return preprocess

# -------------------------
# Training / Evaluation
# -------------------------
def build_model_pipeline() -> Pipeline:
    """Full pipeline = preprocess + classifier."""
    preprocess = build_preprocess_pipeline()
    clf = RandomForestClassifier(
        n_estimators=100,
        random_state=2,
        class_weight="balanced"
    )
    model = Pipeline([
        ("preprocess", preprocess),
        ("clf", clf),
    ])
    return model

def evaluate_model(model: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, Any]:
    """Compute metrics on the test set."""
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model.named_steps["clf"], "predict_proba") else None

    metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "precision": float(precision_score(y_test, y_pred, zero_division=0)),
        "recall": float(recall_score(y_test, y_pred, zero_division=0)),
        "f1": float(f1_score(y_test, y_pred, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "classification_report": classification_report(y_test, y_pred, zero_division=0)
    }
    if y_prob is not None:
        metrics["roc_auc"] = float(roc_auc_score(y_test, y_prob))
    return metrics

def train_evaluate_and_save(csv_path: str = "Backend/raw_merged_heart_dataset.csv",
                            model_path: str = "heart_model.pkl") -> Dict[str, Any]:
    """
    End-to-end: load data -> split -> train -> evaluate -> save.
    Saves a bundle with: pipeline, metrics, feature_names.
    """
    data = pd.read_csv(csv_path)

    # Ensure target exists
    if "target" not in data.columns:
        raise ValueError("The dataset must include a 'target' column.")

    # Align aliases before splitting (harmless if already consistent)
    data = _resolve_column_aliases(data)

    X = data.drop(columns=["target"])
    y = data["target"]

    # Stratify to keep class balance
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y if len(np.unique(y)) > 1 else None
    )

    model = build_model_pipeline()
    model.fit(X_train, y_train)

    metrics = evaluate_model(model, X_test, y_test)
    # --- Visualizations ---
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # folder where app.py lives
    figures_dir = os.path.join(BASE_DIR, "reports", "figures")  # Backend/reports/figures

    # Combine train and test target values
    y_all = pd.concat([y_train, y_test], ignore_index=True)

    plot_class_balance(y_all, figures_dir)
    plot_feature_distributions(pd.concat([X_train, X_test], axis=0), figures_dir)
    plot_correlation_heatmap(pd.concat([X_train, X_test], axis=0), figures_dir)
    plot_roc_pr_curves(model, X_test, y_test, figures_dir)
    plot_feature_importance(model, list(X.columns), figures_dir)


    bundle = {
        "pipeline": model,                 # full pipeline (preprocess + model)
        "metrics": metrics,                # evaluation metrics
        "feature_names": list(X.columns),  # raw feature names expected
        "threshold": 0.40                  # decision threshold used in prediction
    }
    joblib.dump(bundle, model_path)

    # Optional: print metrics to console for quick view
    print("=== Evaluation Metrics ===")
    for k, v in metrics.items():
        if k != "classification_report":
            print(f"{k}: {v}")
    print("\nClassification Report:\n", metrics["classification_report"])

    return metrics

# -------------------------
# Inference
# -------------------------
def _ensure_feature_alignment(
    input_df: pd.DataFrame,
    feature_names: List[str]
) -> pd.DataFrame:
    """
    Ensure input_df has the exact same columns (and order) used in training.
    - Missing columns are added as NaN (pipeline will handle them).
    - Extra columns are dropped.
    """
    df = input_df.copy()

    for col in feature_names:
        if col not in df.columns:
            df[col] = np.nan

    df = df[feature_names]  # enforce order and drop extras
    return df

def make_prediction(
    input_data: Union[Dict[str, Any], pd.DataFrame],
    model_path: str = "heart_model.pkl"
) -> Dict[str, Any]:
    """
    Predict using the saved pipeline.
    - input_data can be a dict (single sample) or a DataFrame (one or many samples).
    - Uses decision threshold = 0.40 for class label (as in your original code).
    Returns dict with predicted class and probability for the positive class.
    """
    bundle = joblib.load(model_path)
    pipeline: Pipeline = bundle["pipeline"]
    feature_names: List[str] = bundle["feature_names"]
    threshold: float = bundle.get("threshold", 0.40)

    # Convert to DataFrame
    if isinstance(input_data, dict):
        input_df = pd.DataFrame([input_data])
    elif isinstance(input_data, pd.DataFrame):
        input_df = input_data.copy()
    else:
        raise TypeError("input_data must be a dict or a pandas DataFrame.")

    # Column alignment to training features
    input_df = _resolve_column_aliases(input_df)
    input_df = _ensure_feature_alignment(input_df, feature_names)

    # Predict
    probs = pipeline.predict_proba(input_df)[:, 1]
    preds = (probs > threshold).astype(int)

    # If single row, return a simple dict
    if len(input_df) == 1:
        return {
            "prediction": int(preds[0]),
            "probability_positive": float(probs[0]),
            "threshold_used": float(threshold)
        }

    # If multiple rows, return lists
    return {
        "prediction": preds.tolist(),
        "probability_positive": probs.tolist(),
        "threshold_used": float(threshold)
    }

# -------------------------
# Script entry point
# -------------------------
if __name__ == "__main__":
    train_evaluate_and_save("raw_merged_heart_dataset.csv")

