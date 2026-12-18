
import joblib
import pandas as pd

from pathlib import Path

from feature_extraction_rf import extract_rf_features


BASE_DIR = Path(__file__).resolve().parent


model = joblib.load(
    BASE_DIR / "random_forest_model.pkl"
)

feature_columns = joblib.load(
    BASE_DIR / "rf_feature_columns.pkl"
)


def predict_rf_url(url):

    features = extract_rf_features(url)

    input_data = pd.DataFrame(
        [features],
        columns=feature_columns
    )

    prediction = int(
        model.predict(input_data)[0]
    )

    probabilities = model.predict_proba(
        input_data
    )[0]

    class_index = list(
        model.classes_
    ).index(prediction)

    confidence = round(
        float(probabilities[class_index]) * 100,
        2
    )

    result = (
        "Likely Phishing"
        if prediction == 0
        else "Likely Legitimate"
    )

    return {
        "url": url,
        "prediction": prediction,
        "result": result,
        "confidence": confidence,
        "features": features
    }


if __name__ == "__main__":

    url = input("Enter URL: ")

    try:

        result = predict_rf_url(url)

        print("\nRandom Forest Result")

        print("URL:", result["url"])

        print("Prediction:", result["result"])

        print(
            "Model Confidence:",
            result["confidence"],
            "%"
        )

    except ValueError as error:

        print("Error:", error)
