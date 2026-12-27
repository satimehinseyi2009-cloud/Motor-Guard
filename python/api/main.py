
from pathlib import Path

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from pydantic import BaseModel, Field, EmailStr
from sqlalchemy.orm import Session

from python.api.database import (
    User,
    Prediction,
    get_db,
)

from python.api.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)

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
    THRESHOLD = threshold_data.get("best_threshold", 0.55)
else:
    THRESHOLD = float(threshold_data)


# ==========================================
# 2. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="MotorGuard API",
    description="AI-powered predictive maintenance system",
    version="2.0.0",
)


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
# 4. INPUT VALIDATION AND AUTH SCHEMAS
# ==========================================

class MachineData(BaseModel):

    air_temperature: float = Field(ge=250, le=350)
    process_temperature: float = Field(ge=250, le=400)

    rotational_speed: float = Field(gt=0, le=10000)
    torque: float = Field(ge=0, le=500)
    tool_wear: float = Field(ge=0, le=1000)

    machine_type: str = Field(pattern=r"^[LMH]$")


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str


# ==========================================
# 5. HELPER FUNCTIONS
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

    return input_data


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


def serialize_prediction(record):

    return {
        "id": record.id,
        "air_temperature": record.air_temperature,
        "process_temperature": record.process_temperature,
        "rotational_speed": record.rotational_speed,
        "torque": record.torque,
        "tool_wear": record.tool_wear,
        "machine_type": record.machine_type,
        "failure_probability": record.failure_probability,
        "failure_probability_percent": round(
            record.failure_probability * 100, 2
        ),
        "prediction": record.prediction,
        "status": record.status,
        "created_at": record.created_at.isoformat(),
    }


# ==========================================
# 6. HOME ROUTE
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to MotorGuard API",
        "version": "2.0.0",
        "status": "Running",
    }


# ==========================================
# 7. HEALTH CHECK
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
# 8. USER REGISTRATION
# ==========================================

@app.post("/auth/register", response_model=AuthResponse)
def register_user(
    data: RegisterRequest,
    db: Session = Depends(get_db),
):

    email = str(data.email).strip().lower()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        )

    user = User(
        email=email,
        hashed_password=hash_password(data.password),
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create account. Please try again.",
        )

    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email,
    }


# ==========================================
# 9. USER LOGIN
# ==========================================

@app.post("/auth/login", response_model=AuthResponse)
def login_user(
    data: LoginRequest,
    db: Session = Depends(get_db),
):

    email = str(data.email).strip().lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if not user or not verify_password(
        data.password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="This account has been disabled.",
        )

    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email,
    }


# ==========================================
# 10. GET CURRENT USER
# ==========================================

@app.get("/auth/me")
def get_my_account(
    current_user: User = Depends(get_current_user),
):

    return {
        "user_id": current_user.id,
        "email": current_user.email,
    }


# ==========================================
# 11. MACHINE FAILURE PREDICTION
# ==========================================

@app.post("/predict")
def predict_machine_failure(
    data: MachineData,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:

        input_data = prepare_input(data)

        expected_features = [
            "Air temperature (K)",
            "Process temperature (K)",
            "Rotational speed (rpm)",
            "Torque (Nm)",
            "Tool wear (min)",
            "Type_L",
            "Type_M",
        ]

        input_data = input_data[expected_features]

        probability = float(
            model.predict_proba(input_data)[0][1]
        )

        prediction = int(probability >= THRESHOLD)

        status = (
            "Potential Failure"
            if prediction == 1
            else "Normal Operation"
        )

        recommendation = get_recommendation(prediction)

        # Save prediction under the logged-in user.
        new_record = Prediction(
            user_id=current_user.id,
            air_temperature=data.air_temperature,
            process_temperature=data.process_temperature,
            rotational_speed=data.rotational_speed,
            torque=data.torque,
            tool_wear=data.tool_wear,
            machine_type=data.machine_type,
            failure_probability=probability,
            prediction=prediction,
            status=status,
        )

        db.add(new_record)
        db.commit()
        db.refresh(new_record)

        return {
            "id": new_record.id,
            "prediction": prediction,
            "status": status,
            "failure_probability": probability,
            "failure_probability_percent": round(
                probability * 100, 2
            ),
            "threshold": THRESHOLD,
            "recommendation": recommendation,
            "created_at": new_record.created_at.isoformat(),
        }

    except HTTPException:
        raise

    except Exception as error:

        db.rollback()

        print(f"Prediction error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Prediction failed. Please try again.",
        )


# ==========================================
# 12. GET LOGGED-IN USER'S PREDICTIONS
# ==========================================

@app.get("/predictions")
def get_predictions(
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    if limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 500.",
        )

    records = (
        db.query(Prediction)
        .filter(Prediction.user_id == current_user.id)
        .order_by(Prediction.created_at.desc())
        .limit(limit)
        .all()
    )

    return {
        "total_returned": len(records),
        "predictions": [
            serialize_prediction(record)
            for record in records
        ],
    }


# ==========================================
# 13. GET ONE USER-OWNED PREDICTION
# ==========================================

@app.get("/predictions/{prediction_id}")
def get_prediction(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    record = (
        db.query(Prediction)
        .filter(
            Prediction.id == prediction_id,
            Prediction.user_id == current_user.id,
        )
        .first()
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Prediction record not found.",
        )

    return serialize_prediction(record)


# ==========================================
# 14. DOWNLOAD INDIVIDUAL PDF REPORT
# ==========================================

@app.get("/reports/predictions/{prediction_id}/pdf")
def download_individual_report(
    prediction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    record = (
        db.query(Prediction)
        .filter(
            Prediction.id == prediction_id,
            Prediction.user_id == current_user.id,
        )
        .first()
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Prediction record not found.",
        )

    try:

        pdf_file = generate_individual_report(record)

        return StreamingResponse(
            iter([pdf_file]),
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="MotorGuard_Assessment_{prediction_id}.pdf"'
                )
            },
        )

    except Exception as error:

        print(f"Individual report error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Could not generate assessment report.",
        )


# ==========================================
# 15. DOWNLOAD USER'S HISTORICAL PDF REPORT
# ==========================================

@app.get("/reports/history/pdf")
def download_historical_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    records = (
        db.query(Prediction)
        .filter(Prediction.user_id == current_user.id)
        .order_by(Prediction.created_at.desc())
        .all()
    )

    if not records:
        raise HTTPException(
            status_code=404,
            detail="There are no prediction records to include in the report.",
        )

    try:

        pdf_file = generate_historical_report(records)

        return StreamingResponse(
            iter([pdf_file]),
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    'attachment; filename="MotorGuard_Historical_Report.pdf"'
                )
            },
        )

    except Exception as error:

        print(f"Historical report error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Could not generate historical report.",
        )
