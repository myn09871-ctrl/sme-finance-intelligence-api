# Sustainable SME Finance Intelligence API (demo)

This API combines:
- Country-specific Global Findex account-ownership models for Ghana (`GHA`) and Nigeria (`NGA`).
- Weighted Ghana Enterprise Survey 2023 business-finance and green-practice indicators.

## Important scope
The Global Findex models estimate a survey-pattern likelihood of reporting an account at a financial institution. The source target `account_fin` is coded `1 = Yes`, `0 = No/Do not know/Refused`. The models are based on individual-level survey data, not SME-level data, and are not credit-approval models.

The Ghana Enterprise Survey covers registered private-sector establishments with at least five employees in eligible non-agricultural sectors. It does not represent all informal or micro businesses. Its finance/green comparisons are cross-sectional associations, not evidence of causation.

Do not use this API to approve or reject loan applications, set credit limits, or deny individuals financial services. It is for a hackathon research demonstration and aggregate inclusion analysis only.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open `/docs` for the interactive API documentation.

## Endpoints

- `GET /health`: confirms both models loaded.
- `GET /insights`: returns the Global Findex Ghana/Nigeria account ownership estimates and Ghana Enterprise Survey indicators.
- `POST /predict`: estimates survey-pattern account ownership score for a Ghana or Nigeria respondent.

Example request:

```json
{
  "country": "GHA",
  "female": 1,
  "age": 30,
  "educ": 2,
  "inc_q": 3,
  "emp_in": 1,
  "urbanicity": 2,
  "internet_use": 1
}
```

## Render deployment

- Runtime: Python 3
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Add `ALLOWED_ORIGINS` as a comma-separated list of your frontend origins. For a short hackathon demo, `*` is the default; set exact origins before production.

The API does not store request bodies. Avoid submitting identifying or sensitive personal information.
