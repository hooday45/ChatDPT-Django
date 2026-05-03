import pandas as pd
from .loaders import load_knn_assets


def build_feature_row(entry):
    return {
        "stress_rating_1_10": entry.stress,
        "sleep_hours": entry.sleep_hours,
        "screen_time_hours": entry.screen_time_hours,
        "work_study_hours": entry.work_study_hours,
        "physical_activity_min": entry.physical_activity_min,
        "meditation_min": entry.meditation_min,
        "caffeine_mg": entry.caffeine_mg,
        "alcohol_units": entry.alcohol_units,
        "sentiment_score_-1_1": entry.sentiment_score if entry.sentiment_score is not None else 0.0,
    }


def predict_risk_level(entry):
    model, scaler, features = load_knn_assets()

    row = build_feature_row(entry)
    df = pd.DataFrame([row])
    df = df[features]

    scaled = scaler.transform(df)
    prediction = model.predict(scaled)[0]

    return prediction, row