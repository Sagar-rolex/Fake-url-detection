import sys
import joblib
import pandas as pd

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(BASE_DIR / "rule_based")
)

from feature_extraction import extract_features


# Load trained model
model = joblib.load(
    BASE_DIR / "ml" / "decision_tree_model.pkl"
)

# Load feature column order
feature_columns = joblib.load(
    BASE_DIR / "ml" / "feature_columns.pkl"
)


def predict_url(url):

    # Extract URL features
    features = extract_features(url)

    # Convert features into a DataFrame
    input_data = pd.DataFrame(
        [features],
        columns=feature_columns
    )

    # Generate prediction
    prediction = int(
        model.predict(input_data)[0]
    )

    # Get model probability estimate
    probabilities = model.predict_proba(
        input_data
    )[0]

    class_index = list(
        model.classes_
    ).index(prediction)

    confidence = float(
        probabilities[class_index] * 100
    )

    if prediction == 0:
        result = "Likely Phishing"
    else:
        result = "Likely Legitimate"

    return {
        "url": url,
        "prediction": prediction,
        "result": result,
        "confidence": round(confidence, 2),
        "features": features
    }


if __name__ == "__main__":

    print("=" * 45)
    print("MACHINE LEARNING URL DETECTOR")
    print("=" * 45)

    url = input("\nEnter URL: ")

    try:

        result = predict_url(url)

        print("\nDetection Result")
        print("-" * 45)

        print("URL:", result["url"])
        print("Classification:", result["result"])

        print(
            "Model Confidence:",
            result["confidence"],
            "%"
        )

        print(
            "\nNote: Prediction does not guarantee URL safety."
        )

    except ValueError as error:

        print("Error:", error)