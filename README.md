# AI Phishing Detection System

Detects phishing URLs and emails using ML (XGBoost + NLP features).

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate sample training data
python -m src.utils.data_loader

# 4. Train models
python -m src.models.trainer

# 5. Start API
uvicorn src.api.main:app --reload

# 6. Start Dashboard (new terminal)
streamlit run dashboard/app.py
```

## API Endpoints

- `GET  /health` — health check
- `POST /analyze/url` — analyze a URL
- `POST /analyze/email` — analyze raw email

## Project Structure

```
phishing-detection/
├── src/
│   ├── features/       # URL & email feature extraction
│   ├── models/         # Training & prediction
│   ├── api/            # FastAPI backend
│   └── utils/          # Data loading & alerts
├── dashboard/          # Streamlit UI
├── data/               # Raw & processed datasets
├── models/             # Saved .pkl model files
├── tests/              # pytest tests
├── docker/             # Dockerfile & compose
├── .env                # Config (never commit this)
└── requirements.txt
```

## Running Tests

```bash
pytest tests/ -v
```

## Docker

```bash
cd docker && docker-compose up --build
```
