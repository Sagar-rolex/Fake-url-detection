# Rule-Based Fake URL Detection

## Objective

To classify URLs as likely phishing or legitimate
using predefined heuristic rules and risk scoring.

## Methodology

1. Accept a URL as input.
2. Extract eight numerical URL features.
3. Apply predefined detection rules.
4. Calculate the cumulative risk score.
5. Classify the URL using a selected threshold.
6. Provide reasons for the classification.

## Features Used

- URL length
- IP address presence
- Dot count
- HTTPS flag
- Path length
- Number of digits
- Percentage of numeric characters
- Suspicious file extension

## Evaluation

The threshold is selected using training data.
The detector is evaluated on the testing dataset.

Performance metrics include accuracy, precision,
recall, F1-score and confusion matrix.

Phishing is treated as the positive class.

## Advantages

- Easy to understand and implement.
- Provides explainable predictions.
- Does not require ML model training.
- Fast URL classification.

## Limitations

- Rules and weights are manually defined.
- New phishing techniques may bypass rules.
- Legitimate URLs may trigger suspicious rules.
- HTTPS does not guarantee URL safety.
- URL structure alone cannot establish safety.
- Risk score is not a calibrated probability.
- Dataset patterns may not represent real-world URLs.
- Invalid URLs excluded during evaluation are reported.
- Earlier exploratory analysis included the full dataset.