
from pathlib import Path
from datetime import datetime, timezone
from types import SimpleNamespace
from python.api.storage_routes import router as storage_router

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from firebase_admin import db

from python.api.auth import get_current_user, get_firebase_app

from python.api.report_generator import (
    generate_individual_report,
    generate_historical_report,
)


# ==========================================
# 1. PROJECT PATHS AND MODEL LOADING
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_ROOT / "results" / "models" / "xgboost.pkl"
SCALER_PATH = PROJECT_ROOT / "dataset" / "processed" / "scaler.pkl"
THRESHOLD_PATH = PROJECT_ROOT / "results" / "models" / "best_threshold.pkl"

model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)

threshold_data = joblib.load(THRESHOLD_PATH)

if isinstance(threshold_data, dict):
    THRESHOLD = float(threshold_data.get("best_threshold", 0.55))
else:
    THRESHOLD = float(threshold_data)


# ==========================================
# 2. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="MotorGuard API",
    description="AI-powered predictive maintenance system",
    version="3.0.0",
)

app.include_router(storage_router)

# ==========================================
# 3. CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://motor-guard-seyi16.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# 4. FIREBASE DATABASE HELPERS
# ==========================================

def get_user_predictions_reference(uid: str):
    """
    Return the authenticated user's prediction history location.
    """

    get_firebase_app()

    return db.reference(f"users/{uid}/predictions")


def get_prediction_datetime(value):
    if not value:
        return datetime.now(timezone.utc)

    try:
        parsed = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed

    except (ValueError, TypeError):
        return datetime.now(timezone.utc)


def prediction_to_object(record):
    """
    Convert a Firebase JSON record into an object compatible
    with the existing PDF report generator.
    """

    return SimpleNamespace(
        id=record.get("id"),
        air_temperature=float(record.get("air_temperature", 0)),
        process_temperature=float(record.get("process_temperature", 0)),
        rotational_speed=float(record.get("rotational_speed", 0)),
        torque=float(record.get("torque", 0)),
        tool_wear=float(record.get("tool_wear", 0)),
        machine_type=record.get("machine_type", ""),
        failure_probability=float(record.get("failure_probability", 0)),
        prediction=int(record.get("prediction", 0)),
        status=record.get("status", ""),
        created_at=get_prediction_datetime(record.get("created_at")),
    )


def serialize_prediction(record):
    created_at = get_prediction_datetime(record.get("created_at"))

    probability = float(record.get("failure_probability", 0))

    return {
        "id": record.get("id"),
        "air_temperature": record.get("air_temperature"),
        "process_temperature": record.get("process_temperature"),
        "rotational_speed": record.get("rotational_speed"),
        "torque": record.get("torque"),
        "tool_wear": record.get("tool_wear"),
        "machine_type": record.get("machine_type"),
        "failure_probability": probability,
        "failure_probability_percent": round(probability * 100, 2),
        "prediction": record.get("prediction"),
        "status": record.get("status"),
        "created_at": created_at.isoformat(),
    }


def get_user_prediction_records(uid: str):
    reference = get_user_predictions_reference(uid)
    records = reference.get()

    if not records:
        return []

    result = []

    for key, value in records.items():
        if isinstance(value, dict):
            item = dict(value)
            item["id"] = key
            result.append(item)

    result.sort(
        key=lambda item: item.get("created_at", ""),
        reverse=True,
    )

    return result


# ==========================================
# 5. INPUT VALIDATION
# ==========================================

class MachineData(BaseModel):
    air_temperature: float = Field(ge=250, le=350)
    process_temperature: float = Field(ge=250, le=400)

    rotational_speed: float = Field(gt=0, le=10000)
    torque: float = Field(ge=0, le=500)
    tool_wear: float = Field(ge=0, le=1000)

    machine_type: str = Field(pattern=r"^[LMH]$")


# ==========================================
# 6. MODEL HELPER FUNCTIONS
# ==========================================

def prepare_input(data: MachineData):

    numerical_values = pd.DataFrame(
        [[
            data.air_temperature,
            data.process_temperature,
            data.rotational_speed,
            data.torque,
            data.tool_wear,
        ]],
        columns=[
            "Air temperature [K]",
            "Process temperature [K]",
            "Rotational speed [rpm]",
            "Torque [Nm]",
            "Tool wear [min]",
        ],
    )

    scaled_values = scaler.transform(numerical_values)

    input_data = pd.DataFrame(
        scaled_values,
        columns=[
            "Air temperature (K)",
            "Process temperature (K)",
            "Rotational speed (rpm)",
            "Torque (Nm)",
            "Tool wear (min)",
        ],
    )

    input_data["Type_L"] = 1 if data.machine_type == "L" else 0
    input_data["Type_M"] = 1 if data.machine_type == "M" else 0

    expected_features = [
        "Air temperature (K)",
        "Process temperature (K)",
        "Rotational speed (rpm)",
        "Torque (Nm)",
        "Tool wear (min)",
        "Type_L",
        "Type_M",
    ]

    return input_data[expected_features]


def get_recommendation(prediction):

    if prediction == 1:
        return (
            "Potential failure detected. Inspect the machine, "
            "check operating conditions, and schedule maintenance."
        )

    return (
        "Machine is operating within the model's normal range. "
        "Continue routine monitoring and scheduled maintenance."
    )


