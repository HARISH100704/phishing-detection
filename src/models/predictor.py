import joblib
import numpy as np
import pandas as pd
from loguru import logger

class PhishingPredictor:
    def __init__(self, model_path: str = "models/xgboost.pkl"):
        self.model = joblib.load(model_path)
        self.explainer = None
        logger.info(f"Model loaded from {model_path}")

    def predict(self, features: dict) -> dict:
        """Predict phishing probability for a feature dict."""
        X = pd.DataFrame([features])
        prob = float(self.model.predict_proba(X)[0][1])
        label = "phishing" if prob >= 0.5 else "legitimate"
        threat_score = int(prob * 100)
        return {
            "label": label,
            "probability": round(prob, 4),
            "threat_score": threat_score,
            "risk_level": _risk_level(threat_score),
        }

    def explain(self, features: dict) -> dict:
        """Return top feature importances (SHAP with fallback)."""
        try:
            import shap
            if self.explainer is None:
                self.explainer = shap.TreeExplainer(self.model)
            X = pd.DataFrame([features])
            shap_values = self.explainer.shap_values(X)
            vals = dict(zip(features.keys(), shap_values[0].tolist()))
            top = sorted(vals.items(), key=lambda x: abs(x[1]), reverse=True)[:5]
            return {k: round(v, 4) for k, v in top}
        except Exception as e:
            logger.warning(f"SHAP failed ({e}), using fallback explanation")
            top = sorted(features.items(), key=lambda x: abs(float(x[1])), reverse=True)[:5]
            return {k: round(float(v), 4) for k, v in top}

def _risk_level(score: int) -> str:
    if score >= 80:
        return "critical"
    elif score >= 60:
        return "high"
    elif score >= 40:
        return "medium"
    else:
        return "low"