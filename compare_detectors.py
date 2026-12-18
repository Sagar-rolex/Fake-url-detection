import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

sys.path.insert(
    0,
    str(BASE_DIR / "rule_based")
)

sys.path.insert(
    0,
    str(BASE_DIR / "ml")
)

from rule_based_detector import detect_url
from ml_detector import predict_url


print("=" * 55)
print("COMPARATIVE FAKE URL DETECTION SYSTEM")
print("=" * 55)

url = input("\nEnter URL: ")

try:

    rule_result = detect_url(url)
    ml_result = predict_url(url)

    print("\nRULE-BASED DETECTION")
    print("-" * 40)

    print("Classification:", rule_result["result"])
    print("Risk Score:", rule_result["score"], "/ 100")
    print("Risk Level:", rule_result["risk_level"])

    print("\nReasons:")

    if rule_result["reasons"]:
        for reason in rule_result["reasons"]:
            print("-", reason)
    else:
        print("No suspicious rules triggered.")

    print("\nMACHINE LEARNING DETECTION")
    print("-" * 40)

    print("Classification:", ml_result["result"])

    print(
        "Model Confidence:",
        ml_result["confidence"],
        "%"
    )

    print("\nCOMPARISON")
    print("-" * 40)

    if rule_result["prediction"] == ml_result["prediction"]:
        print("Both approaches agree.")
    else:
        print("The approaches disagree.")

    print("\nPredictions do not guarantee URL safety.")

except ValueError as error:

    print("Error:", error)