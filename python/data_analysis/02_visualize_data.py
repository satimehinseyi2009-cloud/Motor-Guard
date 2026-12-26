
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# MOTORGUARD - EXPLORATORY DATA ANALYSIS
# ==========================================

print("\n========================================")
print("       MOTORGUARD DATA VISUALIZATION")
print("========================================")

# 1. Locate project and dataset
PROJECT_ROOT = Path(__file__).resolve().parents[2]

data_path = PROJECT_ROOT / "dataset" / "raw" / "ai4i2020.csv"

# Create directory for saving figures
figures_dir = PROJECT_ROOT / "results" / "figures"
figures_dir.mkdir(parents=True, exist_ok=True)

# 2. Load dataset
df = pd.read_csv(data_path)

print("\nDataset loaded successfully!")

# 3. Select numerical operating features
features = [
    "Air temperature [K]",
    "Process temperature [K]",
    "Rotational speed [rpm]",
    "Torque [Nm]",
    "Tool wear [min]"
]

# Set visualisation style
sns.set_theme(style="whitegrid")

# ==========================================
# FIGURE 2: FEATURE DISTRIBUTIONS
# ==========================================
# ==========================================
# FIGURE 2: FEATURE DISTRIBUTIONS
# ==========================================

print("\nGenerating Figure 2...")

fig, axes = plt.subplots(2, 3, figsize=(15, 9))
axes = axes.flatten()

for i, feature in enumerate(features):
    print(f"Plotting: {feature}")

    sns.histplot(
        data=df,
        x=feature,
        bins=30,
        kde=False,
        ax=axes[i]
    )

    axes[i].set_title(feature)
    axes[i].set_ylabel("Frequency")

# Remove unused subplot
fig.delaxes(axes[5])

fig.suptitle(
    "Distribution of Machine Operating Features",
    fontsize=16
)

plt.tight_layout()

fig.savefig(
    figures_dir / "figure_2_feature_distributions.png",
    dpi=200,
    bbox_inches="tight"
)

plt.show()
plt.close(fig)

print("Figure 2 completed successfully!")
# ==========================================
# FIGURE 3: FEATURE COMPARISON BY FAILURE
# ==========================================

print("\nGenerating Figure 3...")

fig, axes = plt.subplots(2, 3, figsize=(15, 9))
axes = axes.flatten()

for i, feature in enumerate(features):

    sns.boxplot(
        data=df,
        x="Machine failure",
        y=feature,
        ax=axes[i]
    )

    axes[i].set_title(feature)
    axes[i].set_xlabel("Machine Failure (0 = Normal, 1 = Failure)")

fig.delaxes(axes[5])

fig.suptitle(
    "Operating Features by Machine Failure Status",
    fontsize=16
)

plt.tight_layout()

fig.savefig(
    figures_dir / "figure_3_failure_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close(fig)

# ==========================================
# FIGURE 4: CORRELATION HEATMAP
# ==========================================

print("\nGenerating Figure 4...")

# Exclude identifiers and failure-mode columns
correlation_columns = features + ["Machine failure"]

correlation_matrix = df[correlation_columns].corr()

plt.figure(figsize=(11, 8))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5,
    vmin=-1,
    vmax=1
)

plt.title(
    "Correlation Between Operating Features and Machine Failure",
    fontsize=14
)

plt.tight_layout()

plt.savefig(
    figures_dir / "figure_4_correlation_heatmap.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

# ==========================================
# COMPLETION
# ==========================================

print("\n========================================")
print("       VISUALIZATION COMPLETED")
print("========================================")

print("\nFigures saved in:")
print(figures_dir)

print("\nGenerated figures:")
print("1. Figure 2 - Feature Distributions")
print("2. Figure 3 - Failure Comparison")
print("3. Figure 4 - Correlation Heatmap")
