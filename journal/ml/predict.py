import pandas as pd
from .loaders import load_knn_assets


def safe_num(value, default=0.0):
    if value is None:
        return default
    return value


def build_feature_row(entry):
    return {
        "stress_rating_1_10": safe_num(entry.stress),
        "sleep_hours": safe_num(entry.sleep_hours),
        "screen_time_hours": safe_num(entry.screen_time_hours),
        "work_study_hours": safe_num(entry.work_study_hours),
        "physical_activity_min": safe_num(entry.physical_activity_min),
        "meditation_min": safe_num(entry.meditation_min),
        "caffeine_mg": safe_num(entry.caffeine_mg),
        "alcohol_units": safe_num(entry.alcohol_units),
        "sentiment_score_-1_1": safe_num(entry.sentiment_score),
    }


def predict_risk_level(entry):
    model, scaler, features = load_knn_assets()

    row = build_feature_row(entry)
    df = pd.DataFrame([row])
    df = df[features]

    # Final safety layer: replace any missing values before scaling/prediction
    df = df.fillna(0)

    scaled = scaler.transform(df)
    prediction = model.predict(scaled)[0]

    return prediction, row