# ==========================================
# 7. HOME ROUTE
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to MotorGuard API",
        "version": "3.0.0",
        "status": "Running",
        "database": "Firebase Realtime Database",
        "authentication": "Firebase Authentication",
    }


# ==========================================
# 8. HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "scaler_loaded": scaler is not None,
        "threshold": THRESHOLD,
    }


# ==========================================
# 9. GET CURRENT FIREBASE USER
# ==========================================

@app.get("/auth/me")
def get_my_account(
    current_user: dict = Depends(get_current_user),
):

    return {
        "user_id": current_user["uid"],
        "email": current_user.get("email"),
    }


# ==========================================
# 10. MACHINE FAILURE PREDICTION
# ==========================================

@app.post("/predict")
def predict_machine_failure(
    data: MachineData,
    current_user: dict = Depends(get_current_user),
):

    try:

        uid = current_user["uid"]

        input_data = prepare_input(data)

        probability = float(
            model.predict_proba(input_data)[0][1]
        )

        prediction = int(probability >= THRESHOLD)

        prediction_status = (
            "Potential Failure"
            if prediction == 1
            else "Normal Operation"
        )

        recommendation = get_recommendation(prediction)

        created_at = datetime.now(timezone.utc).isoformat()

        # Create a unique Firebase record.
        reference = get_user_predictions_reference(uid).push()

        record = {
            "id": reference.key,
            "air_temperature": data.air_temperature,
            "process_temperature": data.process_temperature,
            "rotational_speed": data.rotational_speed,
            "torque": data.torque,
            "tool_wear": data.tool_wear,
            "machine_type": data.machine_type,
            "failure_probability": probability,
            "prediction": prediction,
            "status": prediction_status,
            "created_at": created_at,
        }

        reference.set(record)

        return {
            "id": reference.key,
            "prediction": prediction,
            "status": prediction_status,
            "failure_probability": probability,
            "failure_probability_percent": round(
                probability * 100, 2
            ),
            "threshold": THRESHOLD,
            "recommendation": recommendation,
            "created_at": created_at,
        }

    except HTTPException:
        raise

    except Exception as error:

        print(f"Prediction error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Prediction failed. Please try again.",
        )


# ==========================================
# 11. GET LOGGED-IN USER'S PREDICTIONS
# ==========================================

@app.get("/predictions")
def get_predictions(
    limit: int = 100,
    current_user: dict = Depends(get_current_user),
):

    if limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 500.",
        )

    try:

        records = get_user_prediction_records(
            current_user["uid"]
        )

        records = records[:limit]

        return {
            "total_returned": len(records),
            "predictions": [
                serialize_prediction(record)
                for record in records
            ],
        }

    except Exception as error:

        print(f"History retrieval error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve prediction history.",
        )


# ==========================================
# 12. GET ONE USER-OWNED PREDICTION
# ==========================================

@app.get("/predictions/{prediction_id}")
def get_prediction(
    prediction_id: str,
    current_user: dict = Depends(get_current_user),
):

    try:

        reference = get_user_predictions_reference(
            current_user["uid"]
        )

        record = reference.child(prediction_id).get()

        if not record:
            raise HTTPException(
                status_code=404,
                detail="Prediction record not found.",
            )

        record["id"] = prediction_id

        return serialize_prediction(record)

    except HTTPException:
        raise

    except Exception as error:

        print(f"Prediction retrieval error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve prediction.",
        )


# ==========================================
# 13. DOWNLOAD INDIVIDUAL PDF REPORT
# ==========================================

@app.get("/reports/predictions/{prediction_id}/pdf")
def download_individual_report(
    prediction_id: str,
    current_user: dict = Depends(get_current_user),
):

    try:

        reference = get_user_predictions_reference(
            current_user["uid"]
        )

        record = reference.child(prediction_id).get()

        if not record:
            raise HTTPException(
                status_code=404,
                detail="Prediction record not found.",
            )

        record["id"] = prediction_id

        report_record = prediction_to_object(record)

        pdf_file = generate_individual_report(report_record)

        return StreamingResponse(
            iter([pdf_file]),
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="MotorGuard_Assessment_{prediction_id}.pdf"'
                )
            },
        )

    except HTTPException:
        raise

    except Exception as error:

        print(f"Individual report error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Could not generate assessment report.",
        )


# ==========================================
# 14. DOWNLOAD USER'S HISTORICAL PDF REPORT
# ==========================================

@app.get("/reports/history/pdf")
def download_historical_report(
    current_user: dict = Depends(get_current_user),
):

    try:

        records = get_user_prediction_records(
            current_user["uid"]
        )

        if not records:
            raise HTTPException(
                status_code=404,
                detail="There are no prediction records to include in the report.",
            )

        report_records = [
            prediction_to_object(record)
            for record in records
        ]

        pdf_file = generate_historical_report(report_records)

        return StreamingResponse(
            iter([pdf_file]),
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    'attachment; filename="MotorGuard_Historical_Report.pdf"'
                )
            },
        )

    except HTTPException:
        raise

    except Exception as error:

        print(f"Historical report error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Could not generate historical report.",
        )
