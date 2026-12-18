from feature_extraction import extract_features

from pathlib import Path

threshold_file = (
    Path(__file__).resolve().parent.parent
    / "documentation"
    / "rule_threshold.txt"
)

DEFAULT_THRESHOLD = 50

if threshold_file.exists():
    DEFAULT_THRESHOLD = int(
        threshold_file.read_text().strip()
    )

def calculate_risk(features, threshold=50):

    score = 0
    reasons = []

    # Rule 1: IP address
    if features["has_ip_address"] == 1:
        score += 30
        reasons.append("URL contains an IP address.")

    # Rule 2: HTTPS
    if features["https_flag"] == 0:
        score += 20
        reasons.append("URL does not use HTTPS.")

    # Rule 3: URL length
    if features["url_length"] > 50:
        score += 10
        reasons.append("URL is unusually long.")

    # Rule 4: Dot count
    if features["dot_count"] > 5:
        score += 5
        reasons.append("URL contains too many dots.")

    # Rule 5: Number of digits
    if features["number_of_digits"] > 5:
        score += 10
        reasons.append("URL contains too many digits.")

    # Rule 6: Percentage of numeric characters
    if features["percentage_numeric_chars"] > 20:
        score += 10
        reasons.append("High percentage of numeric characters.")

    # Rule 7: Path length
    if features["path_length"] > 20:
        score += 5
        reasons.append("URL contains a long path.")

    # Rule 8: Suspicious file extension
    if features["suspicious_file_extension"] == 1:
        score += 10
        reasons.append("URL contains a suspicious file extension.")

    # Determine risk level
    if score >= threshold:
        risk_level = "High"
    elif score >= max(0, threshold - 20):
        risk_level = "Moderate"
    else:
        risk_level = "Low"

    # Determine classification
    if score >= threshold:
        prediction = 0
        result = "Likely Phishing"
    else:
        prediction = 1
        result = "Likely Legitimate"

    return {
        "score": score,
        "risk_level": risk_level,
        "prediction": prediction,
        "result": result,
        "reasons": reasons
    }


def detect_url(url, threshold=DEFAULT_THRESHOLD):

    features = extract_features(url)

    result = calculate_risk(features, threshold)

    result["url"] = url
    result["features"] = features

    return result


if __name__ == "__main__":

    print("=" * 45)
    print("RULE-BASED FAKE URL DETECTION")
    print("=" * 45)

    url = input("\nEnter URL: ")

    try:
        result = detect_url(url)

        print("\nDetection Result")
        print("-" * 45)

        print("URL:", result["url"])
        print("Classification:", result["result"])
        print("Risk Score:", result["score"], "/ 100")
        print("Risk Level:", result["risk_level"])

        print("\nReasons:")

        if result["reasons"]:
            for reason in result["reasons"]:
                print("-", reason)
        else:
            print("No suspicious rules triggered.")

        print("\nNote: This is a heuristic prediction,")
        print("not a guarantee that the URL is safe.")

    except ValueError as error:
        print("Error:", error)