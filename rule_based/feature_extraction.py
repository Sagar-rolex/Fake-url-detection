import re
import ipaddress
from urllib.parse import urlparse


def extract_features(url):

    url = url.strip()

    if not url:
        raise ValueError("URL cannot be empty.")

    # Add a scheme for parsing if missing
    parsed_url = urlparse(
        url if "://" in url else "http://" + url
    )

    domain = parsed_url.hostname or ""
    path = parsed_url.path

    if not domain or parsed_url.scheme not in ("http", "https"):
        raise ValueError("Enter a valid HTTP or HTTPS URL.")

    if any(char.isspace() for char in url):
        raise ValueError("URL cannot contain spaces.")

    # Check whether hostname is an IP address
    try:
        ipaddress.ip_address(domain)
        has_ip_address = 1
    except ValueError:
        has_ip_address = 0

    # Count digits
    number_of_digits = sum(
        char.isdigit() for char in url
    )

    # Calculate percentage of numeric characters
    percentage_numeric_chars = (
        number_of_digits / len(url)
    ) * 100

    # Check suspicious file extensions
    suspicious_extensions = (
        ".exe", ".bat", ".cmd",
        ".scr", ".vbs", ".msi", ".ps1"
    )

    suspicious_file_extension = int(
        path.lower().endswith(suspicious_extensions)
    )

    # Store extracted features
    features = {
        "url_length": len(url),
        "has_ip_address": has_ip_address,
        "dot_count": url.count("."),
        "https_flag": int(parsed_url.scheme == "https"),
        "path_length": len(path),
        "number_of_digits": number_of_digits,
        "percentage_numeric_chars": percentage_numeric_chars,
        "suspicious_file_extension": suspicious_file_extension
    }

    return features


# Test feature extraction
if __name__ == "__main__":

    url = input("Enter a URL: ")

    try:
        features = extract_features(url)

        print("\nExtracted Features:")

        for name, value in features.items():
            print(name, ":", value)

    except ValueError as error:
        print("Error:", error)