import os
import pandas as pd
import numpy as np

from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier,
    VotingClassifier
)

from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score


# ============================================================
# DATASET PATH
# ============================================================

DATASET_PATH = r"C:\Users\nanda\OneDrive\Desktop\CloudFarm-main\CloudFarm-main\cloudfarm_app\filled_crop_fertilizer_dataset - filled_crop_fertilizer_dataset.csv.csv"


# ============================================================
# LOAD AND TRAIN MODELS
# ============================================================

def load_and_train_models():

    print("Loading dataset...")

    # --------------------------------------------------------
    # Check dataset exists
    # --------------------------------------------------------

    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(
            f"Dataset not found:\n{DATASET_PATH}"
        )

    # --------------------------------------------------------
    # Load dataset
    # --------------------------------------------------------

    data = pd.read_csv(DATASET_PATH)

    print(f"Dataset loaded successfully: {data.shape}")

    # --------------------------------------------------------
    # Remove humidity if present
    # --------------------------------------------------------

    if "humidity" in data.columns:
        data = data.drop(columns=["humidity"])

    # --------------------------------------------------------
    # Check required columns
    # --------------------------------------------------------

    required_columns = [
        "N",
        "P",
        "K",
        "rainfall",
        "ph",
        "label",
        "Fertilizer"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns in dataset: {missing_columns}"
        )

    # --------------------------------------------------------
    # Remove rows containing missing values
    # --------------------------------------------------------

    data = data.dropna(
        subset=[
            "N",
            "P",
            "K",
            "rainfall",
            "ph",
            "label",
            "Fertilizer"
        ]
    )

    print(f"Rows after cleaning: {len(data)}")

    # ========================================================
    # LABEL ENCODING
    # ========================================================

    crop_encoder = LabelEncoder()
    fertilizer_encoder = LabelEncoder()

    data["label"] = crop_encoder.fit_transform(
        data["label"].astype(str)
    )

    data["Fertilizer"] = fertilizer_encoder.fit_transform(
        data["Fertilizer"].astype(str)
    )

    # ========================================================
    # FEATURES
    # ========================================================

    feature_cols = [
        "N",
        "P",
        "K",
        "rainfall",
        "ph"
    ]

    X = data[feature_cols].astype(float)

    y_crop = data["label"]
    y_fertilizer = data["Fertilizer"]

    # ========================================================
    # TRAIN / TEST SPLIT
    # ========================================================

    (
        X_train,
        X_test,
        y_crop_train,
        y_crop_test,
        y_fertilizer_train,
        y_fertilizer_test
    ) = train_test_split(
        X,
        y_crop,
        y_fertilizer,
        test_size=0.2,
        random_state=42
    )

    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples: {len(X_test)}")

    # ========================================================
    # CROP MODELS
    # ========================================================

    print("\nTraining crop model...")

    # --------------------------------------------------------
    # Random Forest
    # --------------------------------------------------------

    crop_rf = RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_split=2,
        random_state=42,
        n_jobs=-1
    )

    # --------------------------------------------------------
    # Gradient Boosting
    # --------------------------------------------------------

    crop_gb = GradientBoostingClassifier(
        n_estimators=50,
        learning_rate=0.1,
        max_depth=3,
        random_state=42
    )

    # --------------------------------------------------------
    # Logistic Regression
    #
    # StandardScaler is used because the features have
    # different ranges.
    # --------------------------------------------------------

    crop_lr = Pipeline([
        (
            "scaler",
            StandardScaler()
        ),
        (
            "logistic",
            LogisticRegression(
                max_iter=2000,
                solver="lbfgs",
                random_state=42
            )
        )
    ])

    # --------------------------------------------------------
    # Voting Classifier
    # --------------------------------------------------------

    crop_model = VotingClassifier(
        estimators=[
            ("RandomForest", crop_rf),
            ("GradientBoosting", crop_gb),
            ("LogisticRegression", crop_lr)
        ],
        voting="soft",
        n_jobs=-1
    )

    crop_model.fit(
        X_train,
        y_crop_train
    )

    print("Crop model trained successfully.")

    # ========================================================
    # FERTILIZER MODELS
    # ========================================================

    print("\nTraining fertilizer model...")

    # --------------------------------------------------------
    # Random Forest
    # --------------------------------------------------------

    fertilizer_rf = RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_split=2,
        random_state=42,
        n_jobs=-1
    )

    # --------------------------------------------------------
    # Gradient Boosting
    # --------------------------------------------------------

    fertilizer_gb = GradientBoostingClassifier(
        n_estimators=50,
        learning_rate=0.1,
        max_depth=3,
        random_state=42
    )

    # --------------------------------------------------------
    # Logistic Regression
    #
    # StandardScaler prevents the convergence warning.
    # --------------------------------------------------------

    fertilizer_lr = Pipeline([
        (
            "scaler",
            StandardScaler()
        ),
        (
            "logistic",
            LogisticRegression(
                max_iter=2000,
                solver="lbfgs",
                random_state=42
            )
        )
    ])

    # --------------------------------------------------------
    # Voting Classifier
    # --------------------------------------------------------

    fertilizer_model = VotingClassifier(
        estimators=[
            ("RandomForest", fertilizer_rf),
            ("GradientBoosting", fertilizer_gb),
            ("LogisticRegression", fertilizer_lr)
        ],
        voting="soft",
        n_jobs=-1
    )

    fertilizer_model.fit(
        X_train,
        y_fertilizer_train
    )

    print("Fertilizer model trained successfully.")

    # ========================================================
    # MODEL ACCURACY
    # ========================================================

    print("\nCalculating model accuracy...")

    crop_predictions = crop_model.predict(
        X_test
    )

    fertilizer_predictions = fertilizer_model.predict(
        X_test
    )

    crop_accuracy = accuracy_score(
        y_crop_test,
        crop_predictions
    )

    fertilizer_accuracy = accuracy_score(
        y_fertilizer_test,
        fertilizer_predictions
    )

    print("\n========================================")
    print("       MODEL TRAINING COMPLETED")
    print("========================================")

    print(
        f"Crop Accuracy       : {crop_accuracy * 100:.2f}%"
    )

    print(
        f"Fertilizer Accuracy : {fertilizer_accuracy * 100:.2f}%"
    )

    print("========================================\n")

    return (
        crop_model,
        fertilizer_model,
        crop_encoder,
        fertilizer_encoder
    )


