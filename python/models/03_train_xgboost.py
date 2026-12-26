
from pathlib import Path
import pandas as pd
import joblib

from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    average_precision_score
)

print("\n========================================")
print(" MOTORGUARD - XGBOOST")
print("========================================")

PROJECT_ROOT = Path(__file__).resolve().parents[2]

data_dir = PROJECT_ROOT / "dataset" / "processed"
model_dir = PROJECT_ROOT / "results" / "models"
model_dir.mkdir(parents=True, exist_ok=True)

# Load datasets
X_train = pd.read_csv(data_dir / "X_train.csv")
X_test = pd.read_csv(data_dir / "X_test.csv")
y_train = pd.read_csv(data_dir / "y_train.csv").squeeze()
y_test = pd.read_csv(data_dir / "y_test.csv").squeeze()

# Clean feature names for XGBoost compatibility
X_train.columns = (
    X_train.columns
    .str.replace("[", "(", regex=False)
    .str.replace("]", ")", regex=False)
)

X_test.columns = (
    X_test.columns
    .str.replace("[", "(", regex=False)
    .str.replace("]", ")", regex=False)
)

# Calculate class imbalance weight
negative = (y_train == 0).sum()
positive = (y_train == 1).sum()

scale_weight = negative / positive

print("\nClass imbalance weight:", round(scale_weight, 2))

# Initialize XGBoost
model = XGBClassifier(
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

# Train
print("\nTraining XGBoost...")
model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

# Evaluate
print("\n--- MODEL PERFORMANCE ---")

print("Accuracy:", round(accuracy_score(y_test, y_pred), 4))
print("Precision:", round(precision_score(y_test, y_pred, zero_division=0), 4))
print("Recall:", round(recall_score(y_test, y_pred, zero_division=0), 4))
print("F1 Score:", round(f1_score(y_test, y_pred, zero_division=0), 4))
print("Average Precision:", round(average_precision_score(y_test, y_prob), 4))

print("\n--- CLASSIFICATION REPORT ---")
print(classification_report(y_test, y_pred, zero_division=0))

print("\n--- CONFUSION MATRIX ---")
print(confusion_matrix(y_test, y_pred))

# Save model
joblib.dump(model, model_dir / "xgboost.pkl")

print("\nXGBoost saved successfully!")
print("\nTRAINING COMPLETED!")
