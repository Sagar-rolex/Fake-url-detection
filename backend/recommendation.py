def final_recommendation(rule, dt):

    predictions = [
        rule["prediction"],
        dt["prediction"]
    ]

    phishing_votes = predictions.count(0)

    legitimate_votes = predictions.count(1)

    if phishing_votes == 2:

        result = "Likely Phishing"

        risk = "High"

        advice = (
            "Avoid visiting this URL or entering "
            "personal information until verified."
        )

    elif phishing_votes == 1:

        result = "Proceed with Caution"

        risk = "Moderate"

        advice = (
            "The detection approaches disagree. "
            "Verify the website independently."
        )

    else:

        result = "Likely Legitimate"

        risk = "Low"

        advice = (
            "Both approaches predict legitimate. "
            "However, always verify unfamiliar websites."
        )

    return {
        "result": result,
        "risk": risk,
        "advice": advice,
        "phishing_votes": phishing_votes,
        "legitimate_votes": legitimate_votes,
        "agreement": rule["prediction"] == dt["prediction"]
    }
