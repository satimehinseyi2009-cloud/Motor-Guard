
from pathlib import Path
import pandas as pd
import numpy as np

# ==========================================
# MOTORGUARD - DATASET INSPECTION
# ==========================================

print("\n========================================")
print("       MOTORGUARD DATA INSPECTION")
print("========================================")

# 1. Locate the project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 2. Locate the dataset
data_path = PROJECT_ROOT / "dataset" / "raw" / "ai4i2020.csv"

print("\nChecking dataset location...")

if not data_path.exists():
    print("\nERROR: Dataset file was not found.")
    print(f"Expected location: {data_path}")
    print("\nMake sure ai4i2020.csv is inside:")
    print("MotorGuard/dataset/raw/")
    raise FileNotFoundError("Could not locate ai4i2020.csv")

print("Dataset found successfully!")

# 3. Load the dataset
df = pd.read_csv(data_path)

# 4. Display the first five records
print("\n--- FIRST FIVE RECORDS ---")
print(df.head())

# 5. Display dataset dimensions
print("\n--- DATASET SHAPE ---")
print(f"Number of rows: {df.shape[0]}")
print(f"Number of columns: {df.shape[1]}")

# 6. Display column names
print("\n--- COLUMN NAMES ---")
for column in df.columns:
    print(column)

# 7. Display dataset information
print("\n--- DATASET INFORMATION ---")
df.info()

# 8. Statistical summary
print("\n--- STATISTICAL SUMMARY ---")
print(df.describe())

# 9. Check for missing values
print("\n--- MISSING VALUES ---")
missing_values = df.isnull().sum()
print(missing_values)

total_missing = missing_values.sum()
print(f"\nTotal missing values: {total_missing}")

# 10. Check for duplicate records
print("\n--- DUPLICATE RECORDS ---")
duplicates = df.duplicated().sum()
print(f"Number of duplicate rows: {duplicates}")

# 11. Analyse machine failure distribution
print("\n--- MACHINE FAILURE DISTRIBUTION ---")

if "Machine failure" in df.columns:
    failure_counts = df["Machine failure"].value_counts().sort_index()
    print(failure_counts)

    print("\nFailure percentages:")
    failure_percentages = df["Machine failure"].value_counts(
        normalize=True
    ).sort_index() * 100

    print(failure_percentages.round(2))

    print("\nInterpretation:")
    print(f"Normal machine observations: {failure_counts.get(0, 0)}")
    print(f"Machine failure observations: {failure_counts.get(1, 0)}")
else:
    print("ERROR: 'Machine failure' column was not found.")

# 12. Check dataset data types
print("\n--- DATA TYPES ---")
print(df.dtypes)

# 13. Final summary
print("\n========================================")
print("       INSPECTION SUMMARY")
print("========================================")
print(f"Dataset rows: {df.shape[0]}")
print(f"Dataset columns: {df.shape[1]}")
print(f"Missing values: {total_missing}")
print(f"Duplicate rows: {duplicates}")

print("\nDataset inspection completed successfully!")
print("========================================")
