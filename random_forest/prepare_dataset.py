
import pandas as pd
import tldextract

from pathlib import Path
from urllib.parse import urlparse
from sklearn.model_selection import GroupShuffleSplit

from feature_extraction_rf import extract_rf_features


BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = BASE_DIR / "dataset"

# Use bundled domain suffix information
extract_domain = tldextract.TLDExtract(
    suffix_list_urls=()
)


# STEP 1: LOAD DATA

train = pd.read_csv(
    DATASET_DIR / "raw_train_urls.csv"
)

test = pd.read_csv(
    DATASET_DIR / "raw_test_urls.csv"
)

print("Original training records:", len(train))
print("Original testing records:", len(test))


# STEP 2: CLEAN DATA

def clean_data(data):

    data = data[["URL", "ClassLabel"]].copy()

    data = data.dropna()

    data["URL"] = data["URL"].astype(str).str.strip()

    data = data[
        data["ClassLabel"].isin([0, 1])
    ]

    data = data[data["URL"] != ""]

    # Remove URLs with conflicting labels
    conflicts = data.groupby("URL")[
        "ClassLabel"
    ].nunique()

    conflicts = conflicts[conflicts > 1].index

    data = data[
        ~data["URL"].isin(conflicts)
    ]

    data = data.drop_duplicates(
        subset=["URL"]
    )

    return data.reset_index(drop=True)


train = clean_data(train)
test = clean_data(test)


# STEP 3: IDENTIFY REGISTERED DOMAINS

def get_domain(url):

    try:

        parsed = urlparse(
            url if "://" in url
            else "http://" + url
        )

        hostname = parsed.hostname or ""

        result = extract_domain(hostname)

        if result.domain and result.suffix:

            return (
                result.domain + "." + result.suffix
            )

        return hostname

    except ValueError:

        return ""


train["Domain"] = train["URL"].apply(get_domain)

train = train[train["Domain"] != ""]


# STEP 4: CREATE VALIDATION DATASET

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=42
)

train_index, val_index = next(
    splitter.split(
        train,
        groups=train["Domain"]
    )
)

rf_train = train.iloc[train_index].copy()

rf_validation = train.iloc[val_index].copy()

rf_train = rf_train[["URL", "ClassLabel"]]

rf_validation = rf_validation[
    ["URL", "ClassLabel"]
]

print("\nTraining records:", len(rf_train))
print("Validation records:", len(rf_validation))


# STEP 5: GENERATE PROTOCOL-FREE URL VARIATIONS

def remove_protocol(url):

    if url.startswith("https://"):
        return url[8:]

    if url.startswith("http://"):
        return url[7:]

    return url


# Generate variations for both classes
eligible = rf_train[
    rf_train["URL"].str.startswith(
        ("http://", "https://")
    )
]

augmented_parts = []

for label in [0, 1]:

    subset = eligible[
        eligible["ClassLabel"] == label
    ]

    if len(subset) > 0:

        sampled = subset.sample(
            frac=0.30,
            random_state=42
        ).copy()

        sampled["URL"] = sampled["URL"].apply(
            remove_protocol
        )

        augmented_parts.append(sampled)


if augmented_parts:

    augmented = pd.concat(
        augmented_parts,
        ignore_index=True
    )

    print(
        "\nGenerated URL variations:",
        len(augmented)
    )

    rf_train = pd.concat(
        [rf_train, augmented],
        ignore_index=True
    )


rf_train = clean_data(rf_train)


# Remove exact validation/test URL overlap

excluded_urls = set(
    rf_validation["URL"]
).union(set(test["URL"]))

rf_train = rf_train[
    ~rf_train["URL"].isin(excluded_urls)
]

print(
    "Final training records:",
    len(rf_train)
)


# STEP 6: EXTRACT 25 FEATURES

def prepare_features(data, name):

    records = []
    skipped = 0

    print("\nExtracting features for:", name)

    for index, row in enumerate(
        data.itertuples(index=False)
    ):

        try:

            features = extract_rf_features(
                str(row.URL)
            )

            features["URL"] = row.URL

            features["ClassLabel"] = int(
                row.ClassLabel
            )

            records.append(features)

        except (ValueError, TypeError):

            skipped += 1

        if (index + 1) % 10000 == 0:

            print(
                "Processed:",
                index + 1
            )

    result = pd.DataFrame(records)

    print("Valid records:", len(result))
    print("Skipped records:", skipped)

    return result


train_features = prepare_features(
    rf_train,
    "Training"
)

validation_features = prepare_features(
    rf_validation,
    "Validation"
)

test_features = prepare_features(
    test,
    "Testing"
)


# STEP 7: SAVE DATASETS

train_features.to_csv(
    DATASET_DIR / "rf_train.csv",
    index=False
)

validation_features.to_csv(
    DATASET_DIR / "rf_validation.csv",
    index=False
)

test_features.to_csv(
    DATASET_DIR / "rf_test.csv",
    index=False
)


# STEP 8: DISPLAY SUMMARY

print("\n" + "=" * 50)
print("RANDOM FOREST DATASET PREPARATION COMPLETE")
print("=" * 50)

print("\nTraining:", train_features.shape)

print("Validation:", validation_features.shape)

print("Testing:", test_features.shape)

print("\nTraining class distribution:")

print(
    train_features["ClassLabel"].value_counts()
)

print("\nValidation class distribution:")

print(
    validation_features["ClassLabel"].value_counts()
)

print("\nTesting class distribution:")

print(
    test_features["ClassLabel"].value_counts()
)

print("\nAll datasets saved successfully!")
