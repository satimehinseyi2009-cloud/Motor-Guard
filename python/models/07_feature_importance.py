
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import joblib

# ==========================================
# MOTORGUARD - FEATURE IMPORTANCE
# ==========================================

print("\n========================================")
print("       MOTORGUARD FEATURE IMPORTANCE")
print("========================================")

# 1. Locate project
PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_ROOT / "results" / "models" / "xgboost.pkl"
DATA_PATH = PROJECT_ROOT / "dataset" / "processed" / "X_train.csv"
FIGURE_PATH = PROJECT_ROOT / "results" / "figures"

FIGURE_PATH.mkdir(parents=True, exist_ok=True)

# 2. Load model and training data
print("\nLoading trained XGBoost model...")

model = joblib.load(MODEL_PATH)
X_train = pd.read_csv(DATA_PATH)

# 3. Clean feature names for XGBoost
X_train.columns = [
    col.replace("[", "(").replace("]", ")")
    for col in X_train.columns
]

# 4. Extract feature importance
print("\nCalculating feature importance...")

importance = model.feature_importances_

importance_df = pd.DataFrame({
    "Feature": X_train.columns,
    "Importance": importance
})

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

print("\n--- FEATURE IMPORTANCE RANKING ---")
print(importance_df.to_string(index=False))

# 5. Visualise feature importance
plt.figure(figsize=(10, 6))

plt.barh(
    importance_df["Feature"],
    importance_df["Importance"]
)

plt.xlabel("Importance Score")
plt.ylabel("Machine Features")
plt.title("MotorGuard - XGBoost Feature Importance")

plt.gca().invert_yaxis()
plt.tight_layout()

# 6. Save figure and results
plt.savefig(
    FIGURE_PATH / "figure_10_feature_importance.png",
    dpi=300
)

importance_df.to_csv(
    FIGURE_PATH / "feature_importance.csv",
    index=False
)

print("\nFeature importance saved successfully!")
print("FIGURE 10 GENERATED!")
