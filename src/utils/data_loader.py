"""
Download and prepare phishing datasets.
Run: python -m src.utils.data_loader
"""
import os
import requests
import pandas as pd
from loguru import logger

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"

DATASETS = {
    "uci_phishing": {
        "url": "https://archive.ics.uci.edu/ml/machine-learning-databases/00327/Training%20Dataset.arff",
        "filename": "uci_phishing.arff",
    }
}

def download_datasets():
    os.makedirs(RAW_DIR, exist_ok=True)
    for name, info in DATASETS.items():
        dest = os.path.join(RAW_DIR, info['filename'])
        if os.path.exists(dest):
            logger.info(f"Already exists: {dest}")
            continue
        logger.info(f"Downloading {name}...")
        r = requests.get(info['url'], timeout=30)
        r.raise_for_status()
        with open(dest, 'wb') as f:
            f.write(r.content)
        logger.info(f"Saved to {dest}")

def create_sample_dataset():
    """Create sample dataset with all 17 URL features."""
    import numpy as np
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    np.random.seed(42)
    n = 1000

    data = {
        'url_length':           list(np.random.normal(80, 20, n//2).clip(20))   + list(np.random.normal(35, 10, n//2).clip(10)),
        'domain_length':        list(np.random.normal(20, 5,  n//2).clip(5))    + list(np.random.normal(8,  3,  n//2).clip(3)),
        'path_length':          list(np.random.normal(30, 10, n//2).clip(0))    + list(np.random.normal(8,  5,  n//2).clip(0)),
        'dot_count':            list(np.random.randint(4, 10, n//2))            + list(np.random.randint(1, 3,  n//2)),
        'hyphen_count':         list(np.random.randint(2, 8,  n//2))            + list(np.random.randint(0, 2,  n//2)),
        'at_count':             list(np.random.randint(0, 3,  n//2))            + list(np.random.randint(0, 1,  n//2)),
        'question_count':       list(np.random.randint(1, 4,  n//2))            + list(np.random.randint(0, 2,  n//2)),
        'equals_count':         list(np.random.randint(1, 5,  n//2))            + list(np.random.randint(0, 2,  n//2)),
        'slash_count':          list(np.random.randint(4, 10, n//2))            + list(np.random.randint(1, 4,  n//2)),
        'subdomain_count':      list(np.random.randint(2, 6,  n//2))            + list(np.random.randint(0, 2,  n//2)),
        'has_ip':               list(np.random.binomial(1, 0.35, n//2))         + list(np.random.binomial(1, 0.01, n//2)),
        'has_https':            list(np.random.binomial(1, 0.3,  n//2))         + list(np.random.binomial(1, 0.95, n//2)),
        'suspicious_tld':       list(np.random.binomial(1, 0.4,  n//2))         + list(np.random.binomial(1, 0.01, n//2)),
        'has_phishing_keyword': list(np.random.binomial(1, 0.65, n//2))         + list(np.random.binomial(1, 0.03, n//2)),
        'has_redirect':         list(np.random.binomial(1, 0.3,  n//2))         + list(np.random.binomial(1, 0.01, n//2)),
        'digit_ratio':          list(np.random.normal(0.2, 0.05, n//2).clip(0)) + list(np.random.normal(0.04, 0.02, n//2).clip(0)),
        'special_char_ratio':   list(np.random.normal(0.3, 0.05, n//2).clip(0)) + list(np.random.normal(0.08, 0.03, n//2).clip(0)),
        'label': [1] * (n//2) + [0] * (n//2)
    }

    df = pd.DataFrame(data).sample(frac=1, random_state=42).reset_index(drop=True)
    df = df.clip(lower=0)
    path = os.path.join(PROCESSED_DIR, "features.csv")
    df.to_csv(path, index=False)
    logger.info(f"Sample dataset saved to {path} ({len(df)} rows, 17 features)")
    return path

if __name__ == "__main__":
    create_sample_dataset()
    logger.info("Done! Now run: python -m src.models.trainer")