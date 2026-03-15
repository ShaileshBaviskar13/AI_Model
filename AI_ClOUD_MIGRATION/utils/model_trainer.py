"""
Utility script to train a migration success model from the synthetic
cloud migration dataset and expose simple prediction helpers.

Usage (from project root):

    python utils/model_trainer.py

This will:
  - Load data/cloud_migration_dataset_large.csv
  - Infer a binary target from the migration_complexity column
  - Train a RandomForestClassifier
  - Print accuracy, ROC-AUC, and top features
  - Save the trained model bundle to models/migration_model.pkl
"""

import os
from dataclasses import dataclass
from typing import Dict, Any, List

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "C:\Users\shail\Desktop\3rd Year\3rd Year- sem-2\AI_Model\Official-AI-Cloud-Migration\AI_ClOUD_MIGRATION\data\cloud_migration_dataset_large.csv")
MODELS_DIR = os.path.join(PROJECT_ROOT, "models")
MODEL_PATH = os.path.join(MODELS_DIR, "migration_model.pkl")


_TARGET_CANDIDATES: List[str] = [
    # If you later add a real label column, put its name here first.
    "migration_success",
    "success",
    "label",
    "target",
    # Fallback: we will derive a target from migration_complexity.
]


FEATURE_COLUMNS = [
    "risk_score",
    "cpu_usage",
    "dependency_count",
    "memory_usage",
]


@dataclass
class ModelBundle:
    model: Any
    feature_names: List[str]


def _load_raw_data(path: str = DATA_PATH) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found at {path}")
    return pd.read_csv(path)


def _find_target_column(df: pd.DataFrame) -> str:
    for col in _TARGET_CANDIDATES:
        if col in df.columns:
            return col
    # If no explicit target column, derive a synthetic one from migration_complexity
    if "migration_complexity" not in df.columns:
        raise ValueError(
            "Target column not found and 'migration_complexity' column is missing.\n"
            "Please add your real label column to _TARGET_CANDIDATES in utils/model_trainer.py."
        )
    # Treat lower complexity as higher chance of success (for demo)
    return None


def _build_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Build numeric features required by the model from the dataset.
    """
    # Map complexity to a simple numeric risk score
    complexity_map = {"Low": 2, "Medium": 5, "High": 8, "Critical": 10}

    risk_score = df["migration_complexity"].map(complexity_map).fillna(5)
    dependency_count = df["depends_on"].notna().astype(int)

    features = pd.DataFrame(
        {
            "risk_score": risk_score.astype(float),
            "cpu_usage": df["cpu_usage"].astype(float),
            "dependency_count": dependency_count.astype(float),
            "memory_usage": df["memory_usage"].astype(float),
        }
    )
    return features


def _build_target(df: pd.DataFrame, target_col: str | None) -> np.ndarray:
    if target_col is not None:
        y = df[target_col].values
        # If the column is categorical / string, convert to binary 0/1
        if y.dtype == object:
            # Example: map "Success" / "Fail" or similar to 1 / 0
            unique_vals = sorted(pd.unique(y))
            if len(unique_vals) != 2:
                raise ValueError(
                    f"Target column '{target_col}' has {len(unique_vals)} unique values; "
                    f"expected 2 for binary classification. Values: {unique_vals}"
                )
            mapping = {unique_vals[0]: 0, unique_vals[1]: 1}
            y = np.array([mapping[v] for v in y])
        return y.astype(int)

    # Synthetic target from migration_complexity: Low/Medium -> success (1), High/Critical -> 0
    if "migration_complexity" not in df.columns:
        raise ValueError(
            "Cannot derive synthetic target; 'migration_complexity' is missing.\n"
            "Please add a real target column and include it in _TARGET_CANDIDATES."
        )
    y = df["migration_complexity"].map(
        {"Low": 1, "Medium": 1, "High": 0, "Critical": 0}
    ).astype(int)
    return y


def train_model() -> ModelBundle:
    """
    Train the migration model from the CSV dataset and persist it to disk.
    """
    df = _load_raw_data()
    target_col = _find_target_column(df)
    X = _build_features(df)
    y = _build_target(df, target_col)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(
        n_estimators=200,
        max_depth=None,
        random_state=42,
        n_jobs=-1,
    )
    clf.fit(X_train, y_train)

    # Evaluate
    y_pred = clf.predict(X_test)
    y_proba = clf.predict_proba(X_test)[:, 1]
    acc = accuracy_score(y_test, y_pred)
    try:
        auc = roc_auc_score(y_test, y_proba)
    except ValueError:
        auc = float("nan")

    print(f"Accuracy: {acc:.3f}")
    print(f"ROC-AUC:  {auc:.3f}")

    # Feature importances
    importances = clf.feature_importances_
    for name, imp in sorted(
        zip(FEATURE_COLUMNS, importances), key=lambda t: t[1], reverse=True
    ):
        print(f"Feature importance — {name}: {imp:.3f}")

    os.makedirs(MODELS_DIR, exist_ok=True)
    bundle = ModelBundle(model=clf, feature_names=FEATURE_COLUMNS)
    joblib.dump(bundle, MODEL_PATH)
    print(f"Saved model bundle to {MODEL_PATH}")
    return bundle


def load_model(path: str = MODEL_PATH) -> ModelBundle:
    """
    Load a previously trained model bundle. Call train_model() first if missing.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Model file not found at {path}. Run `python utils/model_trainer.py` first."
        )
    return joblib.load(path)


def predict_service(features: Dict[str, float], bundle: ModelBundle | None = None) -> Dict[str, Any]:
    """
    Predict migration success for a single service based on simple features.

    Example:
        bundle = load_model()
        result = predict_service(
            {
                "risk_score": 7.2,
                "cpu_usage": 85.0,
                "dependency_count": 4,
                "memory_usage": 60.0,
            },
            bundle=bundle,
        )
    """
    if bundle is None:
        bundle = load_model()

    model = bundle.model
    cols = bundle.feature_names

    row = np.array([[float(features.get(name, 0.0)) for name in cols]])
    proba = model.predict_proba(row)[0, 1]
    pred = int(proba >= 0.5)

    # Simple confidence measure based on distance from 0.5
    confidence = float(abs(proba - 0.5) * 2.0)

    return {
        "prediction": "Success" if pred == 1 else "Risky",
        "success_prob": float(proba),
        "confidence": confidence,
    }


if __name__ == "__main__":
    train_model()