# ============================================================
# TRAIN MODELS ONCE
# ============================================================

CROP_MODEL, FERTILIZER_MODEL, CROP_ENCODER, FERTILIZER_ENCODER = (
    load_and_train_models()
)


# ============================================================
# PREDICTION FUNCTION
# ============================================================

def predict_crop_and_fertilizer(
    n,
    p,
    k,
    rainfall,
    ph
):

    # ========================================================
    # CONVERT INPUTS TO FLOAT
    # ========================================================

    try:

        n = float(n)
        p = float(p)
        k = float(k)
        rainfall = float(rainfall)
        ph = float(ph)

    except (ValueError, TypeError):

        raise ValueError(
            "N, P, K, rainfall and pH must be numeric values."
        )

    # ========================================================
    # CREATE INPUT DATAFRAME
    # ========================================================

    input_features = pd.DataFrame(
        [
            [
                n,
                p,
                k,
                rainfall,
                ph
            ]
        ],
        columns=[
            "N",
            "P",
            "K",
            "rainfall",
            "ph"
        ]
    )

    # ========================================================
    # CROP PREDICTION
    # ========================================================

    crop_prediction = CROP_MODEL.predict(
        input_features
    )[0]

    crop_probabilities = CROP_MODEL.predict_proba(
        input_features
    )[0]

    predicted_crop = CROP_ENCODER.inverse_transform(
        [crop_prediction]
    )[0]

    # ========================================================
    # FIND STRONGEST CROP MODEL
    # ========================================================

    crop_contributions = {}

    for name, model in CROP_MODEL.named_estimators_.items():

        probabilities = model.predict_proba(
            input_features
        )[0]

        model_classes = list(model.classes_)

        if crop_prediction in model_classes:

            class_index = model_classes.index(
                crop_prediction
            )

            crop_contributions[name] = float(
                probabilities[class_index]
            )

    if crop_contributions:

        strongest_crop_model = max(
            crop_contributions,
            key=crop_contributions.get
        )

    else:

        strongest_crop_model = "VotingClassifier"

    # ========================================================
    # FERTILIZER PREDICTION
    # ========================================================

    fertilizer_prediction = FERTILIZER_MODEL.predict(
        input_features
    )[0]

    fertilizer_probabilities = FERTILIZER_MODEL.predict_proba(
        input_features
    )[0]

    predicted_fertilizer = (
        FERTILIZER_ENCODER.inverse_transform(
            [fertilizer_prediction]
        )[0]
    )

    # ========================================================
    # FIND STRONGEST FERTILIZER MODEL
    # ========================================================

    fertilizer_contributions = {}

    for name, model in FERTILIZER_MODEL.named_estimators_.items():

        probabilities = model.predict_proba(
            input_features
        )[0]

        model_classes = list(model.classes_)

        if fertilizer_prediction in model_classes:

            class_index = model_classes.index(
                fertilizer_prediction
            )

            fertilizer_contributions[name] = float(
                probabilities[class_index]
            )

    if fertilizer_contributions:

        strongest_fertilizer_model = max(
            fertilizer_contributions,
            key=fertilizer_contributions.get
        )

    else:

        strongest_fertilizer_model = "VotingClassifier"

    # ========================================================
    # RETURN RESULTS
    # ========================================================

    return {
        "predicted_crop": predicted_crop,
        "strongest_crop_model": strongest_crop_model,
        "predicted_fertilizer": predicted_fertilizer,
        "strongest_fertilizer_model": strongest_fertilizer_model
    }