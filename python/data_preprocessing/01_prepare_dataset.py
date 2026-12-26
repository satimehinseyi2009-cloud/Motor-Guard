
from pathlib import Path
import pandas as pd

# ==========================================
# MOTORGUARD - DATA PREPROCESSING
# ==========================================

print("\nMOTORGUARD DATA PREPROCESSING")

PROJECT_ROOT = Path(__file__).resolve().parents[2]

data_path = PROJECT_ROOT / "dataset" / "raw" / "ai4i2020.csv"

output_dir = PROJECT_ROOT / "dataset" / "processed"
output_dir.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(data_path)

# Remove irrelevant identifiers and failure-mode indicators
drop_columns = [
    "UDI", "Product ID",
    "TWF", "HDF", "PWF", "OSF", "RNF"
]

df = df.drop(columns=drop_columns)

# Encode machine type
df = pd.get_dummies(df, columns=["Type"], drop_first=True, dtype=int)

# Separate features and target
X = df.drop(columns=["Machine failure"])
y = df["Machine failure"]

# Save prepared data
prepared_df = X.copy()
prepared_df["Machine failure"] = y

prepared_df.to_csv(output_dir / "prepared_dataset.csv", index=False)

print("\nPreprocessing completed!")
print("Features:", X.shape)
print("Target:", y.shape)
print("\nFeature columns:")
print(X.columns.tolist())
print("\nPrepared dataset saved to:", output_dir)
