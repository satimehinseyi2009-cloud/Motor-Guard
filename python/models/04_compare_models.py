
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
    average_precision_score,
    confusion_matrix,
    precision_recall_curve
)

# ==========================================
# MOTORGUARD - MODEL COMPARISON
# ==========================================

print("\n========================================")
print(" MOTORGUARD MODEL COMPARISON")
print("========================================")

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]

data_dir = PROJECT_ROOT / "dataset" / "processed"
model_dir = PROJECT_ROOT / "results" / "models"
figure_dir = PROJECT_ROOT / "results" / "figures"

figure_dir.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. LOAD TEST DATA
# ==========================================

X_test = pd.read_csv(data_dir / "X_test.csv")
y_test = pd.read_csv(data_dir / "y_test.csv").squeeze()

# Original features for Scikit-learn models
X_test_original = X_test.copy()

# Cleaned features for XGBoost
X_test_xgb = X_test.copy()

X_test_xgb.columns = (
    X_test_xgb.columns
    .str.replace("[", "(", regex=False)
    .str.replace("]", ")", regex=False)
)

# ==========================================
# 2. LOAD TRAINED MODELS
# ==========================================

models = {
    "Logistic Regression": joblib.load(
        model_dir / "logistic_regression.pkl"
    ),
    "Random Forest": joblib.load(
        model_dir / "random_forest.pkl"
    ),
    "XGBoost": joblib.load(
        model_dir / "xgboost.pkl"
    )
}

results = {}

# ==========================================
# 3. EVALUATE MODELS
# ==========================================

for name, model in models.items():

    print(f"\nEvaluating {name}...")

    # Select correct feature names
    if name == "XGBoost":
        X_input = X_test_xgb
    else:
        X_input = X_test_original

    # Predictions
    y_pred = model.predict(X_input)
    y_prob = model.predict_proba(X_input)[:, 1]

    # Calculate metrics
    results[name] = {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(
            y_test, y_pred, zero_division=0
        ),
        "recall": recall_score(
            y_test, y_pred, zero_division=0
        ),
        "f1": f1_score(
            y_test, y_pred, zero_division=0
        ),
        "average_precision": average_precision_score(
            y_test, y_prob
        ),
        "predictions": y_pred,
        "probabilities": y_prob
    }

# ==========================================
# 4. PERFORMANCE COMPARISON TABLE
# ==========================================

comparison = pd.DataFrame.from_dict(
    {
        name: {
            "Accuracy": values["accuracy"],
            "Precision": values["precision"],
            "Recall": values["recall"],
            "F1 Score": values["f1"],
            "Average Precision": values["average_precision"]
        }
        for name, values in results.items()
    },
    orient="index"
)

print("\n--- MODEL PERFORMANCE COMPARISON ---")
print(comparison.round(4))

# Save comparison table
comparison.to_csv(
    figure_dir / "model_performance_comparison.csv"
)

# ==========================================
# FIGURE 5: PERFORMANCE COMPARISON
# ==========================================

metrics = [
    "Accuracy",
    "Precision",
    "Recall",
    "F1 Score"
]

ax = comparison[metrics].plot(
    kind="bar",
    figsize=(12, 6)
)

plt.title("MotorGuard - Model Performance Comparison")
plt.ylabel("Score")
plt.xlabel("Machine Learning Models")
plt.ylim(0, 1.05)
plt.xticks(rotation=0)
plt.legend(loc="lower right")
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()

plt.savefig(
    figure_dir / "figure_5_model_comparison.png",
    dpi=300
)

plt.show()

# ==========================================
# FIGURE 6: CONFUSION MATRICES
# ==========================================

fig, axes = plt.subplots(1, 3, figsize=(16, 5))

for ax, (name, values) in zip(axes, results.items()):

    cm = confusion_matrix(
        y_test,
        values["predictions"]
    )

    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        ax=ax,
        cbar=False
    )

    ax.set_title(name)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")

    ax.set_xticklabels(["Normal", "Failure"])
    ax.set_yticklabels(["Normal", "Failure"])

plt.suptitle("MotorGuard - Confusion Matrix Comparison")
plt.tight_layout()

plt.savefig(
    figure_dir / "figure_6_confusion_matrices.png",
    dpi=300
)

plt.show()

# ==========================================
# FIGURE 7: PRECISION-RECALL CURVES
# ==========================================

plt.figure(figsize=(10, 7))

for name, values in results.items():

    precision, recall, thresholds = precision_recall_curve(
        y_test,
        values["probabilities"]
    )

    plt.plot(
        recall,
        precision,
        label=(
            f"{name} "
            f"(AP = {values['average_precision']:.3f})"
        )
    )

plt.title("MotorGuard - Precision-Recall Curves")
plt.xlabel("Recall")
plt.ylabel("Precision")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    figure_dir / "figure_7_precision_recall.png",
    dpi=300
)

plt.show()

# ==========================================
# COMPLETION
# ==========================================

print("\n========================================")
print("ALL COMPARISON FIGURES SAVED!")
print("========================================")

print("\nSaved files:")
print("1. figure_5_model_comparison.png")
print("2. figure_6_confusion_matrices.png")
print("3. figure_7_precision_recall.png")
print("4. model_performance_comparison.csv")

print("\nMODEL COMPARISON COMPLETED!")
