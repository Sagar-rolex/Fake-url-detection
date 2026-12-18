
import re
import math
import ipaddress

from collections import Counter
from urllib.parse import urlparse, parse_qsl


def calculate_entropy(text):

    if not text:
        return 0

    counts = Counter(text)
    length = len(text)

    return -sum(
        (count / length) *
        math.log2(count / length)
        for count in counts.values()
    )


def extract_rf_features(url):

    url = url.strip()

    if not url:
        raise ValueError("URL cannot be empty.")

    if any(char.isspace() for char in url):
        raise ValueError("URL cannot contain spaces.")

    # Check whether protocol was provided
    protocol_missing = int("://" not in url)

    # Parse URL without assuming missing HTTPS is unsafe
    normalized_url = (
        url if not protocol_missing
        else "http://" + url
    )

    parsed = urlparse(normalized_url)

    domain = parsed.hostname or ""
    path = parsed.path
    query = parsed.query

    if not domain:
        raise ValueError("Invalid URL.")

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Unsupported URL protocol.")

    # Check IP address
    try:
        ipaddress.ip_address(domain)
        has_ip_address = 1

    except ValueError:
        has_ip_address = 0

    # Count digits separately
    total_digits = sum(c.isdigit() for c in url)

    domain_digits = sum(
        c.isdigit() for c in domain
    )

    path_digits = sum(
        c.isdigit() for c in path
    )

    query_digits = sum(
        c.isdigit() for c in query
    )

    # Suspicious keywords
    suspicious_words = [
        "login",
        "verify",
        "secure",
        "update",
        "account",
        "password",
        "confirm",
        "banking",
        "wallet"
    ]

    suspicious_keyword_count = sum(
        word in (domain + path).lower()
        for word in suspicious_words
    )

    # Suspicious extensions
    suspicious_extensions = (
        ".exe", ".bat", ".cmd",
        ".scr", ".vbs", ".msi", ".ps1"
    )

    features = {

        "url_length": len(url),

        "domain_length": len(domain),

        "path_length": len(path),

        "query_length": len(query),

        "has_ip_address": has_ip_address,

        "https_flag": int(
            parsed.scheme == "https"
            and not protocol_missing
        ),

        "protocol_missing": protocol_missing,

        "dot_count": url.count("."),

        "domain_dot_count": domain.count("."),

        "domain_hyphen_count": domain.count("-"),

        "number_of_digits": total_digits,

        "domain_digit_count": domain_digits,

        "path_digit_count": path_digits,

        "query_digit_count": query_digits,

        "percentage_numeric_chars":
            (total_digits / len(url)) * 100,

        "domain_numeric_percentage":
            (domain_digits / len(domain)) * 100,

        "query_param_count": len(
            parse_qsl(
                query,
                keep_blank_values=True
            )
        ),

        "domain_label_count": (
            0 if has_ip_address
            else len(domain.split("."))
        ),

        "at_symbol_count": url.count("@"),

        "percent_symbol_count": url.count("%"),

        "suspicious_keyword_count":
            suspicious_keyword_count,

        "suspicious_file_extension": int(
            path.lower().endswith(
                suspicious_extensions
            )
        ),

        "url_entropy": calculate_entropy(url),

        "domain_entropy": calculate_entropy(domain),

        "path_depth": len([
            part for part in path.split("/")
            if part
        ])
    }

    return features
