
from pathlib import Path
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score
)

# ==========================================
# MOTORGUARD - THRESHOLD OPTIMISATION
# ==========================================

print("\n========================================")
print(" MOTORGUARD THRESHOLD OPTIMISATION")
print("========================================")

PROJECT_ROOT = Path(__file__).resolve().parents[2]

data_dir = PROJECT_ROOT / "dataset" / "processed"
model_dir = PROJECT_ROOT / "results" / "models"
figure_dir = PROJECT_ROOT / "results" / "figures"

figure_dir.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. LOAD TRAINING DATA
# ==========================================

X_train = pd.read_csv(data_dir / "X_train.csv")
y_train = pd.read_csv(data_dir / "y_train.csv").squeeze()

# Clean feature names for XGBoost
X_train.columns = (
    X_train.columns
    .str.replace("[", "(", regex=False)
    .str.replace("]", ")", regex=False)
)

# ==========================================
# 2. CREATE VALIDATION SPLIT
# ==========================================

X_fit, X_val, y_fit, y_val = train_test_split(
    X_train,
    y_train,
    test_size=0.20,
    random_state=42,
    stratify=y_train
)

print("\nTraining samples:", len(X_fit))
print("Validation samples:", len(X_val))
print("Validation failures:", int(y_val.sum()))

# ==========================================
# 3. LOAD TRAINED XGBOOST MODEL
# ==========================================

model = joblib.load(model_dir / "xgboost.pkl")

# ==========================================
# 4. GENERATE VALIDATION PROBABILITIES
# ==========================================

print("\nGenerating validation predictions...")

# The saved model was trained on the original full
# training split. For a clean validation experiment,
# we train a separate model using only X_fit.

from xgboost import XGBClassifier

negative = (y_fit == 0).sum()
positive = (y_fit == 1).sum()

scale_weight = negative / positive

validation_model = XGBClassifier(
    n_estimators=300,
    max_depth=5,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    scale_pos_weight=scale_weight,
    eval_metric="logloss",
    random_state=42,
    n_jobs=-1
)

validation_model.fit(X_fit, y_fit)

y_prob = validation_model.predict_proba(X_val)[:, 1]

print("Validation predictions generated!")

# ==========================================
# 5. TEST DIFFERENT THRESHOLDS
# ==========================================

thresholds = [
    0.10, 0.15, 0.20, 0.25,
    0.30, 0.35, 0.40, 0.45,
    0.50, 0.55, 0.60, 0.65,
    0.70, 0.75, 0.80
]

results = []

for threshold in thresholds:

    y_pred = (y_prob >= threshold).astype(int)

    precision = precision_score(
        y_val, y_pred, zero_division=0
    )

    recall = recall_score(
        y_val, y_pred, zero_division=0
    )

    f1 = f1_score(
        y_val, y_pred, zero_division=0
    )

    results.append({
        "Threshold": threshold,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1
    })

comparison = pd.DataFrame(results)

print("\n--- THRESHOLD COMPARISON ---")
print(comparison.round(4).to_string(index=False))

# ==========================================
# 6. SELECT BEST THRESHOLD BY F1
# ==========================================

best_index = comparison["F1 Score"].idxmax()
best_row = comparison.loc[best_index]

best_threshold = float(best_row["Threshold"])

print("\n--- BEST F1 THRESHOLD ---")
print("Threshold:", best_threshold)
print("Precision:", round(best_row["Precision"], 4))
print("Recall:", round(best_row["Recall"], 4))
print("F1 Score:", round(best_row["F1 Score"], 4))

# ==========================================
# 7. FIGURE 8: THRESHOLD PERFORMANCE
# ==========================================

plt.figure(figsize=(10, 6))

plt.plot(
    comparison["Threshold"],
    comparison["Precision"],
    marker="o",
    label="Precision"
)

plt.plot(
    comparison["Threshold"],
    comparison["Recall"],
    marker="o",
    label="Recall"
)

plt.plot(
    comparison["Threshold"],
    comparison["F1 Score"],
    marker="o",
    label="F1 Score"
)

plt.axvline(
    best_threshold,
    linestyle="--",
    label=f"Best F1 threshold: {best_threshold}"
)

plt.title("MotorGuard - Threshold Performance")
plt.xlabel("Classification Threshold")
plt.ylabel("Score")
plt.ylim(0, 1.05)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    figure_dir / "figure_8_threshold_optimisation.png",
    dpi=300
)

plt.show()

# ==========================================
# 8. SAVE RESULTS
# ==========================================

comparison.to_csv(
    figure_dir / "threshold_comparison.csv",
    index=False
)

joblib.dump(
    best_threshold,
    model_dir / "best_threshold.pkl"
)

print("\nThreshold results saved successfully!")
print("Best threshold saved:", best_threshold)

print("\nTHRESHOLD OPTIMISATION COMPLETED!")
