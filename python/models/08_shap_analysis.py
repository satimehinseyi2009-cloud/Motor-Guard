
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import joblib
import shap

# ==========================================
# MOTORGUARD - SHAP ANALYSIS
# ==========================================

print("\n========================================")
print("          MOTORGUARD SHAP ANALYSIS")
print("========================================")

# 1. Locate project files
PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_ROOT / "results" / "models" / "xgboost.pkl"
DATA_PATH = PROJECT_ROOT / "dataset" / "processed" / "X_test.csv"
FIGURE_PATH = PROJECT_ROOT / "results" / "figures"

FIGURE_PATH.mkdir(parents=True, exist_ok=True)

# 2. Load model and test data
print("\nLoading model and test data...")

model = joblib.load(MODEL_PATH)
X_test = pd.read_csv(DATA_PATH)

# 3. Clean feature names
X_test.columns = [
    col.replace("[", "(").replace("]", ")")
    for col in X_test.columns
]

# 4. Use a sample for SHAP analysis
X_sample = X_test.sample(
    n=min(500, len(X_test)),
    random_state=42
)

# 5. Calculate SHAP values
print("\nCalculating SHAP values...")

explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_sample)

# 6. Generate global feature importance plot
print("\nGenerating SHAP summary plot...")

shap.summary_plot(
    shap_values,
    X_sample,
    show=False
)

plt.title("MotorGuard - SHAP Feature Importance")
plt.tight_layout()

plt.savefig(
    FIGURE_PATH / "figure_11_shap_summary.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# 7. Generate feature impact bar plot
print("\nGenerating SHAP bar plot...")

shap.summary_plot(
    shap_values,
    X_sample,
    plot_type="bar",
    show=False
)

plt.title("MotorGuard - Mean SHAP Importance")
plt.tight_layout()

plt.savefig(
    FIGURE_PATH / "figure_12_shap_bar.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nSHAP ANALYSIS COMPLETED!")
print("Figure 11 and Figure 12 generated successfully.")
