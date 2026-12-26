
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib

print("\nMOTORGUARD - DATA SPLITTING AND SCALING")

PROJECT_ROOT = Path(__file__).resolve().parents[2]

data_path = PROJECT_ROOT / "dataset" / "processed" / "prepared_dataset.csv"
output_dir = PROJECT_ROOT / "dataset" / "processed"
output_dir.mkdir(parents=True, exist_ok=True)

# Load prepared dataset
df = pd.read_csv(data_path)

X = df.drop(columns=["Machine failure"])
y = df["Machine failure"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Scale numerical features only
numerical_features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

scaler = StandardScaler()

X_train = X_train.copy()
X_test = X_test.copy()

X_train[numerical_features] = scaler.fit_transform(
    X_train[numerical_features]
)

X_test[numerical_features] = scaler.transform(
    X_test[numerical_features]
)

# Save datasets
X_train.to_csv(output_dir / "X_train.csv", index=False)
X_test.to_csv(output_dir / "X_test.csv", index=False)
y_train.to_csv(output_dir / "y_train.csv", index=False)
y_test.to_csv(output_dir / "y_test.csv", index=False)

# Save scaler for future predictions
joblib.dump(scaler, output_dir / "scaler.pkl")

print("\nDATA SPLITTING AND SCALING COMPLETED!")
print("Training features:", X_train.shape)
print("Testing features:", X_test.shape)
print("Training targets:", y_train.shape)
print("Testing targets:", y_test.shape)
print("\nFiles saved successfully!")
