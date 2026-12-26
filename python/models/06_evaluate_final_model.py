
from pathlib import Path
import joblib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    average_precision_score
)

# ==========================================
# MOTORGUARD - FINAL MODEL EVALUATION
# ==========================================

print("\n========================================")
print(" MOTORGUARD FINAL MODEL EVALUATION")
print("========================================")

PROJECT_ROOT = Path(__file__).resolve().parents[2]

data_dir = PROJECT_ROOT / "dataset" / "processed"
model_dir = PROJECT_ROOT / "results" / "models"
figure_dir = PROJECT_ROOT / "results" / "figures"

# ==========================================
# 1. LOAD TEST DATA
# ==========================================

X_test = pd.read_csv(data_dir / "X_test.csv")
y_test = pd.read_csv(data_dir / "y_test.csv").squeeze()

# Clean feature names for XGBoost
X_test.columns = (
    X_test.columns
    .str.replace("[", "(", regex=False)
    .str.replace("]", ")", regex=False)
)

# ==========================================
# 2. LOAD MODEL AND THRESHOLD
# ==========================================

model = joblib.load(model_dir / "xgboost.pkl")
threshold = joblib.load(model_dir / "best_threshold.pkl")

print("\nSelected threshold:", threshold)

# ==========================================
# 3. GENERATE PREDICTIONS
# ==========================================

y_prob = model.predict_proba(X_test)[:, 1]

# Default threshold
y_pred_default = (y_prob >= 0.50).astype(int)

# Optimised threshold
y_pred_optimised = (y_prob >= threshold).astype(int)

# ==========================================
# 4. EVALUATE BOTH THRESHOLDS
# ==========================================

def evaluate_model(y_true, predictions):

    return {
        "Accuracy": accuracy_score(y_true, predictions),
        "Precision": precision_score(
            y_true, predictions, zero_division=0
        ),
        "Recall": recall_score(
            y_true, predictions, zero_division=0
        ),
        "F1 Score": f1_score(
            y_true, predictions, zero_division=0
        )
    }

default_results = evaluate_model(y_test, y_pred_default)
optimised_results = evaluate_model(y_test, y_pred_optimised)

comparison = pd.DataFrame(
    [default_results, optimised_results],
    index=["Default (0.50)", f"Optimised ({threshold:.2f})"]
)

print("\n--- TEST PERFORMANCE COMPARISON ---")
print(comparison.round(4))

print("\n--- OPTIMISED THRESHOLD CLASSIFICATION REPORT ---")
print(
    classification_report(
        y_test,
        y_pred_optimised,
        zero_division=0
    )
)

print("\n--- OPTIMISED THRESHOLD CONFUSION MATRIX ---")
cm = confusion_matrix(y_test, y_pred_optimised)
print(cm)

print("\nAverage Precision:", round(
    average_precision_score(y_test, y_prob), 4
))

# ==========================================
# 5. FIGURE 9: OPTIMISED CONFUSION MATRIX
# ==========================================

plt.figure(figsize=(7, 6))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    cbar=False,
    xticklabels=["Normal", "Failure"],
    yticklabels=["Normal", "Failure"]
)

plt.title(f"MotorGuard - XGBoost (Threshold {threshold:.2f})")
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.tight_layout()

plt.savefig(
    figure_dir / "figure_9_final_confusion_matrix.png",
    dpi=300
)

plt.show()

# ==========================================
# 6. SAVE RESULTS
# ==========================================

comparison.to_csv(
    figure_dir / "final_threshold_evaluation.csv"
)

print("\nFinal evaluation saved successfully!")
print("\nFINAL MODEL EVALUATION COMPLETED!")
