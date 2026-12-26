
from pathlib import Path
import pandas as pd
import joblib

# ==========================================
# MOTORGUARD - MACHINE FAILURE PREDICTION
# ==========================================

print("\n========================================")
print("       MOTORGUARD PREDICTION SYSTEM")
print("========================================")

# 1. Locate project files
PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_ROOT / "results" / "models" / "xgboost.pkl"
SCALER_PATH = PROJECT_ROOT / "dataset" / "processed" / "scaler.pkl"
THRESHOLD_PATH = PROJECT_ROOT / "results" / "models" / "best_threshold.pkl"

# 2. Load trained components
model = joblib.load(MODEL_PATH)
scaler = joblib.load(SCALER_PATH)
threshold = joblib.load(THRESHOLD_PATH)

# 3. Collect machine measurements
print("\nEnter machine operating measurements:\n")

air_temp = float(input("Air temperature (K): "))
process_temp = float(input("Process temperature (K): "))
rotational_speed = float(input("Rotational speed (rpm): "))
torque = float(input("Torque (Nm): "))
tool_wear = float(input("Tool wear (min): "))

machine_type = input("Machine type (L, M, or H): ").strip().upper()

if machine_type not in ["L", "M", "H"]:
    raise ValueError("Machine type must be L, M, or H.")

# 4. Prepare input features
input_data = pd.DataFrame([{
    "Air temperature [K]": air_temp,
    "Process temperature [K]": process_temp,
    "Rotational speed [rpm]": rotational_speed,
    "Torque [Nm]": torque,
    "Tool wear [min]": tool_wear,
    "Type_L": int(machine_type == "L"),
    "Type_M": int(machine_type == "M")
}])

# 5. Scale numerical features
numeric_features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

input_data[numeric_features] = scaler.transform(
    input_data[numeric_features]
)

# 6. Clean feature names for XGBoost
input_data.columns = [
    col.replace("[", "(").replace("]", ")")
    for col in input_data.columns
]

# 7. Predict failure probability
probability = model.predict_proba(input_data)[0][1]

prediction = int(probability >= threshold)

# 8. Display results
print("\n========================================")
print("          PREDICTION RESULT")
print("========================================")

print(f"\nFailure probability: {probability * 100:.2f}%")
print(f"Decision threshold: {threshold:.2f}")

if prediction == 1:
    print("\nWARNING: POTENTIAL MACHINE FAILURE")
    print("Recommended action: Inspect the machine.")
else:
    print("\nNORMAL OPERATION")
    print("No failure detected by the model.")

print("\n========================================")
