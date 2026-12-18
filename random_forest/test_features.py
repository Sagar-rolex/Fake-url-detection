from feature_extraction_rf import extract_rf_features

urls = [
    "google.com",

    "https://www.google.com",

    "https://www.google.com/?zx=1796368184907",

    "https://www.google.com/search?q=python",

    "https://www.amazon.in",

    "http://192.0.2.123/login123456789/verify.exe"
]

for url in urls:

    print("\n" + "=" * 60)

    print("URL:", url)

    features = extract_rf_features(url)

    for name, value in features.items():

        if isinstance(value, float):
            value = round(value, 2)

        print(name, ":", value)

    print("Total Features:", len(features))