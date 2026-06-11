import pandas as pd
import numpy as np
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, classification_report, confusion_matrix
)
from xgboost import XGBClassifier
from loguru import logger

MODELS_DIR = "models"

def load_data(path: str):
    df = pd.read_csv(path)
    logger.info(f"Loaded {len(df)} rows from {path}")
    logger.info(f"Class distribution:\n{df['label'].value_counts()}")
    return df

def train_models(X_train, y_train):
    models = {
        "xgboost": XGBClassifier(
            n_estimators=200, max_depth=6, learning_rate=0.1,
            use_label_encoder=False, eval_metric='logloss', random_state=42
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=200, max_depth=10, random_state=42, n_jobs=-1
        ),
        "logistic_regression": Pipeline([
            ('scaler', StandardScaler()),
            ('clf', LogisticRegression(max_iter=1000, random_state=42))
        ])
    }
    trained = {}
    for name, model in models.items():
        logger.info(f"Training {name}...")
        model.fit(X_train, y_train)
        trained[name] = model
        logger.info(f"  ✅ {name} trained")
    return trained

def evaluate(model, X_test, y_test, name="model"):
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else y_pred
    metrics = {
        "model": name,
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred), 4),
        "recall": round(recall_score(y_test, y_pred), 4),
        "f1": round(f1_score(y_test, y_pred), 4),
        "roc_auc": round(roc_auc_score(y_test, y_prob), 4),
    }
    logger.info(f"\n{name} results:\n{classification_report(y_test, y_pred)}")
    return metrics

def save_model(model, name: str):
    os.makedirs(MODELS_DIR, exist_ok=True)
    path = os.path.join(MODELS_DIR, f"{name}.pkl")
    joblib.dump(model, path)
    logger.info(f"Model saved to {path}")
    return path

def load_model(name: str):
    path = os.path.join(MODELS_DIR, f"{name}.pkl")
    return joblib.load(path)

if __name__ == "__main__":
    df = load_data("data/processed/features.csv")
    feature_cols = [c for c in df.columns if c != 'label']
    X = df[feature_cols].values
    y = df['label'].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    trained_models = train_models(X_train, y_train)

    results = []
    for name, model in trained_models.items():
        metrics = evaluate(model, X_test, y_test, name)
        results.append(metrics)
        save_model(model, name)

    results_df = pd.DataFrame(results).sort_values('f1', ascending=False)
    print("\n=== Model Comparison ===")
    print(results_df.to_string(index=False))
