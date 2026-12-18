import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

from feature_extraction import extract_features
from rule_based_detector import calculate_risk


# Locate the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset"
DOC_DIR = BASE_DIR / "documentation"

DOC_DIR.mkdir(exist_ok=True)


# Extract consistent features from raw URLs
def prepare_features(data):

    records = []
    skipped = 0

    for _, row in data.iterrows():

        try:
            features = extract_features(str(row["URL"]))

            features["URL"] = row["URL"]
            features["ClassLabel"] = int(row["ClassLabel"])

            records.append(features)

        except ValueError:
            skipped += 1

    print("Processed URLs:", len(records))
    print("Skipped invalid URLs:", skipped)

    return pd.DataFrame(records)


# Load training data
print("\nPreparing training data...")

raw_train = pd.read_csv(
    DATASET_DIR / "raw_train_urls.csv"
)

train = prepare_features(raw_train)

train.to_csv(
    DATASET_DIR / "extracted_train.csv",
    index=False
)


# Select a threshold using training data only
thresholds = [30, 40, 50, 60, 70]

best_threshold = 50
best_f1 = -1

train_scores = train.apply(
    lambda row: calculate_risk(row)["score"],
    axis=1
)

print("\nTraining threshold evaluation:")

for threshold in thresholds:

    predictions = [
        0 if score >= threshold else 1
        for score in train_scores
    ]

    current_f1 = f1_score(
        train["ClassLabel"],
        predictions,
        pos_label=0,
        zero_division=0
    )

    print(
        "Threshold:", threshold,
        "| F1-score:", round(current_f1, 4)
    )

    if current_f1 > best_f1:
        best_f1 = current_f1
        best_threshold = threshold


print("\nSelected threshold:", best_threshold)


# Load and prepare testing data
print("\nPreparing testing data...")

raw_test = pd.read_csv(
    DATASET_DIR / "raw_test_urls.csv"
)

test = prepare_features(raw_test)

test.to_csv(
    DATASET_DIR / "extracted_test.csv",
    index=False
)


# Actual class labels
y_true = test["ClassLabel"]


# Generate Rule-Based predictions
y_pred = test.apply(
    lambda row: calculate_risk(
        row,
        threshold=best_threshold
    )["prediction"],
    axis=1
)


# Calculate performance metrics
accuracy = accuracy_score(y_true, y_pred)

precision = precision_score(
    y_true, y_pred,
    pos_label=0,
    zero_division=0
)

recall = recall_score(
    y_true, y_pred,
    pos_label=0,
    zero_division=0
)

f1 = f1_score(
    y_true, y_pred,
    pos_label=0,
    zero_division=0
)


# Display results
print("\n" + "=" * 50)
print("RULE-BASED PERFORMANCE RESULTS")
print("=" * 50)

print(f"Accuracy  : {accuracy * 100:.2f}%")
print(f"Precision : {precision * 100:.2f}%")
print(f"Recall    : {recall * 100:.2f}%")
print(f"F1-Score  : {f1 * 100:.2f}%")

print("\nClassification Report:")

print(classification_report(
    y_true,
    y_pred,
    labels=[0, 1],
    target_names=["Phishing", "Legitimate"],
    zero_division=0
))


# Confusion matrix
cm = confusion_matrix(
    y_true,
    y_pred,
    labels=[0, 1]
)

print("\nConfusion Matrix:")
print(cm)


# Save confusion matrix graph
plt.figure(figsize=(6, 5))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Phishing", "Legitimate"],
    yticklabels=["Phishing", "Legitimate"]
)

plt.title("Rule-Based Confusion Matrix")
plt.xlabel("Predicted Class")
plt.ylabel("Actual Class")
plt.tight_layout()

plt.savefig(
    DOC_DIR / "rule_based_confusion_matrix.png",
    dpi=300
)

plt.close()


# Save performance results
results = pd.DataFrame({
    "Model": ["Rule-Based"],
    "Accuracy": [accuracy],
    "Precision": [precision],
    "Recall": [recall],
    "F1-Score": [f1],
    "Threshold": [best_threshold],
    "Evaluated URLs": [len(test)]
})

results.to_csv(
    DOC_DIR / "rule_based_results.csv",
    index=False
)


# Save individual predictions
test["Rule_Based_Prediction"] = y_pred

test.to_csv(
    DOC_DIR / "rule_based_predictions.csv",
    index=False
)


# Save selected threshold
(DOC_DIR / "rule_threshold.txt").write_text(
    str(best_threshold),
    encoding="utf-8"
)

print("\nResults saved successfully!")