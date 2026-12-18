from rule_based_detector import detect_url


sample_urls = [
    "https://www.google.com",
    "https://www.amazon.in",
    "https://www.microsoft.com",
    "https://www.github.com",
    "https://www.wikipedia.org",
    "http://192.0.2.123/login123456789/verify.exe",
    "http://198.51.100.123/account123456789/update",
    "http://203.0.113.123/download123456789.exe",
    "http://login123456789.example.com/verify-account",
    "https://secure-login.example.com"
]


print("=" * 60)
print("RULE-BASED DETECTOR TESTING")
print("=" * 60)


for url in sample_urls:

    try:
        result = detect_url(url)

        print("\nURL:", url)
        print("Prediction:", result["result"])
        print("Risk Score:", result["score"])
        print("Risk Level:", result["risk_level"])
        print("-" * 60)

    except ValueError as error:
        print("Error:", error)