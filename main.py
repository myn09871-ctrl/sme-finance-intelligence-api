"""SME Finance Intelligence demo API.

The Findex models estimate survey-pattern likelihood of formal account ownership
from individual-level demographics. They are not loan-approval or credit-scoring models.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
MODEL_PATHS = {
    "GHA": MODEL_DIR / "findex_gha_access_model.joblib",
    "NGA": MODEL_DIR / "findex_nga_access_model.joblib",
}
MODELS = {code: joblib.load(path) for code, path in MODEL_PATHS.items()}

WBES_INSIGHTS = {
    "source": "World Bank Enterprise Survey 2023, Ghana",
    "sample": {
        "establishments": 713,
        "variables": 355,
        "coverage_note": "Registered private-sector establishments with at least five employees in eligible non-agricultural sectors; not all informal or micro businesses.",
    },
    "weighted_indicators_percent": {
        "has_checking_or_savings_account": 90.79,
        "has_loan_or_line_of_credit": 21.88,
        "monitors_co2_emissions": 11.52,
        "adopted_energy_management_measures": 12.36,
        "experienced_extreme_weather_asset_damage": 9.49,
    },
    "exploratory_weighted_credit_access_comparison_percent": {
        "co2_monitoring_yes": 42.05,
        "co2_monitoring_no": 19.87,
        "energy_management_yes": 29.76,
        "energy_management_no": 21.05,
    },
    "interpretation_warning": "These are cross-sectional weighted associations, not causal effects. The green-practice subgroups are small and should be interpreted cautiously.",
}

app = FastAPI(
    title="Sustainable SME Finance Intelligence API",
    version="0.1.0",
    description=(
        "Research and demonstration API for financial inclusion and sustainable-business insights. "
        "Not a lending, eligibility, or credit-bureau service."
    ),
)

allowed = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "*").split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class AccessPredictionRequest(BaseModel):
    country: Literal["GHA", "NGA"] = Field(description="GHA for Ghana or NGA for Nigeria")
    female: Literal[1, 2] = Field(description="1 = female, 2 = male in Global Findex")
    age: int = Field(ge=15, le=100, description="Age in years")
    educ: Literal[1, 2, 3] = Field(description="1 = primary or less, 2 = secondary, 3 = tertiary or more")
    inc_q: Literal[1, 2, 3, 4, 5] = Field(description="Within-country household income quintile")
    emp_in: Literal[1, 2] = Field(description="1 = in workforce, 2 = out of workforce")
    urbanicity: Literal[1, 2] = Field(description="1 = rural, 2 = urban")
    internet_use: Literal[0, 1] = Field(description="0 = no, 1 = yes")


@app.get("/")
def root():
    return {
        "name": "Sustainable SME Finance Intelligence API",
        "status": "running",
        "endpoints": ["/health", "/insights", "/predict", "/docs"],
        "notice": "Research demonstration only; not for credit or lending decisions.",
    }


@app.get("/health")
def health():
    return {"status": "ok", "loaded_models": sorted(MODELS.keys())}


@app.get("/insights")
def insights():
    return {
        "global_findex": {
            "source": "World Bank Global Findex 2025 microdata; survey fieldwork 2024",
            "ghana_weighted_account_fin_yes_percent": 38.74,
            "nigeria_weighted_account_fin_yes_percent": 59.73,
            "note": "account_fin=0 combines No/Do not know/Refused in the source file.",
        },
        "ghana_enterprise_survey": WBES_INSIGHTS,
    }


@app.post("/predict")
def predict(payload: AccessPredictionRequest):
    model = MODELS.get(payload.country)
    if model is None:
        raise HTTPException(status_code=400, detail="Supported countries are GHA and NGA.")
    row = pd.DataFrame([{
        "female": payload.female,
        "age": payload.age,
        "educ": payload.educ,
        "inc_q": payload.inc_q,
        "emp_in": payload.emp_in,
        "urbanicity": payload.urbanicity,
        "internet_use": payload.internet_use,
    }])
    score = float(model.predict_proba(row)[0, 1])
    return {
        "country": payload.country,
        "estimated_account_ownership_score": round(score * 100, 1),
        "estimated_account_ownership_probability": round(score, 4),
        "target_definition": "Global Findex account_fin: Yes versus No/Do not know/Refused",
        "warning": (
            "This is a statistical estimate based on survey patterns. It is not a credit score, "
            "loan-approval decision, proof of eligibility, or a prediction of future repayment. "
            "Do not use it to deny services to an individual."
        ),
    }
